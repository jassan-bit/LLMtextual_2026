"""Prospective V3.1 vs V2 analysis. No model access or raw documents.

Rows of paired_ratio are *ordered families*, already matched across versions.
Each row contains (numerator V2, denominator V2, numerator V3.1, denominator V3.1).
Use totals within family, including all attempts in the numerator of time/cost.
"""
import csv
from math import comb, isfinite
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / 'results/colab/E1-ESTRUCTURA-V2-01/comparison.csv'
MODELS = ('B1', 'B2', 'B3')
N, REPLICATES, SEED = 17, 10_000, 1701


def family_weights(block=1):
    """Same circular block construction as colab_agreement.shared_draws on 17 families."""
    if block not in (1, 2, 4, 8):
        raise ValueError('Unregistered block length')
    rng = np.random.default_rng(SEED)
    starts = rng.integers(N, size=(REPLICATES, (N+block-1)//block))
    indices = ((starts[:, :, None] + np.arange(block)) % N).reshape(REPLICATES, -1)[:, :N]
    weights = np.zeros((REPLICATES, N), dtype=int)
    np.add.at(weights, (np.arange(REPLICATES)[:, None], indices), 1)
    weights.setflags(write=False)
    return weights


def paired_ratio(rows, weights):
    """Absolute contrast with common family draws. Undefined replicates suppress the CI."""
    x = np.asarray(rows, dtype=float)
    if x.shape != (N, 4) or not np.isfinite(x).all() or (x < 0).any():
        raise ValueError('Expected four nonnegative totals per family')
    w = np.asarray(weights)
    if (w.shape != (REPLICATES, N) or w.dtype.kind not in 'iu'
            or (w < 0).any() or not (w.sum(axis=1) == N).all()):
        raise ValueError('Invalid family draws')
    a, b, c, d = (float(z) for z in x.sum(axis=0))
    old, new = a/b if b else None, c/d if d else None
    delta = new-old if b and d else None
    r, s, t, u = (w @ x).T
    ok = (s > 0) & (u > 0)
    ci = None
    if ok.all():
        ci = np.quantile(t/u - r/s, [.025, .975]).tolist()
    return dict(v2=old, v31=new, delta=delta,
                relative_delta=delta/old if old and delta is not None else None,
                ci95=ci, undefined=int((~ok).sum()))


def mcnemar(gained, lost):
    """Two-sided exact binomial tail conditional on discordance."""
    if any(type(x) is not int or x < 0 for x in (gained, lost)):
        raise ValueError('Counts must be nonnegative integers')
    n = gained + lost
    tail = sum(comb(n, k) for k in range(min(gained, lost)+1))
    return min(1.0, 2*tail / 2**n)


def holm(p):
    """Adjust the three H1 tests as a single family."""
    if set(p) != set(MODELS) or any(not isfinite(v) or not 0 <= v <= 1 for v in p.values()):
        raise ValueError('Require one probability per reference model')
    result = {}
    previous = 0.
    for rank, key in enumerate(sorted(p, key=p.get)):
        previous = min(1., max(previous, (len(p)-rank)*p[key]))
        result[key] = previous
    return result


def compare_documents(keys, v2, v31):
    """Complete binary document outcomes keyed by (version, group) for each model.

    keys must be in time order. Multiple versions per family invalidate this exact
    17-pair design. A missing observation is never imputed as a failed document.
    """
    keys = list(keys)
    if (len(keys) != N or len({v for v, _ in keys}) != N
            or len({g for _, g in keys}) != N or not all(v and g for v, g in keys)):
        raise ValueError('Require 17 versions and 17 distinct provisional families')
    for arm in (v2, v31):
        if set(arm) != set(MODELS):
            raise ValueError('Incomplete model panel')
        for outcomes in arm.values():
            if set(outcomes) != set(keys) or any(type(x) is not bool for x in outcomes.values()):
                raise ValueError('Unmatched keys or unknown outcome')
    weights = {b: family_weights(b) for b in (1, 2, 4, 8)}
    report = {}
    for m in MODELS:
        data = [(int(v2[m][k]), 1, int(v31[m][k]), 1) for k in keys]
        gained = sum(a < c for a, _, c, _ in data)
        lost = sum(a > c for a, _, c, _ in data)
        metric = paired_ratio(data, weights[1])
        sensitivity = {str(b): paired_ratio(data, weights[b])['ci95'] for b in (2, 4, 8)}
        report[m] = dict(**metric, gained=gained, lost=lost, p_exact=mcnemar(gained, lost),
                         circular_block_intervals=sensitivity)
    for m, val in holm({m: row['p_exact'] for m, row in report.items()}).items():
        report[m]['p_holm'] = val
    return report


def favorable_power(complete, rescue, regress, alpha=.05/3):
    """Illustrative conditional probability of a significant gain, given fixed V2.

    Independent Bernoulli transitions, homogeneous within each baseline stratum.
    Default is the most restrictive Holm threshold, not joint panel power.
    """
    if (type(complete) is not int or not 0 <= complete <= N or not 0 < alpha < 1
            or not all(0 <= x <= 1 for x in (rescue, regress))):
        raise ValueError('Invalid scenario')
    def mass(k, n, p):
        return comb(n, k)*p**k*(1-p)**(n-k)
    return sum((mass(g, N-complete, rescue)*mass(l, complete, regress)
                for g in range(N-complete+1) for l in range(complete+1)
                if g > l and mcnemar(g, l) <= alpha), 0.0)


def design():
    """No V3.1 predictions. Enumerate favorable transition scenarios from V2 counts."""
    with V2.open(encoding='utf-8-sig', newline='') as stream:
        rows = [r for r in csv.DictReader(stream) if r['arm'] == 'structured']
    if len(rows) != 3 or {r['model'] for r in rows} != set(MODELS):
        raise ValueError('Missing V2 baseline')
    for r in rows:
        k = int(r['valid_documents'])
        if int(r['documents']) != N or not 0 <= k <= N:
            raise ValueError('Unexpected V2 denominator')
        for p in (.25, .50, .75, 1.0):
            for q in (0., .10):
                yield dict(model=r['model'], v2_complete=k, max_gain_docs=N-k,
                           rescue_assumed=p, regression_assumed=q,
                           favorable_prob_at_005=round(favorable_power(k,p,q,.05),8),
                           favorable_prob_at_005_over_3=round(favorable_power(k,p,q),8))


if __name__ == '__main__':
    import sys
    rows = list(design())
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
