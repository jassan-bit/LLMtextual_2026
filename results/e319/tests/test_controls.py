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

    key = os.urandom(32)
    h = "0" * 64
    record = {
        "state": "halted",
        "error": ("JSONDecodeError", [("file", 1, "name")]),
        "extraction": (0, "fixture", 1, 1, 1, "digest"),
    }
    wire = json.loads(json.dumps(record, allow_nan=False))
    assert record != wire
    assert unseal(key, 1, h, seal(key, 1, h, wire)) == wire


# Synthetic fixtures only. No language model or forward call.
from pilot19 import EvidenceState, ExtractionGuard, Vocabulary
import json


def evidence_obj():
    return dict(
        ids=["S001", "S003"],
        actor='Banco "Uno"',
        asset="BTC",
        event="Retiro",
        channel="canal",
        consequence="demora",
        time="",
        modality="conditional",
        polarity="affirmed",
    )


def evidence_json(items):
    return json.dumps(
        dict(M=items, C=[], L=[], R=[], U=[]), ensure_ascii=False, separators=(",", ":")
    )


def fake_doc():
    return {"T000": "Title", "S001": "Primera", "S002": " ", "S003": "Tercera"}


@pytest.mark.parametrize(
    "bad",
    [
        b"```json\n",
        b'{"M":["text"]',
        b'{"R":[]',
        b'{"M":[{"ids":[]',
        b'{"M":[{"ids":["S999"]',
        b'{"M":[{"ids":["S002"]',
        b'{"M":[{"ids":["T000"]',
        b'{"M":[{"ids":["S001","S001"]',
        b'{"M":[{"ids":["S003","S001"]',
        b'{"M":[],"M":[]',
    ],
)
def test_illegal_prefix(bad):
    assert EvidenceState(fake_doc()).feed(bad) is None


from panel19 import resolve_ids, serialize_ids, check_bound, EMPTY_IDS, prompt, Tok
from pilot19 import decision_fields


@pytest.mark.parametrize(
    "bad",
    [
        ["S003", "S001"],
        ["S001", "S001"],
        ["T000"],
        ["S002"],
        ["S009"],
        ["S01"],
        ["S001", None],
        [evidence_obj()],
        ["S003", "S003"],
    ],
)
def test_invalid_lists(bad):
    raw = evidence_json(bad)
    assert EvidenceState(fake_doc()).feed(raw.encode()) is None
    with pytest.raises(ValueError):
        resolve_ids(raw, fake_doc())


def test_complete():
    doc = fake_doc()
    doc["S001"] = 'Precio "BTC"\n€'
    for ids in [[], ["S001"], ["S003"], ["S001", "S003"]]:
        raw = serialize_ids(dict.fromkeys(p.KEYS, ids))
        state = EvidenceState(doc)
        for b in raw.encode("ascii"):
            state = state.feed(bytes([b]))
            assert state is not None
        assert state.action == "complete" and state.feed(b" extra") is None
        assert all(
            v == [dict(id=i, quote=doc[i]) for i in ids]
            for v in resolve_ids(raw, doc).values()
        )
    with pytest.raises(ValueError):
        resolve_ids(raw[:-1], doc)
    with pytest.raises(ValueError):
        resolve_ids(raw + " ", doc)
    with pytest.raises(ValueError):
        resolve_ids(raw.replace('{"M":', '{"M":[],"M":'), doc)


def test_isolation():
    t = Tok()
    doc = fake_doc()
    a = evidence_json(["S003"])
    b = serialize_ids(dict(M=["S003"], C=["S001"], L=[], R=[], U=[]))
    for k in p.KEYS:
        prefix, _ = prompt(t, doc, "2000-01-01", k, EMPTY_IDS)
        assert prefix == t.chat(p.request("P3", doc, "2000-01-01", k, []))
    assert prompt(t, doc, "2000-01-01", "M", a) == prompt(t, doc, "2000-01-01", "M", b)
    assert prompt(t, doc, "2000-01-01", "C", a) != prompt(t, doc, "2000-01-01", "C", b)
    assert "Primera" in prefix and "Tercera" in prefix
    assert decision_fields(0.5, []) == dict(
        decision="positive", review=True, citation_count=0
    )
    assert decision_fields(0.499, [{}])["decision"] == "negative"
    assert decision_fields(0.01, [])["decision"] == "negative"
    with pytest.raises(ValueError):
        decision_fields(float("nan"), [])


def test_bound():
    for n in (11, 13, 19, 24, 34):
        doc = {f"S{i:03}": "X" for i in range(1, n + 1)}
        raw = serialize_ids(dict.fromkeys(p.KEYS, list(doc)))
        assert check_bound(doc) == len(raw.encode("ascii")) + 1 == 32 + 35 * n
        assert EvidenceState(doc).feed(raw.encode()).action == "complete"
    with pytest.raises(ValueError):
        EvidenceState({f"S{i:03}": "X" for i in range(50)})


def test_separation():
    import ast, inspect, pilot19

    def calls(fn):
        return [
            n
            for n in ast.walk(ast.parse(inspect.getsource(fn)))
            if isinstance(n, ast.Call)
        ]

    gen = next(
        n
        for n in calls(pilot19.extract_only)
        if getattr(n.func, "attr", "") == "generate"
    )
    assert "logits_processor" in [k.arg for k in gen.keywords]
    forward = next(n for n in calls(classify) if getattr(n.func, "id", "") == "model")
    assert {k.arg for k in forward.keywords} == {
        "input_ids",
        "attention_mask",
        "use_cache",
        "return_dict",
    }
    assert not any(getattr(n.func, "attr", "") == "generate" for n in calls(classify))


def test_real_vocabulary_guard():
    from transformers import AutoTokenizer
    from tokenizer_audit import audit, F

    audit()
    tok = AutoTokenizer.from_pretrained(
        str(F), local_files_only=True, trust_remote_code=False
    )
    vocab = Vocabulary(tok, "B1")
    eos = tok.eos_token_id

    def encoded(text):
        return tok.encode(text, add_special_tokens=False)

    for items in [[], ["S001"], ["S001", "S003"]]:
        guard = ExtractionGuard(vocab, fake_doc(), 12, [eos])
        raw = evidence_json(items)
        chosen = []
        for token in encoded(raw) + [eos]:
            scores = np.full(151936, -np.inf, dtype=np.float32)
            scores[token] = 1
            if token != eos:
                scores[eos] = 4
            if not chosen:
                scores[encoded("```")[0]] = 5
            assert guard.choose(scores) == token
            guard.selected.append(token)
            chosen.append(token)
        assert guard.finish(chosen) == (raw, True, True)
        assert guard.forced == len(chosen) - 1
    g = ExtractionGuard(vocab, fake_doc(), 12, [eos])
    g.state = g.state.feed(b'{"M":[')
    scores = np.full(151936, -np.inf)
    scores[encoded('"')[0]] = 2
    scores[encoded("{")[0]] = 90
    assert g.choose(scores) == encoded('"')[0]
