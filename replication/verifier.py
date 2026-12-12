"""Reference implementation for the proposed verifier (Sections 6 and 7).

Each row of Z represents one episode and dimension. Its features concatenate
the frozen citation embedding, the one-hot dimension and proposed grade.
Reviewers independently assign episode targets. Do not copy a document-level
label onto every episode. No pretrained weights are included here.
"""
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize

DIMS = tuple("MCLRU")
GRADES = ("NE", "0", "1", "2", "3")


def balanced_score(reference, predicted, valid, supported):
    """Arrays have shape [documents, five signals]. Return S and the five S_d.

    valid includes schema checks and NE reasoning. supported is a Boolean
    verdict from a blinded review plus exact source match. Never infer
    semantic support from an exact substring alone. Invalid/missing responses
    must have valid=False. NE means no evidence, not missing prediction.
    """
    y, p = np.asarray(reference, str), np.asarray(predicted, str)
    v, b = np.asarray(valid), np.asarray(supported)
    if y.ndim != 2 or y.shape[1] != 5 or any(x.shape != y.shape for x in (p, v, b)):
        raise ValueError("All arrays must have five columns M C L R U")
    if v.dtype != bool or b.dtype != bool:
        raise TypeError("valid and supported must be boolean arrays")
    if not np.isin(y, GRADES).all() or (v & ~np.isin(p, GRADES)).any():
        raise ValueError("Unknown grade or incomplete reference")
    numeric = y != "NE"
    ne = ~numeric
    if np.any((numeric.sum(0) == 0) | (ne.sum(0) == 0)):
        raise ValueError("Insufficient support for at least one dimension")
    correct = (p == y) & v
    s = 0.5 * ((correct & ne).sum(0)/ne.sum(0)
               + (correct & numeric & b).sum(0)/numeric.sum(0))
    return float(s.mean()), dict(zip(DIMS, s.tolist()))


def decide(heads, tau=0.5):
    """Inputs are ordered by source position and have passed source checks.

    One group = one document and one dimension. Returns grade, zero-based
    index of supporting episode or None, and four threshold scores. Handle
    invalid calls separately, never convert a failed call into a valid NE.
    """
    p = np.asarray(heads, dtype=float)
    if p.ndim != 2 or p.shape[1] != 4 or not 0 < tau <= 1:
        raise ValueError("Expected (episodes,4) and a valid cutoff")
    if not np.isfinite(p).all() or np.any((p < 0) | (p > 1)):
        raise ValueError("All probabilities must be finite and in [0,1]")
    q = p.cumprod(axis=1)
    scores = q.max(axis=0, initial=0.0)
    hits = np.flatnonzero(scores >= tau)
    if not hits.size:
        return "NE", None, scores
    k = int(hits[-1])
    return str(k), int(q[:, k].argmax()), scores


def _unpack(theta, n, width):
    h = (n+1)*width
    return theta[:h].reshape(n+1, width), theta[h:].reshape(width+1, 4)


def _design(x):
    return np.column_stack((x, np.ones(len(x))))


def _loss(theta, z, targets, mask, width):
    w, v = _unpack(theta, z.shape[1], width)
    x = _design(z)
    h = np.tanh(x @ w)
    a = _design(h)
    logits = a @ v
    scale = mask / mask.sum()
    loss = (scale*(np.logaddexp(0., logits) - targets*logits)).sum()
    grad = scale*(expit(logits)-targets)
    dw = x.T @ ((grad @ v[:-1].T) * (1-h*h))
    dv = a.T @ grad
    return loss, np.r_[dw.ravel(), dv.ravel()]


def fit(z, labels, width=32, seed=42, maxiter=150):
    """Fit the masked conditional likelihood on annotated development episodes."""
    z, labels = np.asarray(z, float), np.asarray(labels, str)
    if z.ndim != 2 or labels.shape != (len(z),) or not np.isfinite(z).all():
        raise ValueError("Incompatible features and labels")
    if not np.isin(labels, GRADES).all():
        raise ValueError("Unknown grade")
    grade = np.array([GRADES.index(s)-1 for s in labels])
    targets = grade[:, None] >= np.arange(4)
    mask = grade[:, None] >= np.arange(-1, 3)
    if not (np.any(targets & mask, axis=0) & np.any(~targets & mask, axis=0)).all():
        raise ValueError("Every head requires positive and negative training cases")
    rng = np.random.default_rng(seed)
    size = (z.shape[1]+1)*width + (width+1)*4
    theta = rng.normal(scale=0.08, size=size)
    opt = minimize(_loss, theta, args=(z, targets, mask, width), jac=True,
                   method="L-BFGS-B", options={"maxiter": maxiter})
    if not opt.success:
        raise RuntimeError(opt.message)
    return _unpack(opt.x, z.shape[1], width)


def predict_heads(z, weights):
    w, v = weights
    return expit(_design(np.tanh(_design(np.asarray(z, float)) @ w)) @ v)

