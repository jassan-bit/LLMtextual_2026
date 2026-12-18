"""In-memory worker for a provisioned runtime. No credentials, loader or public launcher."""

from panel19 import compare, Tok, p, prompt, require, sha
from control19 import ORDER, classify
import time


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
                from transformers import StoppingCriteriaList

                eos = model.generation_config.eos_token_id
                eos = [eos] if isinstance(eos, int) else list(eos)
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
                        stopping_criteria=StoppingCriteriaList([stop]),
                    )[0, n:].tolist()
                require(0 < len(out) < 1536 and out[-1] in eos and len(out) == count[0])
                raw = native.decode(
                    out[:-1],
                    skip_special_tokens=False,
                    clean_up_tokenization_spaces=False,
                )
                data = dict(raw=raw, evidence=p.resolve(raw, doc), generated=len(out))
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
