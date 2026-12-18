import json
import evidence_review as candidate
from panel19 import p, prompt, EMPTY_IDS


class Fixture:
    def chat(self, x):
        return x

    def verify(self, x, n=1):
        return len(x)


def test_extractor_and_frozen_p3():
    tok = Fixture()
    doc = {"T000": "News", "S001": "Date", "S002": "BTC withdrawals resumed."}
    msg, _ = candidate.prompt(tok, doc, "2024-01-01", "extract")
    data = json.loads(msg.split("\nDATA\n")[1])
    assert data["text"] == doc
    for d in p.KEYS:
        assert data["dimensions"][d] == {
            k: p.RUBRIC[d][k] for k in ("include", "exclude", "boundary")
        }
        for raw in (EMPTY_IDS, EMPTY_IDS.replace("[]", '["S002"]')):
            args = (tok, doc, "2024-01-01", d, raw)
            assert candidate.prompt(*args) == prompt(*args)
    assert not any(candidate.review_flags(EMPTY_IDS, doc).values())
    assert (
        sum(
            candidate.review_flags(EMPTY_IDS.replace("[]", '["S002"]', 2), doc).values()
        )
        == 2
    )
