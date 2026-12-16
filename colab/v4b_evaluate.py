"""Read-only CPU replay. Use evaluate_closed(userdata, private_directory, new_output_directory)."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
from colab.v4b_archive import store_for, PIN, FINGERPRINT
from src.v31_recovery import ReadOnly
from src.v4b_custody import Journal, names, digest, SLOTS
from src.v4b_stats import baseline, evaluate, historical, OLD
from src.v4b import verify, ROOT
from src.v4b_session import CFG, sha
from src.colab_agreement import freeze
from src.structured_audit import ARCHIVE
from src.v3_diagnostic import read_windows
from src.v31_contrasts import family_weights

HEAD = '4e6081dc3b327ac03c64c9e5052161b282b441f8'
PREVIOUS = '526a221fbd174d577b9e523018fcf6f67488de62'

def read_verified(folder, store):
    if store._head() != HEAD:
        raise ValueError('Unexpected archive version')
    journal = Journal(store, PIN)
    if len(journal.inventory) != 2*SLOTS+2:
        raise ValueError('Unfinished panel')
    binding = journal._get('binding.json')
    keys = binding['keys']
    if binding['protocol'] != FINGERPRINT or len(keys) != SLOTS or len(set(map(digest, keys))) != SLOTS:
        raise ValueError('Protocol mismatch')
    _, docs, _, a, b, _ = freeze(folder)
    if len(docs) != 17 or len(a) != 85 or len(b) != 85 or sum(a[k]['grade']==b[k]['grade'] for k in a) != 84:
        raise ValueError('Reference mismatch')
    with ZipFile(ARCHIVE) as z:
        refs = {(m,r['id'],r['window']):r for m in ('B1','B2','B3') for r in read_windows(z,m,docs)}

    def fetch(pair):
        i,k = pair
        claim,answer = [store._read(n,HEAD,store._known[n]) for n in names(i)]
        x = answer['payload']
        if not (claim['key']==answer['key']==k and digest(x)==answer['sha256']
                and not x['retries'] and x['output_tokens']==len(x['token_ids'])<=2048
                and x['output_sha256']==sha(x['raw']) and k['revision']==CFG['assets'][k['model']]['revision']):
            raise ValueError('Invalid envelope')
        w = refs[k['model'],k['doc'],k['window']]
        if k['text_hash'] != w['text_hash']:
            raise ValueError('Text changed')
        if x['complete']:
            view = verify(x['raw'],w['source'],k['arm'])
            if x['stop']!='EOS' or view['verified']!=x['verified'] or view['original']!=x['original']:
                raise ValueError('Reconstruction mismatch')
        return k,dict(x,claimed=claim['utc'])

    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(fetch,enumerate(keys)))
    if store._head() != HEAD:
        raise ValueError('Archive moved')
    return records

def intervals(panel):
    weights = family_weights(1)
    for (m,r),cases in panel.items():
        truth = np.asarray(cases['reference'])
        for version in ['V3.1','V4-B1','V4-B2']:
            p = np.asarray(cases[version],float)
            for name,good,base in [('penalized_accuracy',truth==p,np.ones_like(truth)),
                                   ('recall_minus1',(p==-1)&(truth==-1),truth==-1),
                                   ('coverage',p>=0,np.ones_like(truth)),
                                   ('gradable_recall',(p>=0)&(truth>=0),truth>=0)]:
                num,den = [x.sum(1) for x in (good,base)]
                a,b = weights@num,weights@den
                lo,hi = np.quantile(a/b,[.025,.975]) if b.min()>0 else (None,None)
                yield dict(model=m,reading=r,version=version,metric=name,estimate=num.sum()/den.sum() if den.sum() else None,
                           lower95=lo,upper95=hi,undefined=int((b==0).sum()))

def publishable(records,panel):
    scores,performance,matrices,tests = evaluate(records,panel)
    ledger = pd.DataFrame([dict(model=k['model'],version=k['arm'],input_tokens=k['input_tokens'],
        peak_GiB=x['peak_bytes']/2**30,reference_units=x['reference_units'],
        flags=int(bool(x.get('flags'))),pressure_windows=int(bool(x['pressure'])),
        exceptions=int(x['stop']=='exception'),start=x['claimed'],end=x['utc'],
        citations=sum(len(e['sentence_ids']) for d in (x['verified'] or []) for e in d['episodes']) if x['complete'] else 0)
        for k,x in records])
    counters = ledger.groupby(['model','version'],as_index=False).agg(
        dict(input_tokens='sum',peak_GiB='max',reference_units='sum',flags='sum',pressure_windows='sum',
             exceptions='sum',start='min',end='max',citations='sum'))
    perf = performance.merge(counters,validate='1:1')
    for key,name in [('readable_json','json_rate'),('schema','schema_rate'),('truncated','truncation_rate'),('valid_windows','window_rate')]:
        perf[name] = perf[key]/perf.attempts
    perf['document_rate'] = perf.valid_documents/perf.documents
    perf['mean_s'] = perf.seconds/perf.attempts
    perf['output_tokens_per_s'] = perf.output_tokens/perf.seconds
    all_scores = pd.concat([historical(),scores],ignore_index=True)
    all_scores['valid_accuracy'] = all_scores['micro_f1']
    all_perf = pd.concat([pd.read_csv(OLD/'performance.csv'),perf],ignore_index=True)
    all_cm = pd.concat([pd.read_csv(OLD/'confusion.csv',keep_default_na=False),matrices],ignore_index=True)
    all_cm['reference'] = all_cm.reference.replace({'NE':-1}).astype(int)
    all_cm = all_cm.rename(columns={'pred_NE':'pred_minus1'})
    tables = dict(scores=all_scores,performance=all_perf,matrices=all_cm,contrasts=tests,intervals=pd.DataFrame(intervals(panel)))
    if [len(t) for t in tables.values()] != [228,18,1080,96,72]:
        raise ValueError('Incomplete reporting tables')
    return tables

def evaluate_closed(userdata,folder,out):
    dest = Path(out).resolve()
    if dest.exists() or dest.is_relative_to(ROOT):
        raise ValueError('Output must be a new directory outside the repository')
    store,done = store_for(userdata)
    if done != SLOTS:
        raise ValueError('No evaluation before closure')
    records = read_verified(Path(folder),store)
    v31 = ReadOnly(userdata.get('GITHUB_TOKEN').strip(),userdata.get('E1_ARCHIVE_KEY').strip())
    pin = v31.close_snapshot(PREVIOUS)
    tables = publishable(records,baseline(Path(folder),v31,pin))
    dest.mkdir(mode=0o700,parents=True)
    for name,frame in tables.items():
        frame.to_csv(dest/(name+'.csv'),index=False,float_format='%.9g')
    return tables
