"""A local gate, not a provider billing API. A failure is terminal."""

import math, time
from panel19 import p, require
from binary_scoring import score
import numpy as np
from scipy.special import softmax

ORDER = [(i, k) for i in range(5) for k in ["extract", *p.KEYS]]


def verified_score(z):
    require(z.shape == (151936,))
    d = score(z)
    q = softmax(z[[32, 33]].astype(np.float64))[1]
    require(math.isclose(q, d["q"], abs_tol=2e-13))
    if d["mass"] >= np.finfo(float).tiny:
        require(math.isclose(d["p1"] / (d["p0"] + d["p1"]), q, abs_tol=2e-13))
    return d


def classify(model, batch):
    import torch

    require(
        not model.training
        and model.dtype == torch.bfloat16
        and batch.device == model.device
    )
    require(batch.ndim == 2 and batch.shape[0] == 1 and 0 < batch.shape[1] <= 6144)
    with torch.inference_mode():
        z = model(
            input_ids=batch,
            attention_mask=torch.ones_like(batch),
            use_cache=False,
            return_dict=True,
        ).logits
        require(z.shape[:2] == batch.shape)
        return verified_score(z[0, -1].detach().double().cpu().numpy())


class Gate:
    def __init__(self, started, initial, rate, clock=time.monotonic):
        require(
            all(
                type(x) in (int, float) and math.isfinite(x)
                for x in (started, initial, rate)
            )
            and initial >= 7
            and rate > 0
        )
        self.start = self.last = started
        self.initial = initial
        self.rate = rate
        self.clock = clock
        self.spent = 0
        self.n = 0
        self.current = None
        self.stop = False
        self.marks = set()

    def check(self, telemetry, seconds=0, starting=False):
        try:
            require(not self.stop)
            now = self.clock()
            rate, balance, storage, memory, watchdog = telemetry()
            require(
                rate == self.rate
                and all(v is True for v in [storage, memory, watchdog])
            )
            require(
                math.isfinite(balance)
                and balance >= 0
                and now >= self.last
                and math.isfinite(now)
            )
            self.last = now
            reserve = max(0.75, rate * 180 / 3600)
            self.spent = max(
                self.spent, self.initial - balance, (now - self.start) * rate / 3600
            )
            for k in (4, 5, 6):
                if self.spent >= k:
                    self.marks.add(k)
            require(seconds >= 0 and self.spent + seconds * rate / 3600 + reserve <= 7)
            if starting:
                require(self.spent < 6)
            if self.current:
                require(now < self.current[1])
            return self.spent
        except Exception:
            self.stop = True
            raise

    def begin(self, i, task, n, telemetry, projected_remaining):
        try:
            require(
                self.current is None
                and self.n < len(ORDER)
                and (i, task) == ORDER[self.n]
                and 0 < n <= 6144
            )
            cap = 300 if task == "extract" else 30
            self.check(telemetry, cap, True)
            require(math.isfinite(projected_remaining) and projected_remaining >= 0)
            if self.spent >= 5:
                require(
                    self.spent + projected_remaining + max(0.75, self.rate / 20) <= 7
                )
            self.current = (self.n, self.last + cap)
        except Exception:
            self.stop = True
            raise

    def finish(self, receipt, telemetry):
        if self.current is None or receipt is not True:
            self.stop = True
            raise ValueError("unverified remote record")
        self.check(telemetry)
        self.n += 1
        self.current = None
