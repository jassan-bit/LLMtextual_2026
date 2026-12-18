"""In-memory worker for a provisioned runtime. No credentials, loader or public launcher."""

from panel19 import compare, Tok, p, prompt, require, sha
from control19 import ORDER, classify
import time


from panel19 import sentence_ids, resolve_ids, serialize_ids, check_bound
from src.structured_v2 import State, Vocabulary, GreedyGuard, quoted


class EvidenceState(State):
    """Only compact lists of sorted document IDs. Empty lists are always admissible."""

    def __init__(self, doc):
        check_bound(doc)
        self.ids = sentence_ids(doc)
        self.dim = 0
        self.begin_dimension()

    def begin_dimension(self):
        self.choices(
            "array",
            (b"{" if self.dim == 0 else b",") + quoted(p.KEYS[self.dim]) + b":[",
        )

    def advance(self, action, value):
        if action == "array":
            self.choices("item", b"]", *(quoted(s) for s in self.ids))
        elif action == "item" and value != b"]":
            self.floor = self.ids.index(value[1:-1].decode()) + 1
            self.choices(
                "separator", *([b"]", b","] if self.floor < len(self.ids) else [b"]"])
            )
        elif action == "separator" and value == b",":
            self.choices("item", *(quoted(s) for s in self.ids[self.floor :]))
        elif action in ("separator", "item") and value == b"]":
            self.dim += 1
            if self.dim == len(p.KEYS):
                self.choices("end", b"}")
            else:
                self.begin_dimension()
        elif action == "end":
            self.choices("complete")
        else:
            raise ValueError("illegal transition")


def decision_fields(q, ev):
    require(0 <= q <= 1, "invalid probability")
    positive = bool(q >= 0.5)
    return dict(
        decision="positive" if positive else "negative",
        review=positive and not ev,
        citation_count=len(ev),
    )


class ExtractionGuard(GreedyGuard):
    """Only the extractor's generate call receives this single-use processor."""

    def __init__(self, vocab, doc, offset, stops):
        self.vocab = vocab
        self.state = EvidenceState(doc)
        self.offset = offset
        self.stops = frozenset(stops)
        require(self.stops and all(type(i) == int and i >= 0 for i in self.stops))
        self.selected = []
        self.forced = 0

    def choose(self, scores):
        require(
            self.state.action == "complete"
            or self.state.action == "string"
            or self.state.options,
            "no legal evidence continuation",
        )
        return super().choose(scores)


def extract_only(model, native, vocab, doc, x, n, stop, count, runtime, index, prefix):
    import torch
    from transformers import StoppingCriteriaList, LogitsProcessorList

    eos = model.generation_config.eos_token_id
    eos = [eos] if isinstance(eos, int) else list(eos)
    guard = ExtractionGuard(vocab, doc, n, eos)
    with torch.inference_mode():
        out = model.generate(
            input_ids=x,
            attention_mask=torch.ones_like(x),
            do_sample=False,
            num_beams=1,
            max_new_tokens=1536,
            use_cache=True,
            pad_token_id=native.pad_token_id,
            eos_token_id=eos,
            logits_processor=LogitsProcessorList([guard]),
            stopping_criteria=StoppingCriteriaList([stop]),
        )[0, n:].tolist()
    runtime.raw = (
        index,
        vocab.native(out),
        len(out),
        count[0],
        n,
        sha(prefix.encode()),
    )
    require(
        0 < len(out) < 1536 and out[-1] in eos and len(out) == count[0],
        "truncation or trace",
    )
    raw, complete, stopped = guard.finish(out)
    require(complete and stopped, "incomplete evidence")
    runtime.raw = (index, raw, len(out), count[0], n, sha(prefix.encode()))
    return raw, dict(
        raw=raw,
        evidence=resolve_ids(raw, doc),
        generated=len(out),
        forced_tokens=guard.forced,
    )


def check_extractor(native, panel):
    """Token-level CPU replay, artificial examples only, never calls model.generate."""
    vocab = Vocabulary(native, "B1")
    checked = 0
    tok = Tok()
    for _, day, doc in panel:
        ids = EvidenceState(doc).ids
        first = ids[0]

        def replay(raw):
            state = EvidenceState(doc)
            for token in native.encode(raw, add_special_tokens=False):
                state = state.feed(vocab.pieces.get(token))
                if state is None:
                    return False
            return state.action == "complete"

        empty = {k: [] for k in p.KEYS}
        for dim in p.KEYS:
            for item in ([], [first]):
                raw = serialize_ids({**empty, dim: item})
                require(replay(raw), "legal fixture rejected")
                resolved = resolve_ids(raw, doc)
                require(resolved[dim] == [dict(id=k, quote=doc[k]) for k in item])
                checked += 1
            invalid = serialize_ids({**empty, dim: [first, first]})
            require(
                not replay(invalid) and not replay("```json\n" + raw + "\n```"),
                "invalid fixture accepted",
            )
            checked += 2
        full = serialize_ids(dict.fromkeys(p.KEYS, ids))
        require(
            replay(full)
            and len(native.encode(full, add_special_tokens=False)) + 1
            <= check_bound(doc)
        )
        for k in p.KEYS:
            full_prefix, n = prompt(tok, doc, day, k, full)
            require(len(compare(native, tok, full_prefix)) == n)
    return checked


def execute(runtime):
    import torch

    t = Tok()
    model = runtime.model
    native = runtime.native
    g = runtime.gate
    require(runtime.preflight() == True and len(runtime.panel) == 5 and g.n == 0)
    require(
        not model.training
        and model.dtype == torch.bfloat16
        and model.device.type == "cuda"
    )
    vocab = Vocabulary(native, "B1")
    raw = None
    for index, (i, k) in enumerate(ORDER):
        v, day, doc = runtime.panel[i]
        extract = k == "extract"
        if extract:
            raw = None
        prefix, n = prompt(t, doc, day, k, raw)
        ids = compare(native, t, prefix)
        require(len(ids) == n)
        g.begin(i, k, n, runtime.telemetry, runtime.project_units(index))
        runtime.start_once(index)
        g.check(runtime.telemetry)
        x = torch.tensor([ids], device=model.device)
        torch.cuda.reset_peak_memory_stats()
        count = [0]

        def hook(*args):
            count[0] += 1

        def stop(inputs, scores, **kwargs):
            g.check(runtime.telemetry)
            return inputs.shape[-1] - n >= 1536

        handle = model.register_forward_hook(hook)
        start = time.monotonic()
        try:
            if extract:
                raw, data = extract_only(
                    model, native, vocab, doc, x, n, stop, count, runtime, index, prefix
                )
            else:
                stats = classify(model, x)
                require(count[0] == 1)
                ev = resolve_ids(raw, doc)[k]
                data = dict(
                    stats=stats,
                    evidence=ev,
                    **decision_fields(stats["q"], ev),
                    generated=0,
                )
        finally:
            handle.remove()
        spent = g.check(runtime.telemetry)
        data.update(
            task=k,
            document=v.doc,
            family=v.cluster,
            source=v.source,
            date=day,
            prompt=sha(prefix.encode()),
            doc_hash=sha(p.encode(doc).encode()),
            tokens=n,
            forward=count[0],
            seconds=time.monotonic() - start,
            peak=torch.cuda.max_memory_allocated(),
            units=spent,
            utc=time.time(),
            labels=[32, 33],
            error=None,
        )
        g.finish(runtime.persist_verify(index, data), runtime.telemetry)
        if index in [5, 17, 29]:
            runtime.check_stage(index + 1)
