from common18 import *
from tokenizer_audit import Tok, synthetic
from checkpoint_manager import Journal
from recovery import recover
from budget_controller import Simulator
from binary_scoring import score
import tempfile, numpy as np


def fixture(doc, msg, dimension, n, out, ev, metrics):
    return dict(
        version=1,
        run="fixture",
        document="synthetic",
        family="synthetic",
        model="none",
        revision="none",
        tokenizer=p.CFG["revision"],
        prompt_hash=sha(msg.encode()),
        doc_hash=sha(p.encode(doc).encode()),
        time="2000-01-01T00:00:00Z",
        protocol="E318-fixture",
        tokens_in=n,
        tokens_out=out,
        duration=1,
        memory=0,
        units=0,
        dimension=dimension,
        evidence=ev,
        citations=[i for e in ev for i in e["ids"]],
        labels=["A", "B"],
        ids=[32, 33],
        decision="extracted"
        if dimension == "extract"
        else p.reason(ev, metrics["q"] >= 0.5)
        .replace("positive", "present")
        .replace("negative", "absent"),
        review=False,
        error=None,
        **metrics,
    )


def run():
    tok = Tok()
    clock = [0]
    ctrl = Simulator(lambda: clock[0], 7, 9.59)
    meta = dict(rate=9.59, observed=0)
    doc = {"S001": "Example. A transfer in BTC could delay payment."}
    day = "2000-01-01"
    key = os.urandom(32)
    ev = {k: [] for k in p.KEYS}
    ev["L"] = [synthetic()]
    with tempfile.TemporaryDirectory() as tmp:
        j = Journal(tmp, key, "fixture")
        for task in ["extract", *p.KEYS]:
            ext = task == "extract"
            msg = tok.chat(
                p.request("extract", doc, day)
                if ext
                else p.request("P3", doc, day, task, items[task])
            )
            cap = 1536 if ext else 0
            n = tok.verify(msg, cap)
            ctrl.begin(0, task, n, cap, **meta)
            j.append(task, "pending")
            j.append(task, "started")
            if ext:
                raw = p.encode(ev)
                items = p.resolve(raw, doc)
                out = len(tok.ids(raw))
                metrics = dict.fromkeys("z0 z1 margin q p0 p1 mass log_mass".split())
            else:
                z = np.zeros(64)
                z[33] = 1 if task == "L" else -1
                metrics = score(z)
                out = 0
            data = fixture(
                doc, msg, task, n, out, [synthetic()] if ext else items[task], metrics
            )
            j.append(task, "completed", data)
            j, status = recover(tmp, key, "fixture", j.anchor())
            require(status[task] == "completed" and j.finalize(task) == data)
            clock[0] += 1
            ctrl.finish(out, True, **meta)
        j, status = recover(tmp, key, "fixture", j.anchor())
        require(set(status.values()) == {"authenticated"})
        return dict(
            kind="synthetic software test",
            operations=len(ctrl.done),
            verified_transitions=j.seq,
            model_calls=0,
            units_charged=0,
        )


if __name__ == "__main__":
    dump("reports/dry_run_report.json", run())
