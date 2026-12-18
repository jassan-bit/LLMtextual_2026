"""Private, complete-case input keyed by exact position. No threshold fitting."""

import numpy as np
from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    precision_recall_curve,
    auc,
    matthews_corrcoef,
    cohen_kappa_score,
)


def ratio(a, b):
    return float(a / b) if b else None


def metrics(y, x, q=None):
    y = np.asarray(y)
    x = np.asarray(x)
    if (
        y.shape != x.shape
        or y.ndim != 1
        or not len(y)
        or not np.isin(y, [0, 1]).all()
        or not np.isin(x, [0, 1]).all()
    ):
        raise ValueError()
    tp, tn, fp, fn = [
        int(((y == a) & (x == b)).sum()) for a, b in [(1, 1), (0, 0), (0, 1), (1, 0)]
    ]
    both = len(set(y)) == 2
    r = ratio(tp, tp + fn)
    s = ratio(tn, tn + fp)
    out = dict(
        TP=tp,
        TN=tn,
        FP=fp,
        FN=fn,
        accuracy=ratio(tp + tn, len(y)),
        precision=ratio(tp, tp + fp),
        recall=r,
        specificity=s,
        BA=(r + s) / 2 if both else None,
        F1=ratio(2 * tp, 2 * tp + fp + fn),
        F2=ratio(5 * tp, 5 * tp + 4 * fn + fp),
        FPR=ratio(fp, fp + tn),
        FNR=ratio(fn, fn + tp),
        NPV=ratio(tn, tn + fn),
        MCC=float(matthews_corrcoef(y, x)) if both and len(set(x)) == 2 else None,
        kappa=float(cohen_kappa_score(y, x)) if len(set(x) | set(y)) > 1 else None,
        prevalence=float(y.mean()),
        predicted=float(x.mean()),
    )
    if q is not None:
        q = np.asarray(q, dtype=float)
        if q.shape != y.shape or not np.all((q >= 0) & (q <= 1)):
            raise ValueError()
        true_p = np.where(y == 1, q, 1 - q)
        out.update(
            Brier=float(np.mean((q - y) ** 2)),
            NLL=float(-np.log(true_p).mean()) if min(true_p) > 0 else None,
            AUROC=None,
            AP=None,
            PR_area=None,
        )
        if both:
            pr, re, _ = precision_recall_curve(y, q)
            out.update(
                AUROC=float(roc_auc_score(y, q)),
                AP=float(average_precision_score(y, q)),
                PR_area=float(auc(re, pr)),
            )
    return out


def paired(keys, truth, old, new, probs):
    if (
        len(keys) != 25
        or len(set(keys)) != 25
        or any(set(d) != set(keys) for d in (truth, old, new, probs))
    ):
        raise ValueError("panel")
    y, a, b, q = [np.array([d[k] for k in keys]) for d in (truth, old, new, probs)]
    prior = metrics(y, a)
    current = metrics(y, b, q)
    delta = {
        k: current[k] - v if v is not None and current[k] is not None else None
        for k, v in prior.items()
    }
    transitions = {
        str(t) + str(i) + str(j): int(((y == t) & (a == i) & (b == j)).sum())
        for t in (0, 1)
        for i in (0, 1)
        for j in (0, 1)
    }
    return prior, current, delta, transitions
