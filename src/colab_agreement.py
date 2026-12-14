"""Descriptive comparison of two closed v2 forms. No generation, consensus or test data."""
import argparse
import json
import re
from collections import Counter
from itertools import product

import numpy as np

from .common import DIM, PRO, SEED, read
from .colab_readings import agreement_report, collect, private, packet
from .colab_session import data
from .colab_report import load_runs
from .colab_audit import require
from .pilot_metrics import INVALID

B = 10_000


def sources(row):
    return {line.split(' | ', 1)[0] for ep in row['episodes']
            for line in re.split(r'\r?\n(?=(?:S\d{3,}|T000) \| )', ep['citations'])}


def freeze(folder):
    """Use the actual version, not the position in a shuffled packet."""
    folder = private(folder)
    refs, docs = data(folder)
    raw, readings, flags = {}, {}, set()
    expected = set(product(docs, DIM))
    assignment = read(PRO/'annotation/assignment.csv')
    for role in 'AB':
        name = 'lectura_A.json' if role == 'A' else 'lectura_B_humano_IA.json'
        row = json.loads(private(folder/name).read_text(encoding='utf-8-sig'))
        require(all(not x.get('pending_confirmation') and x.get('source_reviewed') is True
                    for x in row['answers'].values()), 'Reader confirmation missing')
        values = collect(row, docs, role)
        require(set(values) == expected, 'Incomplete paired forms')
        mapping, _ = packet(docs, role)
        tags = assignment[(assignment.reader_slot == role) & (assignment.stage == 'validation')]
        for t in tags.itertuples():
            require(t.text_hash == refs.at[t.version, 'sha256_version_textual'] and
                    t.group == refs.at[t.version, 'group_id'], 'Lineage mismatch')
        for code in row.get('review_flags', {}):
            p, d = code.split('-')
            require((mapping[p], d) in expected, 'Unknown review flag')
            flags.add((mapping[p], d))
        raw[role], readings[role] = row, values
    return refs, docs, raw, readings['A'], readings['B'], flags


