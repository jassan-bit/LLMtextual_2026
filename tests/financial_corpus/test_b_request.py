import json
from pathlib import Path
import pytest
from src.financial_corpus import d1_lock as lock

def test_explicit_request(tmp_path,monkeypatch):
    monkeypatch.setattr(lock,'outside',lambda _:None)
    (tmp_path/'gate.json').write_bytes(Path('results/d1/gate.json').read_bytes())
    with pytest.raises(ValueError,match='explicit researcher'):
        lock.next_form(tmp_path,tmp_path,tmp_path)
    with pytest.raises(FileNotFoundError,match='B.key'):
        lock.next_form(tmp_path,tmp_path,tmp_path,requested=True)
    assert not (tmp_path/'B-opening.json').exists()

def test_receipt_preserved(tmp_path):
    gate={'start':'2020-01-29T00:00:00+00:00'}
    lock.record_opening(tmp_path,gate)
    receipt=tmp_path/'B-opening.json'
    data=receipt.read_bytes()
    assert json.loads(data)['elapsed_seconds']>0
    lock.record_opening(tmp_path,gate)
    assert data==receipt.read_bytes()
