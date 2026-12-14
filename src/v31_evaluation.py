"""Read-only, post-closure V3.1 evaluation. Expose only aggregate results.

The caller runs this in an authorized temporary environment, provides a read-only
GitHubVault with a verified index and passes private input paths. No generation.
"""
from datetime import datetime
from math import isfinite
import json
import re
from zipfile import ZipFile

import numpy as np

from .colab_agreement import freeze
from .colab_report import load_runs
from .common import DIM
from .route63 import consolidate, diagnose
from .route63_colab import sha
from .structured_audit import audit, ARCHIVE, RUN, schedule
from .structured_v3 import expand
from .v3_custody import INDEX, MEMBERS, PLAN, SLOTS, digest, names, slot_id
from .v3_diagnostic import BAD, metric, profile, read_windows, semantic
from .v3_session import CONFIG, VALIDATION, canonical
from .v31_contrasts import MODELS, compare_documents, paired_ratio, family_weights
from .v31_preflight import release, require
from .v31_reference import historical, semantic_counts, costs, ratio


def read_closed(store, pinned, refs):
    """No initialize, bind, claim, recovery writes, retries, or raw files."""
    inventory=store.inventory()
    require(inventory=={k:slot_id(k) for k in MEMBERS},'Incomplete archive or foreign member')
    get=lambda k: store.get(k,inventory[k])
    idx=get(INDEX)
    require(digest(idx)==pinned and idx['plan']==PLAN and idx['folder']==store.folder
            and {INDEX:idx['index'],'binding.json':idx['binding'],**idx['files']}==inventory,
            'Index does not match')
    spec=dict(get('binding.json'))
    keys=spec.pop('keys')
    man=release()
    fixed=man['sha256']
    auth=spec['release']
    require(spec['plan']==PLAN and spec['validation']==VALIDATION and spec['runtime']==CONFIG['runtime']
            and re.search(r'(?<![A-Z0-9])A100(?![A-Z0-9])',spec['hardware'].upper())
            and spec['setup']==fixed['protocol/route63/structured_v3.json']==auth['settings']
            and spec['code']==fixed['src/v3_session.py']==auth['runner']
            and spec['grammar']==fixed['src/structured_v3.py'] and auth['kit']==man['kit_id']
            and auth['plan']==PLAN and auth['approved'] is True and auth['registry']==pinned
            and auth['maximum']==len(keys)==SLOTS,'Invalid run binding')
    windows=schedule()[1]
    result={m:[] for m in MODELS}
    previous=None
    for i,k in enumerate(keys):
        m=MODELS[i//29]
        doc,n,span=windows[i%29]
        asset=CONFIG['assets'][m]
        require((k['model'],k['doc'],k['window'],k['span'])==(m,doc,n,span)
                and refs.at[doc,'sha256_version_textual']==k['text_hash']
                and spec['snapshots'][m]==asset['snapshot'] and k['revision']==asset['revision']
                and k['protocol']==sha(canonical(spec)) and k['input_tokens']>0,'Window mismatch')
        a,r=map(get,names(i))
        x=r['payload']
        require(a['key']==k==r['key'] and r['sha256']==digest(x),'Damaged result')
        start,end=map(datetime.fromisoformat,[a['utc'],x['utc']])
        require(start<=end and (previous is None or previous<=start),'Chronology mismatch')
        previous=end
        result[m].append((k,x))
    for m,rows in result.items():
        require(sha(''.join(k['message'] for k,_ in rows))==CONFIG['assets'][m]['input_digest']
                and sum(k['input_tokens'] for k,_ in rows)==CONFIG['assets'][m]['input_tokens'],
                'Input fingerprint mismatch')
    return result


def validate_response(x,source):
    """Re-expand only complete outputs. Never interpret or complete a prefix."""
    tokens=x['token_ids']
    size=len(tokens)
    stops=set(x['stop_ids'])
    require(x['retries']==0 and x['output_sha256']==sha(x['raw'])
            and x['output_tokens']==size<=2048 and x['stop'] in ('EOS','limit','exception')
            and isfinite(x['seconds']) and x['seconds']>0 and x['peak_bytes']>0
            and set(x['token_counts'])==set(DIM) and sum(x['token_counts'].values())==size
            and all(isinstance(n,int) and n>=0 for n in x['token_counts'].values())
            and len(x['changed_positions'])==x['changed_argmax']<=size
            and len(x['pressure_positions'])==x['budget_steps'],'Invalid trace counters')
    eos=bool(tokens and tokens[-1] in stops)
    require((x['stop']=='exception')==x['trace_only'] and not stops.intersection(tokens[:-1])
            and (x['trace_only'] or (eos==(x['stop']=='EOS') and (eos or size==2048))),
            'Stop rule mismatch')
    syntax=diagnose(x['raw'],source)['syntax']
    require(syntax==x['syntax'],'JSON mismatch')
    if not x['complete']:
        require(not x['automatic_pass'],'Incomplete result cannot pass')
        return None
    require(eos and not x['trace_only'] and syntax and x['schema'],'Missing closure')
    expanded,notes=expand(x['raw'],source)
    require(expanded==x['records'] and set(notes)<=set(x['flags']),'Expansion mismatch')
    return expanded


def semantic_summary(y,p):
    s=metric(y,p)
    mat=np.asarray(s['matrix'])[:, :5]
    tn=int(mat[0,0])
    fp=int(mat[0,1:].sum())
    more=semantic_counts(s['matrix'])
    # Classwise summaries use valid outputs. NE is a class, never an ordinal grade.
    more['specificity']=[]
    for i in range(5):
        neg=int(mat.sum()-mat[i].sum())
        false_pos=int(mat[:,i].sum()-mat[i,i])
        more['specificity'].append(ratio(neg-false_pos,neg))
    return dict(**s,specificity_numeric=ratio(tn,tn+fp),details=more)


def comparison(ids, grades2, grades3, ref, draws):
    """Paired H4, H5 and descriptive H7 counts for one reading."""
    output={}
    for d in ['all']+DIM:
        cols=range(len(DIM)) if d=='all' else [DIM.index(d)]
        groups=[[(ref[i,DIM[j]]['grade'],grades2[i][j],grades3[i][j]) for j in cols] for i in ids]
        y,old,new=map(list,zip(*(t for group in groups for t in group)))
        def paired(fn):
            family=[[sum(fn(t,k)[l] for t in g) for k in (1,2) for l in (0,1)] for g in groups]
            return {str(k):paired_ratio(family,w) for k,w in draws.items()}
        def numeric(t,k):
            a=t[0]!='NE'
            b=t[k] not in ('NE',BAD)
            return (2*int(a and b),int(a and t[k]!=BAD)+int(b))
        both=lambda t:BAD not in t[1:]
        zero=lambda t,k:int(t[k]=='0' and t[0]=='NE')
        def segment(rows):
            return dict(decisions=len(rows),v2_hits=sum(t[1]==t[0] for t in rows),
                        v31_hits=sum(t[2]==t[0] for t in rows))
        output[d]=dict(v2=semantic_summary(y,old),v31=semantic_summary(y,new),
            exact=paired(lambda t,k:(t[k]==t[0],1)),
            common=paired(lambda t,k:(both(t) and t[k]==t[0],both(t))),
            numeric_f1=paired(numeric),
            zero_given_ne=paired(lambda t,k:(zero(t,k),t[0]=='NE')),
            ne_given_zero=paired(lambda t,k:(zero(t,k),t[k]=='0')),
            shared=segment([t for g in groups for t in g if both(t)]),
            recovered=segment([t for g in groups for t in g if t[1]==BAD and t[2]!=BAD]),
            lost=segment([t for g in groups for t in g if t[1]!=BAD and t[2]==BAD]))
    return output


def by_document(ids,rows):
    grouped={d:[x for x in rows if x['id']==d] for d in ids}
    return {d:consolidate(r)['grades'] if all(w['complete'] for w in r) else [BAD]*5
            for d,r in grouped.items()}


def structure(ids, rows2, rows3, draws):
    def family(rows,d):
        return [r for r in rows if r['id']==d]
    def effect(fn):
        data=[[*fn(family(rows2,d)),*fn(family(rows3,d))] for d in ids]
        return {str(b):paired_ratio(data,w) for b,w in draws.items()}
    duration=lambda g:sum(x['seconds'] for x in g)
    result=dict(truncation=effect(lambda g:(sum(x['stop'] in ('limit','límite') for x in g),len(g))),
                cost_seconds=effect(lambda g:(duration(g),all(x['complete'] for x in g))),
                valid_window=effect(lambda g:(sum(x['complete'] for x in g),len(g))),
                dimensions={})
    for d in DIM:
        result['dimensions'][d]=dict(
            valid=effect(lambda g:(sum(x['complete'] for x in g),len(g))),
            started=effect(lambda g:(sum(x['token_counts'].get(d,0)>0 for x in g),len(g))),
            token_share=effect(lambda g:(sum(x['token_counts'].get(d,0) for x in g),
                                         sum(x['output_tokens'] for x in g))))
    return result


def window_aggregates(rows):
    times=[w['seconds'] for w in rows]
    return dict(p95_s=float(np.quantile(times,.95)),mean_s=float(np.mean(times)),
        started={d:sum(w['token_counts'].get(d,0)>0 for w in rows) for d in DIM},
        token_counts={d:sum(w['token_counts'].get(d,0) for w in rows) for d in DIM},
        grammar_share=ratio(sum(w['changed_argmax'] for w in rows),sum(w['output_tokens'] for w in rows)),
        valid_per_dimension={d:sum(w['complete'] for w in rows) for d in DIM},
        lexical_checks=semantic(rows))


def analyze(store,pinned,folder):
    """No raw outputs, credentials, identifiers or document-level arrays are returned."""
    baseline=historical()
    refs,docs,_,a,b,_=freeze(folder)
    require(len(a)==len(b)==85 and sum(a[k]['grade']==b[k]['grade'] for k in a)==84,'Reading mismatch')
    ids=sorted(docs,key=lambda v:(refs.at[v,'date'],v))
    keys=[(v,refs.at[v,'group_id']) for v in ids]
    require(audit(ARCHIVE,folder)==json.loads((RUN/'audit.json').read_bytes()),'V2 replay')
    _,legacy=load_runs()
    models=read_closed(store,pinned,refs)
    draws={block:family_weights(block) for block in (1,2,4,8)}
    out=dict(baseline=baseline,readings='A and AI-assisted B, prior exposure to A',adjudicated=False,
             sampling_unit='family',seed=1701,replicates=10000,models={})
    old,new={},{}
    for m,paired in models.items():
        with ZipFile(ARCHIVE) as z:
            rows2=read_windows(z,m,docs)
        rows3=[]
        for (k,x),w in zip(paired,rows2,strict=True):
            require((k['doc'],k['window'],k['text_hash'])==(w['id'],w['window'],w['text_hash']),'Unpaired')
            w['token_counts']={p['dim']:p['tokens'] for p in profile(m,w)}
            rec=validate_response(x,w['source'])
            rows3.append(dict(x,id=k['doc'],window=k['window'],source=w['source'],
                              text_hash=k['text_hash'],raw=canonical(rec) if rec else ''))
        g2,g3=(by_document(ids,rows) for rows in (rows2,rows3))
        old[m],new[m]=({key:BAD not in g[key[0]] for key in keys} for g in (g2,g3))
        n=sum(new[m].values())
        total=lambda field:sum(x[field] for x in rows3)
        predicted=[(g3[i][j],a[i,d]['grade'],b[i,d]['grade']) for i in ids for j,d in enumerate(DIM)]
        require(n==sum(all(r['complete'] for r in rows3 if r['id']==v) for v in ids),
                'Document coverage does not match the window product')
        out['models'][m]=dict(documents=n,windows=total('complete'),syntax=total('syntax'),
            v2_aggregates=window_aggregates(rows2),v31_aggregates=window_aggregates(rows3),
            pressure_steps=total('budget_steps'),limit_hits=sum(x['output_tokens']==2048 for x in rows3),
            alerts={flag:sum(flag in r['flags'] for r in rows3) for flag in (
                'budget_pressure','unfinished','repeated_episode','title_only','long_id_list',
                'zero_without_affirmation','decoder_failure','generation_exception','no_eos')},
            v1_diagnostics={arm:dict(p95_s=float(np.quantile(
                [r['elapsed_s'] for r in legacy[m,arm][0]],.95)),valid_per_dimension={
                    d:sum(r['grades'][j]!=BAD for r in legacy[m,arm][0]) for j,d in enumerate(DIM)},
                by_reference={role:{d:semantic_summary(
                    [read[v,d]['grade'] for v in ids],
                    [legacy[m,arm][1][v]['grades'][j] for v in ids])
                    for j,d in enumerate(DIM)} for role,read in [('A',a),('B',b)]})
                for arm in ('original','compact')},
            schema=total('schema'),truncated=sum(x['stop']=='limit' for x in rows3),
            exceptions=sum(x['stop']=='exception' for x in rows3),no_flags=total('automatic_pass'),
            pressure_windows=sum(bool(x['budget_steps']) for x in rows3),citations=total('citations'),
            literal_count=sum(diagnose(x['raw'],x['source'])['literal_count'] for x in rows3 if x['complete']),
            support=None,episode_f1=None,peak_bytes=max(x['peak_bytes'] for x in rows3),
            p95_s=float(np.quantile([x['seconds'] for x in rows3],.95)),
            input_tokens=sum(k['input_tokens'] for k,x in paired),changed=total('changed_argmax'),
            operating=costs(total('seconds'),n,total('output_tokens')),
            zero=sum(p=='0' for p,_,_ in predicted),both_NE_zero=predicted.count(('0','NE','NE')),
            structural_effects=structure(ids,rows2,rows3,draws),readings={
                role:comparison(ids,g2,g3,read,draws) for role,read in [('A',a),('B',b)]},
            v1={arm:{role:semantic_summary([read[v,d]['grade'] for v in ids for d in DIM],
                [g for v in ids for g in legacy[m,arm][1][v]['grades']]) for role,read in [('A',a),('B',b)]}
                for arm in ('original','compact')})
    out['completion']=compare_documents(keys,old,new)
    for m,s in out['models'].items():
        for role in 'AB':
            observed=s['readings'][role]['all']['v2']
            baseline_row=next(x for x in baseline['comparisons'] if x['model']==m and x['version']=='V2')
            require(all(observed['details'][k]==v for k,v in baseline_row['readings'][role].items()),
                    'Historical result differs')
        require(s['operating']['output_tokens']==sum(s['v31_aggregates']['token_counts'].values()),
                'Token totals differ')
    return out