def shared_draws(groups, block=1):
    """Draw whole provisional families in time order. Same weights for every dimension."""
    names = list(dict.fromkeys(groups))
    n = len(names)
    require(1 <= block <= n and all(names), 'Invalid families')
    rng = np.random.default_rng(SEED)
    starts = rng.integers(n, size=(B, (n + block - 1)//block))
    ids = ((starts[:, :, None]+np.arange(block)) % n).reshape(B, -1)[:, :n]
    counts = np.zeros((B, n), dtype=int)
    np.add.at(counts, (np.arange(B)[:, None], ids), 1)
    return counts[:, [names.index(g) for g in groups]]


def summarize(rows, weights):
    # Per document: exact, pairs, both NE, A only, B only, both numeric,
    # sum Jaccard, identical citation sets, disjoint citation sets.
    total = rows.sum(axis=0)
    reps = weights @ rows

    def metric(v, name):
        exact, n, nn, a, b, yy, j, _, _ = v.T
        with np.errstate(divide='ignore', invalid='ignore'):
            if name == 'exact':
                return exact/n
            if name == 'jaccard':
                return j/yy
            # Cohen kappa for numeric versus NE. Denominator is expected disagreement.
            return 1 - n*(a+b)/((a+yy)*(nn+a)+(b+yy)*(nn+b))

    out = dict(zip(('matches','pairs','both_NE','only_A','only_B','both_numeric',
                    'same_evidence','disjoint_evidence'), map(int, total[[0,1,2,3,4,5,7,8]])))
    for key in ['exact', 'kappa_bin', 'jaccard']:
        point = metric(total, key)
        sample = metric(reps, key)
        miss = int((~np.isfinite(sample)).sum())
        ci = np.quantile(sample, [.025, .975]).tolist() if not miss else None
        out[key] = dict(value=float(point) if np.isfinite(point) else None,
                        unsupported=miss, ci95=ci)
    return out


def counts(left, right):
    x, y = left['grade'], right['grade']
    a, b = x != 'NE', y != 'NE'
    l, r = sources(left), sources(right)
    shared = a and b
    return [x == y, 1, not a and not b, a and not b, b and not a, shared,
            len(l & r)/len(l | r) if shared else 0., shared and l == r, shared and not (l & r)]


def report(folder):
    refs, docs, _, a, b, flags = freeze(folder)
    ids = sorted(docs, key=lambda v:(refs.at[v,'date'], v))
    groups = [refs.at[v,'group_id'] for v in ids]
    independently = agreement_report(a, b)
    rows = np.array([[counts(a[v,d], b[v,d]) for d in DIM] for v in ids], float)
    weights = shared_draws(groups)
    combined = rows.sum(axis=1)
    all_exact = int((combined[:,0] == len(DIM)).sum())
    result = dict(rubric='v2', design='paired_assisted_nonblind', pre_adjudication=True,
                  documents=len(ids), families=len(set(groups)), exact_documents=all_exact,
                  flagged_pairs=len(flags), seed=SEED, replicates=B,
                  pooled=summarize(combined, weights),
                  sensitivity_block4=summarize(combined, shared_draws(groups, 4)),
                  dimensions={})
    for i, d in enumerate(DIM):
        values = summarize(rows[:,i], weights)
        original = independently[d]
        for name in ['exact','kappa_bin','jaccard']:
            x, y = values[name]['value'], original[name]
            require((x is None and y is None) or
                    (x is not None and y is not None and np.isclose(x, y)), 'Agreement check')
        values.update(kappa_w=original['kappa_w'], alpha_ord=original['alpha_ord'])
        result['dimensions'][d] = values
    result['grade_counts'] = {key:dict(sorted(Counter(x['grade'] for x in r.values()).items()))
                              for key, r in [('A',a),('B',b)]}
    evidence = [counts(a[k], b[k]) for k in a if a[k]['grade'] != 'NE'
                and b[k]['grade'] != 'NE' and not b[k].get('citation_review_pending')]
    result['evidence_without_pending_B_citations'] = dict(
        pairs=len(evidence), same=sum(int(x[7]) for x in evidence),
        jaccard=float(np.mean([x[6] for x in evidence])) if evidence else None)
    result['flagged_disagreements'] = sum(a[k]['grade'] != b[k]['grade'] for k in flags)
    # This diagnostic is conditional on zero predictions surviving consolidation.
    # Stop if that changes; do not infer a quality score in the general case.
    _, runs = load_runs()
    models = []
    for (m,arm),(windows, decisions, audit) in sorted(runs.items()):
        require(set(decisions)==set(ids) and all(decisions[v]['grades']==[INVALID]*len(DIM)
                and not audit['episodes'][v] for v in ids), 'Campaign changed: redo evaluation')
        models.append(dict(model=m,arm=arm, windows=len(windows),
                           readable=sum(x['json'] for x in windows),
                           valid_windows=sum(x['valid'] for x in windows),
                           valid_documents=sum(x['valid'] for x in decisions.values()),
                           invalid_dimensions=len(ids)*len(DIM), S=None, micro_F1=None))
    result['model_diagnostics'] = models
    sensitivity = {}
    for tag, reader in [('A',a),('B',b)]:
        n = sum(len(item['episodes']) for item in reader.values())
        sensitivity[tag] = dict(reference_episodes=n, tp=0, fp=0, fn=n,
                                micro_F1_if_used=0.0 if n else None,
                                missing_numeric_strata=[d for d in DIM if all(
                                    reader[v,d]['grade']=='NE' for v in ids)])
    result['conditional_empty_output_per_arm'] = sensitivity
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder')
    args = parser.parse_args()
    print(json.dumps(report(args.folder), ensure_ascii=False, indent=2, allow_nan=False))
