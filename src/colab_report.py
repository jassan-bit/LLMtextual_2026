"""Offline, fail-closed technical comparisons. Never access private text or run a model."""
from collections import Counter
from itertools import product, combinations
import json
import re
import numpy as np
from .common import DIM, RES, SEED, TAB, SPL, read, save
from .colab_session import SCOPE, ARMS, PLAN, SPECS, N, VALIDATION
from .pilot_metrics import GRADES, INVALID, merge
from .colab_audit import require, CATEGORIES

RUN = RES/'colab'/PLAN
DRAWS = 10000


def cohort():
    ids = read(SPL/'validation.csv').sort_values(['date','id_version'])
    spans = read(TAB/'segments.csv').query("particion=='validation'")
    expected = {(r.version,w) for r in spans.itertuples() for w in range(1,1+int(r.ventanas))}
    require(len(ids)==17 and ids.id_version.is_unique and len(expected)==N and
            {k for k,_ in expected}==set(ids.id_version), 'Unexpected cases')
    return ids, expected


def document_rows(rows, ids):
    out = {}
    for v in ids.id_version:
        items = sorted([x for x in rows if x['version']==v], key=lambda x:x['window'])
        require(bool(items),'Missing version')
        grades = merge([dict(grades=x['grades'],events=[]) for x in items])['grades']
        out[v] = dict(grades=grades, windows=len(items), valid=INVALID not in grades,
                      numeric=sum(g not in (INVALID,'NE') for g in grades),
                      abstentions=grades.count('NE'), invalid=grades.count(INVALID),
                      seconds=sum(w['elapsed_s'] for w in items))
    return out


def validate(run, mid, arm, ids, expected, planned):
    rows = run['rows']
    require(run['plan']==PLAN and run['stage']=='validation' and run['model']==mid and
            run['revision']==SPECS.loc[mid,'revision'] and run['arm']==arm and
            run['grade_order']==''.join(DIM), 'Wrong revision, study or order')
    require(len(rows)==run['windows']==N and run['documents']==17 and
            {(r['version'],r['window']) for r in rows}==expected, 'Missing or duplicate window')
    for r in rows:
        g = r['grades']
        require(len(g)==len(DIM) and set(g)<=set(GRADES+[INVALID]), 'Grade')
        require(type(r['valid']) is bool and type(r['json']) is bool and
                (type(r['schema']) is bool if r['json'] else r['schema'] is None) and
                r['valid']==(INVALID not in g) and (not r['valid'] or r['schema']), 'Invalid flag')
        require(np.isfinite(r['elapsed_s']) and r['elapsed_s']>=0 and r['peak_bytes']>0 and
                0<r['output_tokens']<=1024 and r['input_tokens']>0 and
                r['stop'] in ('limit','EOS') and (r['stop']!='limit' or r['output_tokens']==1024)
                and re.fullmatch('[0-9a-f]{64}',r['output_sha256']), 'Resource or hash')
    require(sum(r['input_tokens'] for r in rows)==int(planned.input_total) and
            max(r['input_tokens'] for r in rows)==int(planned.input_peak), 'Token mismatch')
    docs = document_rows(rows, ids)
    require(sum(w['valid'] for w in rows)==run['valid'] and
            sum(r['valid'] for r in docs.values())==run['valid_documents'], 'Grade replay failed')
    return docs


def load_runs(root=RUN, audit=True):
    ids, expected = cohort()
    plan = read(root/'preflight_tokens.csv').set_index(['model','condition'],verify_integrity=True)
    evidence = json.loads((root/'audit_a100.json').read_text()) if audit else None
    if audit:
        require(evidence['plan']==PLAN and evidence['validation']==VALIDATION and
                evidence['attempts']==174, 'Audit scope')
    runs = {}
    for mid,arm in product(SCOPE,ARMS):
        name = mid+'_'+arm
        trial = json.loads((root/(name+'.json')).read_text())
        docs = validate(trial,mid,arm,ids,expected,plan.loc[(mid,arm)])
        extra = evidence['conditions'][name] if audit else {}
        if audit:
            require(len(extra['reasons'])==N and set(extra['reasons'])<=CATEGORIES and
                    sum(extra['first_issue'].values())==N and set(extra['episodes'])==set(docs)
                    and len(extra['request_hashes'])==N and
                    'A100' in extra['meta']['hardware'] and extra['meta']['precision']=='BF16',
                    'Audit content')
            require(all((reason=='válida')==w['valid'] for reason,w in zip(extra['reasons'],
                    trial['rows'],strict=True)), 'Reason mismatch')
        runs[mid,arm] = (trial['rows'],docs,extra)
    return ids,runs


