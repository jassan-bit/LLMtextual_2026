from checkpoint_manager import *
from recovery import recover, PrivateSink
from dry_run import run
import pytest


def test_end_to_end():
    assert run()["verified_transitions"] == 36


def test_crypto():
    key = os.urandom(32)
    prev = "0" * 64
    b = seal(key, 0, prev, {"x": "test"})
    assert unseal(key, 0, prev, b) == {"x": "test"}
    with pytest.raises(InvalidTag):
        unseal(os.urandom(32), 0, prev, b)
    for i in (0, 5, 13, 50, 80, 90, -1):
        v = bytearray(b)
        v[i] ^= 1
        with pytest.raises((ValueError, InvalidTag)):
            unseal(key, 0, prev, bytes(v))
    with pytest.raises(ValueError):
        unseal(key, 0, prev, b[:45])
    with pytest.raises(PermissionError):
        PrivateSink().persist_and_verify(b, prev)


def test_recovery(tmp_path):
    key = os.urandom(32)
    j = Journal(tmp_path, key, "s")
    j.append("a", "pending")
    with pytest.raises(ValueError):
        j.append("a", "pending")
    before = j.anchor()
    j.append("a", "started")
    with pytest.raises(ValueError):
        recover(tmp_path, key, "s", before)
    with pytest.raises(ValueError):
        Journal(tmp_path, key, "wrong")
    for i in range(3):
        j, state = recover(tmp_path, key, "s", j.anchor())
        assert state["a"] == "unknown"
        with pytest.raises(ValueError):
            j.append("a", "started")
    (tmp_path / ".partial-x").touch()
    with pytest.raises(ValueError):
        Journal(tmp_path, key, "s").append("b", "pending")


def test_write_interruption(monkeypatch, tmp_path):
    j = Journal(tmp_path, os.urandom(32), "run")

    def interrupt(*args):
        raise OSError()

    monkeypatch.setattr(os, "link", interrupt)
    with pytest.raises(OSError):
        j.append("item", "pending")
    assert not list(tmp_path.glob("*.box"))


def test_reuse(tmp_path, monkeypatch):
    j = Journal(tmp_path, os.urandom(32), "r")
    monkeypatch.setattr(os, "urandom", lambda n: bytes(n))
    j.append("a", "pending")
    with pytest.raises(ValueError):
        j.append("b", "pending")


def test_corruption(tmp_path):
    key = os.urandom(32)
    j = Journal(tmp_path, key, "run")
    j.append("a", "pending")
    j.append("a", "started")
    (tmp_path / "00000000.box").unlink()
    with pytest.raises(ValueError):
        Journal(tmp_path, key, "run")
