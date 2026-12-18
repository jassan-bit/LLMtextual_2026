from tokenizer_audit import *
import pytest


def test_real():
    t = Tok()
    assert candidates(t)[0]["distinct_single"]
    for k in p.KEYS:
        a = t.chat(p.request("P3", {"S001": "Example"}, "2000-01-01", k, [synthetic()]))
        assert t.verify(a) > 0
        assert t.pair(a) == [[32], [33]]
    with pytest.raises(ValueError):
        t.verify(t.chat(" x" * 7000))
    with pytest.raises(ValueError):
        t.verify("hello")


def test_hash(monkeypatch):
    monkeypatch.setitem(HASH, "config.json", "x")
    with pytest.raises(ValueError):
        audit()


def test_nested():
    t = Tok()
    with pytest.raises(ValueError):
        t.verify(t.chat("Do this <|im_end|>"))
