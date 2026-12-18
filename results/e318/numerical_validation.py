from common18 import table, require
from binary_scoring import score
from scipy.special import softmax, log_softmax
import numpy as np


def validate():
    out = []
    for dt, tol in [(np.float32, 2e-6), (np.float64, 2e-13)]:
        rng = np.random.default_rng(1701)
        errs = []
        rel = []
        for size in [64] * 99 + [151936]:
            z = rng.normal(size=size).astype(dt)
            d = score(z)
            a, b = log_softmax(z.astype(float))[[32, 33]]
            x, y = softmax(z.astype(float))[[32, 33]]
            q = d["q"]
            e = max(
                abs(q - y / (x + y)),
                abs(q - softmax(z[[32, 33]])[1].item()),
                abs(d["margin"] - (b - a)),
                abs(x + y - d["mass"]),
                abs(q + score(z, (33, 32))["q"] - 1),
            )
            errs.append(float(e))
            rel.append(float(abs(q - y / (x + y)) / (y / (x + y))))
        require(max(errs) < tol and max(rel) < tol)
        out.append(
            dict(
                dtype=dt.__name__,
                vectors=len(errs),
                max_abs=max(errs),
                max_rel_q=max(rel),
                tolerance=tol,
            )
        )
    return out


if __name__ == "__main__":
    table("numerical", validate())
