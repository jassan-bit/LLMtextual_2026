import pytest
from control19 import *
from paired19 import metrics, paired


def setup_gate():
    return Gate(0, 20, 9.59, lambda: 1)


def tele(b=20):
    return lambda: (9.59, b, True, True, True)


def test_envelope():
    g = setup_gate()
    for i, k in ORDER:
        g.begin(i, k, 100, tele(), 2)
        g.finish(True, tele())
    assert g.n == 30
    with pytest.raises(ValueError):
        g.begin(5, "extract", 100, tele(), 0)


@pytest.mark.parametrize("balance", [14, 13, 0, float("nan")])
def test_stop(balance):
    g = setup_gate()
    with pytest.raises(ValueError):
        g.begin(0, "extract", 1, tele(balance), 0)
    assert g.stop


def test_margin():
    z = np.zeros(151936)
    z[33] = 1
    assert verified_score(z)["margin"] == 1
    z[25] = 1e4
    assert verified_score(z)["mass"] == 0


def test_comparison():
    a = dict.fromkeys(range(25), 0)
    assert paired(list(a), a, a, a, a)[1]["AUROC"] is None
    assert metrics([1, 0], [1, 0], [0.9, 0.1])["BA"] == 1
    with pytest.raises(ValueError):
        paired(list(a), a, a, {}, a)


def test_recheck():
    g = setup_gate()
    g.begin(0, "extract", 2, tele(16), 2)
    assert g.marks == {4}
    with pytest.raises(ValueError):
        g.finish(False, tele())
    assert g.stop


def test_reserve():
    g = setup_gate()
    with pytest.raises(ValueError):
        g.begin(0, "extract", 10, tele(15), 1.3)
    assert g.marks == {4, 5}


def test_private_only(monkeypatch):
    from storage19 import PrivateStore
    import os

    monkeypatch.setattr(
        PrivateStore,
        "request",
        lambda *args, **kw: dict(
            id=1, full_name="jassan-bit/LLMtextual_2026_private", visibility="public"
        ),
    )
    with pytest.raises(ValueError):
        PrivateStore("test", 1, "a" * 32, os.urandom(32))


def test_roundtrip_in_memory(monkeypatch):
    from storage19 import PrivateStore
    import os

    db = {}

    def fake(self, method, path, status, **args):
        if path == "":
            return dict(
                id=1,
                full_name="jassan-bit/LLMtextual_2026_private",
                visibility="private",
                private=True,
                archived=False,
                permissions=dict(push=True),
            )
        if method == "PUT":
            require(path not in db)
            db[path] = args["json"]
            return {"commit": {"sha": "test"}}
        return db[path]

    monkeypatch.setattr(PrivateStore, "request", fake)
    key = os.urandom(32)
    a = PrivateStore("test", 1, "b" * 32, key)
    anchor = a.put(0, "0" * 64, {"fixture": 1})
    b = PrivateStore("test", 1, "b" * 32, key)
    assert b.read(0, "0" * 64, anchor) == {"fixture": 1}
    with pytest.raises(ValueError):
        b.put(0, "0" * 64, {"fixture": 2})


def test_failure_receipt_roundtrip():
    """A tuple in the local exception trace becomes a list in the stored JSON."""
    import json
    from secure_storage import seal, unseal
    import os
    key=os.urandom(32)
    h='0'*64
    record={'state':'halted','error':('JSONDecodeError',[('file',1,'name')]),'extraction':(0,'fixture',1,1,1,'digest')}
    wire=json.loads(json.dumps(record,allow_nan=False))
    assert record!=wire
    assert unseal(key,1,h,seal(key,1,h,wire))==wire
