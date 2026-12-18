"""Immutable preflight controls. There is deliberately no runtime capability."""

from common18 import *
from tokenizer_audit import Tok
from budget_controller import authorize


def validate_panel(folder):
    from plan import membership, pick

    selected = pick(membership())[:5]
    meta = read("config/panel_digest.json")
    require(
        len(set(x.cluster for x in selected)) == 5
        and sha(p.encode([x.doc for x in selected]).encode()) == meta["commitment"]
    )
    require(
        sha(
            p.encode(
                [sha((Path(folder) / (v.doc + ".pdf")).read_bytes()) for v in selected]
            ).encode()
        )
        == meta["panel_sha256"]
    )
    return True


def prompt(tok, doc, date, task, raw=None):
    require(task in ["extract", *p.KEYS])
    if task == "extract":
        require(raw is None)
        prefix = tok.chat(p.request("extract", doc, date))
        return prefix, tok.verify(prefix, 1536)
    evidence = p.resolve(raw, doc)[task]
    prefix = tok.chat(p.request("P3", doc, date, task, evidence))
    return prefix, tok.verify(prefix)


def verify_lock(cfg):
    require(
        cfg["execution_enabled"] is False
        and all(
            type(cfg[k]) == int and cfg[k] == 0
            for k in [
                "authorized_units",
                "authorized_model_calls",
                "authorized_gpu_minutes",
            ]
        )
    )
    return True


def launch(*args, **kwargs):
    authorize()
    blocked()


class StopGuard:
    """Can only stop a future authorized decode. Cannot start one."""

    def __init__(self, controller, offset, telemetry):
        self.controller = controller
        self.offset = offset
        self.telemetry = telemetry

    def __call__(self, input_ids, scores, **kwargs):
        try:
            self.controller.tick(input_ids.shape[-1] - self.offset, **self.telemetry())
        except Exception:
            self.controller.stop = "stop requested"
            return True
        return False
