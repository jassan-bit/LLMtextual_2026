from pilot_gate import *
from budget_controller import Simulator
import pytest, numpy as np


def test_gate():
    cfg = read("config/execution_limits.json")
    assert verify_lock(cfg)
    with pytest.raises(ValueError):
        verify_lock(cfg | dict(execution_enabled=True))
    with pytest.raises(PermissionError):
        launch(enabled=True)
    t = Tok()
    d = {"S001": "Example."}
    assert prompt(t, d, "2000-01-01", "extract")[1] > 0
    assert prompt(t, d, "2000-01-01", "L", p.encode(dict.fromkeys(p.KEYS, [])))[1] > 0
    with pytest.raises(ValueError):
        prompt(t, d, "2000-01-01", "Q")


def test_abort():
    c = Simulator(units=7, rate=9.59)
    telemetry = lambda: dict(rate=9.59, observed=0)
    c.begin(0, "extract", 5, 2, **telemetry())
    g = StopGuard(c, 5, telemetry)
    assert not g(np.zeros((1, 6)), None)
    assert g(np.zeros((1, 7)), None)
