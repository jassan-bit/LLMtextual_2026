from common18 import *
from jinja2.sandbox import ImmutableSandboxedEnvironment
import tokenizers, jinja2, urllib.request, datetime
from itertools import product

F = Path(os.environ.get("Q18_TOKENIZER", "/tmp/q18"))
REV = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
BASE = "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/resolve/" + REV + "/"
HASH = {
    "tokenizer.json": p.CFG["tokenizer_sha256"],
    "tokenizer_config.json": p.CFG["config_sha256"],
    "config.json": "98d2ff8cc47488d08a2b0b3acf4eb99ef210779b42bd48605f6b8e36acdbf670",
}


def audit(fetch=False):
    require(p.CFG["revision"] == REV)
    files = []
    for name, h in HASH.items():
        f = F / name
        if fetch and not f.exists():
            F.mkdir(mode=0o700, parents=True, exist_ok=True)
            with urllib.request.urlopen(BASE + name, timeout=50) as r:
                b = r.read(12000000)
            require(sha(b) == h)
            with f.open("xb") as w:
                w.write(b)
        require(sha(f.read_bytes()) == h, "hash")
        files.append(dict(url=BASE + name, bytes=f.stat().st_size, sha256=h))
    return dict(
        files=files,
        revision=REV,
        tokenizers=tokenizers.__version__,
        jinja=jinja2.__version__,
    )


class Tok:
    def __init__(self):
        audit()
        self.t = tokenizers.Tokenizer.from_file(str(F / "tokenizer.json"))
        self.tpl = ImmutableSandboxedEnvironment(
            trim_blocks=True, lstrip_blocks=True
        ).from_string(
            json.loads((F / "tokenizer_config.json").read_text())["chat_template"]
        )

    def chat(self, msg):
        out = self.tpl.render(
            messages=[dict(role="user", content=msg)], add_generation_prompt=True
        )
        require(out.endswith("<|im_start|>assistant\n"))
        return out

    def ids(self, s):
        return self.t.encode(s, add_special_tokens=False).ids

    def pair(self, prefix, labels=("A", "B"), sep=""):
        base = self.ids(prefix)
        paths = []
        for label in labels:
            full = self.ids(prefix + sep + label)
            if full[: len(base)] != base:
                return None
            tail = full[len(base) :]
            require(
                self.t.decode(tail, skip_special_tokens=False) == sep + label,
                "roundtrip",
            )
            paths.append(tail)
        return paths

    def verify(self, prefix, output=0):
        start, end = self.chat("~").split("~")
        require(
            prefix.startswith(start)
            and prefix.endswith(end)
            and len(prefix) > len(start) + len(end),
            "template",
        )
        body = prefix[len(start) : -len(end)]
        require(not any(i >= 151643 for i in self.ids(body)), "nested special token")
        n = len(self.ids(prefix))
        require(
            0 < n <= 6144 and 0 <= output <= 1536 and n + output <= 32768, "context"
        )
        require(self.pair(prefix) == [[32], [33]], "unstable")
        return n


def synthetic():
    return dict(
        ids=["S001"],
        actor="Example",
        asset="BTC",
        event="payment",
        channel="transfer",
        consequence="delay",
        time="today",
        modality="conditional",
        polarity="affirmed",
    )


