from pathlib import Path
import os, sys, json, hashlib

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "e317"))
import pipeline as p


def require(ok, why="invalid"):
    if not ok:
        raise ValueError(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def dump(name, x):
    (D / name).write_text(
        json.dumps(x, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


def read(name):
    return json.loads((D / name).read_text())


def table(name, rows):
    import pandas as pd

    f = pd.DataFrame(rows)
    f.to_csv(D / "tables" / (name + ".csv"), index=False)
    (D / "tables" / (name + ".tex")).write_text(f.to_latex(index=False, escape=True))


def blocked(*args, **kwargs):
    raise PermissionError("E3.18 LOCKED")
