"""Proposed v2 contract. Literal provenance is not semantic entailment."""
import json
from pathlib import Path
import re
from jsonschema import Draft202012Validator

PROTOCOL = Path(__file__).resolve().parents[1] / "protocol"
DIMS = "MCLRU"
SCHEMA = json.loads((PROTOCOL / "extraction.schema.json").read_text(encoding="utf8"))
Draft202012Validator.check_schema(SCHEMA)
validator = Draft202012Validator(SCHEMA)


def check_source(source):
    if not isinstance(source, dict) or not source:
        raise ValueError("Empty or invalid source")
    for key, val in source.items():
        if not re.fullmatch(r"T000|S[0-9]{3,}", key) or not isinstance(val, str) or not val.strip():
            raise ValueError("Invalid numbered text")
    return {key: n for n, key in enumerate(source)}


def prompt(source):
    check_source(source)
    template = (PROTOCOL / "prompt_v2.txt").read_text(encoding="utf8")
    assert template.count("{{DOCUMENT}}") == 1
    return template.replace("{{DOCUMENT}}", json.dumps(source, ensure_ascii=False))


def unique(pairs):
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise ValueError("Duplicate JSON key")
    return obj


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def validate(raw, source):
    """Fail closed for malformed arrays. Return provenance status per dimension.

    An invalid field invalidates its dimension. Store raw failures separately.
    Never infer the independent review flag from the return value.
    """
    order = check_source(source)
    data = parse(raw)
    if not isinstance(data, list) or len(data) != 5:
        raise ValueError("Expected five records")
    if any(not isinstance(row, dict) or row.get("dimension") != d
           for row, d in zip(data, DIMS)):
        raise ValueError("Missing, repeated or misplaced dimension")
    errors = {d: [] for d in DIMS}
    for error in validator.iter_errors(data):
        path = list(error.absolute_path)
        if not path:
            raise ValueError(error.message)
        errors[DIMS[path[0]]].append(error.message)
    result = {}
    for d, row in zip(DIMS, data):
        problems = errors[d]
        winner = None
        if not problems and row["grade"] != "NE":
            eps = row["episodes"]
            first = []
            for ep in eps:
                ids, quotes = ep["sentence_ids"], ep["quotes"]
                if len(ids) != len(quotes) or any(s not in source for s in ids):
                    problems.append("Unmatched source or quote count")
                    continue
                if ids != sorted(ids, key=order.get):
                    problems.append("Sentence order")
                first.append(order[ids[0]])
                if any(q not in source[s] for s, q in zip(ids, quotes)):
                    problems.append("Quote absent from stated sentence")
            if first != sorted(first):
                problems.append("Episode order")
            best = max(range(len(eps)), key=lambda j: int(eps[j]["grade"]))
            if eps[best]["grade"] != row["grade"]:
                problems.append("Incorrect maximum")
            if not problems:
                winner = best
        result[d] = dict(valid=not problems, grade=None if problems else row["grade"],
                         errors=problems, episode_index=winner, semantic_support=None)
    return result


if __name__ == "__main__":
    import sys
    source, response = (Path(p).read_text(encoding="utf8") for p in sys.argv[1:])
    report = validate(response, parse(source))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(int(not all(v["valid"] for v in report.values())))

