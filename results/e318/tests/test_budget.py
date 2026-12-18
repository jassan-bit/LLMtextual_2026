from budget_controller import Simulator, authorize
import pytest

T = dict(rate=9.59, observed=0)


@pytest.mark.parametrize(
    "change",
    [
        dict(rate=None),
        dict(observed=None),
        dict(rate=10),
        dict(rate=float("nan")),
        dict(storage=False),
        dict(memory=False),
        dict(observed=6.5),
    ],
)
def test_lost(change):
    c = Simulator(units=7, rate=9.59)
    with pytest.raises(PermissionError):
        c.begin(0, "extract", 10, 10, **(T | change))
    with pytest.raises(PermissionError):
        c.begin(0, "extract", 10, 10, **T)


@pytest.mark.parametrize("units", [0, -1, 0.1, 8, float("inf")])
def test_no_budget(units):
    with pytest.raises(PermissionError):
        Simulator(units=units, rate=9.59).begin(0, "extract", 10, 10, **T)


@pytest.mark.parametrize(
    "args",
    [
        (5, "extract", 10, 10),
        (0, "A", 10, 10),
        (0, "M", 10, 0),
        (0, "extract", 6145, 10),
        (0, "extract", 10, 1537),
    ],
)
def test_limits(args):
    with pytest.raises(PermissionError):
        Simulator(units=7, rate=9.59).begin(*args, **T)


def test_timeout():
    for seconds, tokens in [(301, 1), (2, 10), (-1, 1)]:
        t = [0]
        c = Simulator(lambda: t[0], 7, 9.59)
        c.begin(0, "extract", 10, 10, **T)
        t[0] = seconds
        with pytest.raises(PermissionError):
            c.tick(tokens, **T)


def test_no_auth():
    with pytest.raises(PermissionError):
        authorize()
    c = Simulator(units=7, rate=9.59)
    c.begin(0, "extract", 10, 10, **T)
    with pytest.raises(PermissionError):
        c.finish(2, False, **T)


def test_panel():
    c = Simulator(units=7, rate=9.59)
    for d in range(5):
        for k in ["extract", *"MCLRU"]:
            c.begin(d, k, 1, 10 if k == "extract" else 0, **T)
            c.finish(int(k == "extract"), True, **T)
    assert len(c.done) == 30
    with pytest.raises(PermissionError):
        c.begin(0, "extract", 10, 10, **T)