def pct(x, q):
    return float(np.percentile(x,q,method='linear'))


def pairs(ids, runs):
    """Document success, paired exploratory percentile intervals by provisional group."""
    groups = list(dict.fromkeys(ids.group_id))
    order = ids.id_version.tolist()
    numerators = {k:np.array([int(docs[v]['valid']) for v in order]) for k,(_,docs,_) in runs.items()}
    pairs = [((m,'compact'),(m,'original')) for m in SCOPE]
    pairs.extend(((l,a),(r,a)) for a in ARMS for l,r in combinations(SCOPE,2))
    membership = (np.asarray(groups)[:,None]==ids.group_id.to_numpy()[None,:]).astype(int)
    for block in (1,4):
        n = len(groups)
        rng = np.random.default_rng(SEED)
        starts = rng.integers(n,size=(DRAWS,(n+block-1)//block))
        draw = ((starts[:,:,None]+np.arange(block))%n).reshape(DRAWS,-1)[:,:n]
        weights = membership[draw].sum(1)
        for left,right in pairs:
            diff = numerators[left]-numerators[right]
            delta = (weights@diff)/weights.sum(1)
            lo,hi = np.quantile(delta,[.025,.975])
            yield dict(left='_'.join(left),right='_'.join(right),groups=n,block=block,
                 documents=len(diff),only_left=int((diff>0).sum()),only_right=int((diff<0).sum()),
                 delta_pp=100*diff.mean(),ci_low_pp=100*lo,ci_high_pp=100*hi,
                 degenerate=bool(np.ptp(delta)==0),seed=SEED,replicates=DRAWS)


def main(root=RUN):
    ids,runs = load_runs(root)
    metrics, docs_out, fail, windows = [], [], [], []
    for (m,a),(rows,docs,extra) in runs.items():
        durations = [w['elapsed_s'] for w in rows]
        elapsed = sum(durations)
        doc_times = [d['seconds'] for d in docs.values()]
        reasons = Counter(extra['reasons'])
        require(sum(reasons.values())==N,'Incomplete diagnostics')
        for issue, count in sorted(extra['first_issue'].items()):
            fail.append(dict(model=m,arm=a,first_issue=issue,windows=count))
        records = [r for d in docs.values() for r in d['grades']]
        metrics.append(dict(model=m,identifier=SPECS.loc[m,'modelo'],arm=a,
            documents=len(docs),windows=N,syntax=sum(w['json'] for w in rows),
            schema=sum(w['schema'] is True for w in rows),valid_windows=reasons['válida'],
            valid_documents=sum(d['valid'] for d in docs.values()),
            invalid_dimensions=records.count(INVALID),NE=records.count('NE'),
            numeric=sum(d['numeric'] for d in docs.values()),
            event_count=sum(map(len,extra['episodes'].values())),
            cap=sum(w['stop']=='limit' for w in rows),tokens_in=sum(w['input_tokens'] for w in rows),
            tokens_out=sum(w['output_tokens'] for w in rows),generation_s=elapsed,
            window_p50_s=pct(durations,50),window_p95_s=pct(durations,95),
            doc_p50_s=pct(doc_times,50),doc_p95_s=pct(doc_times,95),
            peak_GiB=max(w['peak_bytes'] for w in rows)/2**30,
            gpu_h_per_1000_docs=elapsed*1000/(3600*len(docs)),
            estimated_compute_units_per_1000_docs=13.1*elapsed*1000/(3600*len(docs)),
            cost_currency=None,S=None,micro_F1=None))
        for v,d in docs.items():
            docs_out.append(dict(model=m,arm=a,version=v,windows=d['windows'],valid=d['valid'],
                              generation_s=d['seconds'],**dict(zip(DIM,d['grades']))))
        for w,reason,request in zip(rows,extra['reasons'],extra['request_hashes'],strict=True):
            windows.append(dict(model=m,arm=a,version=w['version'],window=w['window'],
                                request_sha256=request,output_sha256=w['output_sha256'],reason=reason,
                                input_tokens=w['input_tokens'],output_tokens=w['output_tokens'],
                                seconds=w['elapsed_s'],stop=w['stop']))
    require(len(windows)==174 and len(docs_out)==102 and
            sum(w['input_tokens'] for w in windows)==439453, 'Incomplete pilot')
    save(metrics,root/'summary.csv')
    save(docs_out,root/'documents.csv')
    save(fail,root/'format_errors.csv')
    save(windows,root/'windows.csv')
    save(list(pairs(ids,runs)),root/'document_pairs.csv')
    print('OK: 6 condiciones, 17 versiones por condición, 174 intentos. Sin inferencia.')


if __name__=='__main__':
    main()
