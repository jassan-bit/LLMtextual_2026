import pytest, numpy as np
from raw_logits import select, capture, positions
from binary_scoring import score
from numerical_validation import validate
from label_bias import contrast


def test_properties():
    assert len(validate()) == 2
    q = [
        score(np.array([0.0, i]), (0, 1))["q"]
        for i in [-1e4, -2, -1e-10, 0, 1e-10, 2, 1e4]
    ]
    assert q[0] == 0 and q[3] == 0.5 and q[-1] == 1 and min(np.diff(q)) > 0
    assert score(np.array([1.0, 2.0, 10000.0]), (0, 1))["log_mass"] < -9990
    for c in [-1e4, 0, 1e4]:
        assert score(np.array([1.0, 3.0]) + c, (0, 1))["margin"] == 2
    assert contrast(3, 1) == (2, 2)
    with pytest.raises(ValueError):
        contrast(1, np.nan)


@pytest.mark.parametrize("ids", [(0, 0), (-1, 1), (1, 2), (0, 1.5), (), (True, 0)])
def test_bad_ids(ids):
    with pytest.raises(ValueError):
        score(np.ones(2), ids)


@pytest.mark.parametrize("v", [np.nan, np.inf, -np.inf])
def test_bad_vector(v):
    with pytest.raises(ValueError):
        score(np.array([v, 0]), (0, 1))


def test_alignment():
    z = np.zeros((2, 4, 64))
    z[:, :, 33] = np.arange(4)
    assert [x["margin"] for x in select(z, [[1, 1, 0, 0], [0, 1, 1, 1]])] == [1, 3]
    with pytest.raises(ValueError):
        select(z, [[1, 1]])
    with pytest.raises(PermissionError):
        capture(*[None] * 5)


@pytest.mark.parametrize("m", [[[0, 0]], [[1, 0, 1]], [[0, 1, 0]], [[1, 2]], [], [1]])
def test_mask(m):
    with pytest.raises(ValueError):
        positions(m)