def candidates(t):
    rows = []
    for pair in ["A B", "0 1", "NO YES", "FALSE TRUE", "ABSENT PRESENT", "N Y"]:
        for a, b in dict.fromkeys([tuple(pair.split()), tuple(pair.lower().split())]):
            for sep in ["", " ", "\n", ": ", " | "]:
                res = [
                    t.pair(
                        t.chat(
                            p.request(
                                "P3",
                                {"S001": "Example."},
                                "2000-01-01",
                                k,
                                items,
                                (a, b),
                            )
                        ),
                        (a, b),
                        sep,
                    )
                    for k, items in product(p.KEYS, [[], [synthetic()]])
                ]
                ok = all(x == res[0] and x is not None for x in res)
                x, y = res[0] if ok else ([], [])
                rows.append(
                    dict(
                        labels=a + "/" + b,
                        separator=repr(sep),
                        stable=ok,
                        NE=str(x),
                        E=str(y),
                        n0=len(x) if ok else "-",
                        n1=len(y) if ok else "-",
                        distinct_single=ok
                        and len(x) == len(y) == 1
                        and x != y
                        and max(x + y) < 151643,
                        shared=str(sorted(set(x) & set(y))),
                        reversible=ok,
                        checks=len(res),
                    )
                )
    return rows


def measure(folder):
    from plan import membership, pick

    sys.path.insert(0, str(D.parents[1]))
    from src.e2.panel import parse
    import numpy as np

    t = Tok()
    rows = []
    by = []
    selected = pick(membership())
    for v in selected:
        day, doc = parse(Path(folder) / (v.doc + ".pdf"), int(v.doc.split("-")[1]))
        require(day == v.day and len(doc) == v.segments + 1)

        def count(s):
            return len(t.ids(t.chat(s)))

        x = {
            "extract": count(p.request("extract", doc, day)),
            "P0": count(p.read("prompts/P0.txt") + json.dumps(doc, ensure_ascii=False)),
        }
        for variant in ["P1", "P2", "P3", "P4"]:
            lengths = [
                t.verify(t.chat(p.request(variant, doc, day, k, []))) for k in p.KEYS
            ]
            x[variant] = sum(lengths)
            if variant == "P3":
                by.append(lengths)
        rows.append(x)
    import pandas as pd

    a = pd.DataFrame(rows)
    b = pd.DataFrame(by, columns=list(p.KEYS))
    table(
        "lengths",
        [
            dict(
                n=n,
                **a[:n].sum().to_dict(),
                min_ext=int(a["extract"][:n].min()),
                max_ext=int(a["extract"][:n].max()),
                min_P3=int(b[:n].values.min()),
                max_P3=int(b[:n].values.max()),
                **b[:n].sum().to_dict(),
            )
            for n in [5, 10, 20]
        ],
    )
    table(
        "distribution",
        [
            dict(
                interval=str(i) + "-" + str(i + 499),
                extract=int(((a["extract"] >= i) & (a["extract"] < i + 500)).sum()),
                P3=int(((b >= i) & (b < i + 500)).sum().sum()),
            )
            for i in range(0, 4500, 500)
        ],
    )
    dump(
        "config/panel_digest.json",
        dict(
            commitment=sha(p.encode([v.doc for v in selected[:5]]).encode()),
            panel_sha256=sha(
                p.encode(
                    [
                        sha((Path(folder) / (v.doc + ".pdf")).read_bytes())
                        for v in selected[:5]
                    ]
                ).encode()
            ),
        ),
    )


if __name__ == "__main__":
    info = audit("--fetch" in sys.argv)
    t = Tok()
    if "--measure" in sys.argv:
        measure(sys.argv[sys.argv.index("--measure") + 1])
    if "--publish" in sys.argv:
        dump(
            "config/tokenizer_manifest.json",
            dict(
                info,
                verified="2026-12-18",
                wrapper=len(t.ids(t.chat(""))),
                special_tokens=sum(i >= 151643 for i in t.ids(t.chat(""))),
            ),
        )
        table("label_candidates", candidates(t))
        dump(
            "config/label_token_ids.json",
            {"NE": 32, "E": 33, "labels": ["A", "B"], "separator": ""},
        )
        table(
            "templates",
            [
                dict(
                    name=v,
                    raw=len(t.ids(p.read("prompts/" + v + ".txt"))),
                    wrapped=len(t.ids(t.chat(p.read("prompts/" + v + ".txt")))),
                )
                for v in ["extract", "P0", "P1", "P2", "P3", "P4"]
            ],
        )
