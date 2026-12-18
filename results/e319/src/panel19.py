"""Recompute approved panel and compare tokenizer backends without loading weights."""

import sys, json, hashlib
from pathlib import Path

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent / "e318"))
sys.path.insert(0, str(D.parents[1]))
from pilot_gate import validate_panel, prompt
from common18 import require, sha, p
from plan import membership, pick
from tokenizer_audit import Tok, F, REV, audit
from src.e2.panel import parse


def compare(native, t, prefix):
    start, end = t.chat("~").split("~")
    message = prefix[len(start) : -len(end)]
    messages = [dict(role="user", content=message)]
    require(
        native.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        == prefix,
        "template",
    )
    ids = t.ids(prefix)
    require(
        native.apply_chat_template(messages, tokenize=True, add_generation_prompt=True)
        == ids,
        "tokens",
    )
    for label, i in [("A", 32), ("B", 33)]:
        require(
            native.encode(prefix + label, add_special_tokens=False) == ids + [i]
            and native.decode([i]) == label,
            "unstable",
        )
    return ids


def panel(folder):
    from transformers import AutoTokenizer

    audit()
    validate_panel(folder)
    native = AutoTokenizer.from_pretrained(
        F, local_files_only=True, trust_remote_code=False, use_fast=True
    )
    t = Tok()
    inputs = []
    chosen = pick(membership())[:5]
    require(
        len(set(v.source for v in chosen)) == len(set(v.cluster for v in chosen)) == 5
    )
    totals = [0, 0]
    for v in chosen:
        day, doc = parse(Path(folder) / (v.doc + ".pdf"), int(v.doc.split("-")[1]))
        require(day == v.day and len(doc) - 1 == v.segments)
        inputs.append((v, day, doc))
        for task in ["extract", *p.KEYS]:
            raw = None if task == "extract" else p.encode(dict.fromkeys(p.KEYS, []))
            prefix, n = prompt(t, doc, day, task, raw)
            require(len(compare(native, t, prefix)) == n)
            totals[int(task != "extract")] += n
    require(totals == [5456, 24130] and sum(len(d) - 1 for v, dt, d in inputs) == 101)
    return inputs


if __name__ == "__main__":
    panel(sys.argv[1])
    print(
        "PASS 5 families, 101 sentences, 30 templates, 60 suffixes, 5456 + 24130 tokens"
    )
