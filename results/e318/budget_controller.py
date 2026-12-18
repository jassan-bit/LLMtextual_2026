"""Pure simulation. No provider API or execution authority."""

from common18 import *
import time, math

L = read("config/execution_limits.json")["planning_only"]


class Simulator:
    def __init__(self, clock=time.monotonic, units=0, rate=None, balance=None):
        self.clock = clock
        self.start = self.last = clock()
        self.units = units
        self.rate = rate
        self.balance = balance
        self.done = set()
        self.active = None
        self.stop = None
        self.peak = 0
        self.log = []

    def check(self, now, rate, observed, remaining=0, storage=True, memory=True):
        if self.stop:
            raise PermissionError(self.stop)
        try:
            require(
                all(
                    type(v) in (int, float) and math.isfinite(v) and v >= 0
                    for v in [rate, self.units, observed, remaining, now, self.start]
                ),
                "telemetry",
            )
            require(
                rate == self.rate and rate > 0 and 0 < self.units <= 7, "budget/rate"
            )
            require(storage is True and memory is True, "storage/memory")
            require(now >= self.last, "clock")
            self.last = now
            elapsed = now - self.start
            self.peak = max(self.peak, observed, elapsed * rate / 3600)
            reserve = L["reserve_minutes"] * 60
            total = self.peak + (remaining + reserve) * rate / 3600
            require(
                self.balance is None
                or (math.isfinite(self.balance) and total <= self.balance),
                "balance",
            )
            require(
                total <= self.units
                and elapsed + remaining + reserve <= 60 * L["minutes"],
                "reserve",
            )
            self.log.append(
                dict(
                    gpu=L["gpu"],
                    rate=rate,
                    initial=self.balance,
                    units=self.units,
                    elapsed=elapsed,
                    observed=observed,
                    estimated=self.peak,
                    next_max=remaining * rate / 3600,
                    reserve=reserve * rate / 3600,
                    remaining_s=min(
                        (self.units - self.peak) * 3600 / rate,
                        60 * L["minutes"] - elapsed,
                    )
                    - reserve,
                    done=len(self.done),
                    pending=30 - len(self.done),
                )
            )
        except Exception as e:
            self.fail(str(e))

    def fail(self, why):
        self.stop = why or "stop"
        raise PermissionError(self.stop)

    def begin(self, doc, task, tokens, new, **telemetry):
        if (
            self.active
            or type(doc) != int
            or doc not in range(5)
            or task not in ["extract", *p.KEYS]
            or (doc, task) in self.done
            or len(self.done) >= 30
        ):
            self.fail("scope")
        ext = task == "extract"
        if not ext and (doc, "extract") not in self.done:
            self.fail("order")
        if (
            type(tokens) != int
            or not 1 <= tokens <= 6144
            or type(new) != int
            or not (1 <= new <= 1536 if ext else new == 0)
        ):
            self.fail("tokens")
        n = self.clock()
        limit = L["max_seconds_extract" if ext else "max_seconds_score"]
        self.check(n, remaining=limit, **telemetry)
        self.active = (doc, task, n + limit, new)

    def tick(self, generated, **telemetry):
        if not self.active:
            self.fail("inactive")
        n = self.clock()
        d, t, deadline, new = self.active
        if (
            n >= deadline
            or type(generated) != int
            or generated < 0
            or (generated >= new if new else generated != 0)
        ):
            self.fail("timeout/truncation")
        self.check(n, remaining=deadline - n, **telemetry)

    def finish(self, generated, authenticated, **telemetry):
        self.tick(generated, **telemetry)
        if authenticated is not True:
            self.fail("custody")
        self.done.add(self.active[:2])
        self.active = None


def authorize(*args, **kwargs):
    blocked()
