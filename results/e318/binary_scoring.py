"""Only array operations. z0 denotes insufficient evidence."""

from common18 import require
import numpy as np
from scipy.special import expit, logsumexp


def score(z, ids=(32, 33)):
    z = np.asarray(z)
    require(z.ndim == 1 and z.dtype.kind == "f" and np.isfinite(z).all(), "vector")
    require(
        len(ids) == 2
        and all(type(i) == int and 0 <= i < len(z) for i in ids)
        and ids[0] != ids[1],
        "ids",
    )
    z = z.astype("float64")
    a, b = map(float, z[list(ids)])
    s = b - a
    require(np.isfinite(s), "overflow")
    with np.errstate(over="ignore", under="ignore"):
        centered = z - z.max()
        l0, l1 = centered[list(ids)] - logsumexp(centered)
        lm = float(np.logaddexp(l0, l1))
    require(np.isfinite(lm), "mass")
    return dict(
        z0=a,
        z1=b,
        margin=s,
        q=float(expit(s)),
        p0=float(np.exp(l0)),
        p1=float(np.exp(l1)),
        mass=float(np.exp(lm)),
        log_mass=lm,
    )
