"""In-memory worker for a provisioned runtime. No credentials, loader or public launcher."""

from panel19 import compare, Tok, p, prompt, require, sha
from control19 import ORDER, classify
import time


import codecs
import re
from functools import lru_cache
from src.structured_v2 import State, Vocabulary, GreedyGuard, quoted

TEXT_FIELDS = ("actor", "asset", "event", "channel", "consequence", "time")


class EvidenceState(State):
    """Canonical JSON subset. Immutable state members allow State.feed to speculate."""

    def __init__(self, doc):
        self.ids = tuple(
            sorted(
                (
                    s
                    for s, v in doc.items()
                    if re.fullmatch(r"S[0-9]{3,}", s) and v.strip()
                ),
                key=lambda s: int(s[1:]),
            )
        )
        require(
            self.ids and len({int(s[1:]) for s in self.ids}) == len(self.ids),
            "ambiguous or missing sentence IDs",
        )
        self.dim = 0
        self.begin_dimension()

    def begin_dimension(self):
        self.seen = frozenset()
        self.choices(
            "array",
            (b"{" if self.dim == 0 else b",") + quoted(p.KEYS[self.dim]) + b":[",
        )

    def choose_id(self):
        self.choices("id", *(quoted(s) for s in self.ids[self.floor :]))

    def free_byte(self, c):
        # Direct UTF-8 plus JSON short escapes; count decoded Unicode characters.
        if self.escaped:
            if c not in b'"\\/bfnrt':
                return False
            self.buf += bytes([c])
            self.escaped = False
            self.count += 1
        elif not self.partial and c == 34:
            self.values += (p.strict((b'"' + self.buf + b'"').decode()),)
            self.next_text()
        elif self.count >= 300 or c < 32:
            return False
        elif not self.partial and c == 92:
            self.escaped = True
            self.buf += b"\\"
        else:
            chunk = self.partial + bytes([c])
            try:
                chars, n = codecs.utf_8_decode(chunk, "strict", False)
            except UnicodeDecodeError:
                return False
            self.partial = chunk[n:]
            self.count += len(chars)
            self.buf += bytes([c])
        return True

    def next_text(self):
        if len(self.values) < len(TEXT_FIELDS):
            self.choices("open", b"," + quoted(TEXT_FIELDS[len(self.values)]) + b':"')
        else:
            self.choices(
                "modality",
                *(
                    v
                    for v in (
                        b',"modality":' + quoted(x) for x in self.enums("modality")
                    )
                    if self.available_polarities(v)
                ),
            )

    @staticmethod
    @lru_cache(None)
    def enums(k):
        return tuple(p.schema()["properties"]["M"]["items"]["properties"][k]["enum"])

    def available_polarities(self, modality):
        signature = (self.chosen, self.values, modality)
        options = (b',"polarity":' + quoted(v) + b"}" for v in self.enums("polarity"))
        return tuple(o for o in options if (signature, o) not in self.seen)

    def advance(self, action, value):
        if action == "array":
            self.choices("entry", b"]", b'{"ids":[')
        elif action == "entry" and value != b"]":
            self.floor = 0
            self.chosen = ()
            self.values = ()
            self.choose_id()
        elif action == "id":
            self.floor = self.ids.index(value[1:-1].decode()) + 1
            self.chosen += (self.floor,)
            self.choices(
                "more", *([b"]", b","] if self.floor < len(self.ids) else [b"]"])
            )
        elif action == "more":
            if value == b",":
                self.choose_id()
            else:
                self.next_text()
        elif action == "open":
            self.partial = self.buf = b""
            self.count = 0
            self.escaped = False
            self.action = "string"
            self.options = None
        elif action == "modality":
            self.signature = (self.chosen, self.values, value)
            self.choices("closed", *self.available_polarities(value))
        elif action == "closed":
            self.seen = self.seen | {(self.signature, value)}
            self.choices("entry", b"]", b',{"ids":[')
        elif action == "entry":
            self.dim += 1
            if self.dim == len(p.KEYS):
                self.choices("end", b"}")
            else:
                self.begin_dimension()
        elif action == "end":
            self.choices("complete")
        else:
            raise ValueError("unknown extraction state")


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
        evidence=p.resolve(raw, doc),
        generated=len(out),
        forced_tokens=guard.forced,
    )


def check_extractor(native, panel):
    """Token-level CPU replay, artificial examples only, never calls model.generate."""
    vocab = Vocabulary(native, "B1")
    checked = 0
    for _, _, doc in panel:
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
        synthetic = dict(
            ids=[first],
            actor="Example",
            asset="BTC",
            event="event",
            channel="",
            consequence="",
            time="",
            modality="unclear",
            polarity="affirmed",
        )
        import json

        for dim in p.KEYS:
            for item in ([], [synthetic]):
                raw = json.dumps({**empty, dim: item}, separators=(",", ":"))
                require(replay(raw), "legal fixture rejected")
                p.resolve(raw, doc)
                checked += 1
            invalid = json.dumps(
                {**empty, dim: ["not an object"]}, separators=(",", ":")
            )
            require(
                not replay(invalid) and not replay("```json\n" + raw + "\n```"),
                "invalid fixture accepted",
            )
            checked += 2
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
                ev = p.resolve(raw, doc)[k]
                data = dict(
                    stats=stats,
                    evidence=ev,
                    decision=p.reason(ev, stats["q"] >= 0.5),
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
