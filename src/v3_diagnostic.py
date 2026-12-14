"""E1, descriptive V2 replay. Local only. No results at the individual level."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np
from .colab_agreement import freeze, shared_draws
from .common import DIM, RES
from .route63 import consolidate
from .structured_audit import ARCHIVE, RUN, SCOPE, audit, get_json, require, schedule

OUT = RES/'diagnostics'/'e1_v3'
# Repeated key "dimension" in the archived suffix, not character estimates.
MARKERS = dict(B1=42539, B2=43639, B3=40676)
LABELS = ['NE','0','1','2','3']
BAD = '⊥'
JS = r'"(?:[^"\\]|\\.)*"'
FIELDS = re.compile(r'"(justification|actor|event|exposure|missing_fact)":(' + JS + ')')
DECODER = json.JSONDecoder()
ABSENT = re.compile(r'\bno evidence\b|\bdoes not (?:state|mention|provide|describe|indicate|report)\b', re.I)


def letters(t):
    return any(c.isalnum() for c in t) and t.strip().lower() not in ('null','none','n/a')


def ratio(a,b):
    return round(float(a/b),6) if b else None


def profile(mid, row):
    """Censored lengths use only completed strings. Never repair the suffix."""
    raw = row['raw']
    blocks = [x.start() for x in re.finditer(r'\{"dimension":', raw)]
    positions = [i for i,t in enumerate(row['token_ids']) if t == MARKERS[mid]]
    require(len(blocks) == len(positions) and positions[0] == 2, 'Unknown marker alignment')
    positions[0] = 0
    positions.append(len(row['token_ids']))
    blocks.append(len(raw))
    dims = []
    for i in range(len(blocks)-1):
        s = raw[blocks[i]:blocks[i+1]]
        require(s.startswith('{"dimension":"'+DIM[i]+'"'), 'Order')
        fields = [(f,json.loads(x)) for f,x in FIELDS.findall(s)]
        quotes, ids, episodes, chars = [], [], [], []
        for hit in re.finditer(r'"sentence_ids":\[',s):
            seq = s[hit.end():].split(']',1)[0]
            ids.append(len(re.findall(r'"[ST]\d+"',seq)))
        for hit in re.finditer(r'"quotes":\[',s):
            tail = s[hit.end():]
            while tail.startswith('"'):
                try:
                    q,end = DECODER.raw_decode(tail)
                except json.JSONDecodeError:
                    break
                quotes.append(q)
                if tail[end:end+1] != ',': break
                tail = tail[end+1:]
        for hit in re.finditer(r'\{"actor":',s):
            try:
                obj,end = DECODER.raw_decode(s,hit.start())
            except json.JSONDecodeError:
                continue
            episodes.append(json.dumps(obj,sort_keys=True))
        for hit in re.finditer(r'"quotes":\[', s):
            try:
                _,end = DECODER.raw_decode(s,hit.end()-1)
            except json.JSONDecodeError:
                end = len(s)
            chars.append(end-hit.start())
        dims.append(dict(dim=DIM[i], tokens=positions[i+1]-positions[i],
                         justification=[len(t) for key,t in fields if key=='justification'],
                         closed_quotes=[len(t) for t in quotes],
                         duplicates=len(episodes)-len(set(episodes)),
                         repeated_quotes=len(quotes)-len(set(quotes)), ids=ids,
                         episodes=len(episodes), started=s.count('{"actor":'),
                         quote_chars=sum(chars), chars=len(s),
                         cut=int(not row['complete'] and i==len(blocks)-2)))
    require(sum(d['tokens'] for d in dims)==row['output_tokens'],'Length conservation')
    return dims


def describe(values):
    if not values: return dict(n=0,mean=None,p50=None,p95=None,maximum=None)
    return dict(n=len(values),mean=round(float(np.mean(values)),2),
                p50=float(np.median(values)),p95=round(float(np.quantile(values,.95)),2),
                maximum=int(max(values)))


def summarize(records):
    out = []
    for d in ['all']+list(DIM):
        rows=[t for r in records for t in r if t['dim']==d or d=='all']
        total=lambda key:sum(t[key] for t in rows)
        seq=lambda key:[x for t in rows for x in t[key]]
        out.append(dict(dimension=d,reached=len(rows),cut=total('cut'),tokens=total('tokens'),
            tokens_per_reached_record=describe([t['tokens'] for t in rows]),
            justification_chars=describe(seq('justification')),ids_per_list=describe(seq('ids')),
            lists_10plus=sum(n>=10 for n in seq('ids')),quotes_chars=describe(seq('closed_quotes')),
            quotes_200plus=sum(x>=200 for x in seq('closed_quotes')),
            quote_char_share=ratio(total('quote_chars'),total('chars')),
            repeated_exact_quotes=total('repeated_quotes'),episodes_started=total('started'),
            episodes_closed=total('episodes'),duplicate_exact_episodes=total('duplicates')))
    return out


def metric(y,p):
    """Five-class agreement on valid pairs only. Invalids remain in the sixth column."""
    if len(y)!=len(p) or set(y)-set(LABELS) or set(p)-set(LABELS+[BAD]):
        raise ValueError('Unexpected labels')
    mat=np.zeros((5,6),dtype=int)
    for a,b in zip(y,p): mat[LABELS.index(a),(LABELS+[BAD]).index(b)]+=1
    c=mat[:,:5]
    n=int(c.sum())
    data=dict(matrix=mat.tolist(),n=len(y),valid=n,
              valid_accuracy=ratio(np.trace(c),n),penalized_exact=ratio(np.trace(c),len(y)),
              numeric_coverage=ratio(c[:,1:].sum(),len(y)),abstention=ratio(c[:,0].sum(),len(y)))
    tp=c[1:,1:].sum()
    data.update(precision_numeric=ratio(tp,c[:,1:].sum()),recall_numeric=ratio(tp,c[1:,:].sum()),
                f1_numeric=ratio(2*tp,c[:,1:].sum()+c[1:,:].sum()),
                micro_f1_label=ratio(np.trace(c),n))
    support=c.sum(axis=1)+c.sum(axis=0)
    f1=[ratio(2*c[i,i],support[i]) for i in range(5)]
    data['f1_by_label']=f1
    data['macro_f1_all_five']=round(float(np.mean(f1)),6) if all(c.sum(axis=1)>0) else None
    data['macro_f1_union']=round(float(np.mean([v for v in f1 if v is not None])),6) if n else None
    def kappa(a,dist):
        size=a.sum()
        if (a.sum(axis=1)>0).sum()<2 or (a.sum(axis=0)>0).sum()<2: return None
        expected=(dist*np.outer(a.sum(axis=1),a.sum(axis=0))).sum()
        return ratio(expected-size*(a*dist).sum(),expected)
    binary=np.array([[c[0,0],c[0,1:].sum()],[c[1:,0].sum(),tp]])
    dist=np.abs(np.subtract.outer(np.arange(4),np.arange(4)))
    data.update(kappa_evaluable=kappa(binary,1-np.eye(2)),
                kappa_nominal=kappa(c,1-np.eye(5)),mutually_numeric=int(tp),
                mae_ordinal=ratio((dist*c[1:,1:]).sum(),tp),
                kappa_linear=kappa(c[1:,1:],dist),
                over=int(np.triu(c[1:,1:],1).sum()),under=int(np.tril(c[1:,1:],-1).sum()))
    return data


def ci(draws, a, b):
    num=draws @ np.asarray(a)
    den=draws @ np.asarray(b)
    ok=den>0
    return dict(value=ratio(sum(a),sum(b)),undefined=int((~ok).sum()),
                ci95=np.quantile(num/den,[.025,.975]).round(6).tolist() if ok.all() else None)


def contrast(ids, pred, ref, draws):
    out={}
    for d in ['all']+list(DIM):
        fields=list(DIM) if d=='all' else [d]
        pairs=[[(ref[v,k]['grade'],pred[v][DIM.index(k)]) for k in fields] for v in ids]
        y,p=zip(*(pair for part in pairs for pair in part))
        stats=metric(y,p)
        hits=[sum(a==b for a,b in part) for part in pairs]
        valid=[sum(b!=BAD for a,b in part) for part in pairs]
        stats['agreement_bootstrap']=ci(draws,hits,valid)
        stats['penalized_bootstrap']=ci(draws,hits,[len(fields)]*len(ids))
        out[d]=stats
    return out


def semantic(rows):
    flags=Counter()
    for row in rows:
        if not row['complete']: continue
        for t in json.loads(row['raw']):
            g=t['grade']
            flags['valid_window_grades']+=1
            if g=='NE':
                flags['NE']+=1
                flags['empty_missing_fact']+=int(not letters(t['missing_fact']))
                continue
            flags['numeric']+=1
            flags['zero']+=int(g=='0')
            flags['zero_absence_language']+=int(g=='0' and bool(ABSENT.search(t['justification'])))
            flags['nonlexical_reason']+=int(not letters(t['justification']))
            eps=t['episodes']
            flags['no_lexical_exposure']+=int(not any(letters(e['exposure']) for e in eps))
            flags['title_only']+=int(all(e['sentence_ids']==['T000'] for e in eps))
            for e in eps:
                flags['episodes']+=1
                flags['empty_actor']+=int(not letters(e['actor']))
                flags['empty_event']+=int(not letters(e['event']))
                flags['empty_exposure']+=int(not letters(e['exposure']))
                src=' '.join(row['source'][k] for k in e['sentence_ids'])
                if letters(e['actor']):
                    flags['actor_text_absent_in_sentences']+=int(e['actor'].casefold() not in src.casefold())
                flags['short_citations']+=sum(len(q.strip())<5 for q in e['quotes'])
                flags['citations']+=len(e['quotes'])
                flags['literal']+=sum(q in row['source'][k] for k,q in zip(e['sentence_ids'],e['quotes'],strict=True))
    return dict(**flags, literal_fidelity=ratio(flags['literal'],flags['citations']),
                semantic_fidelity=None,hallucination_rate=None,adjudicated_S=None,episode_micro_F1=None)


def read_windows(archive,mid,docs):
    rows=[]
    for doc,n,span in schedule()[1]:
        x=json.loads(archive.read(f'{mid}/{doc}-{n}.json'))['payload']
        a,b=map(int,span.split('-'))
        ref=docs[doc]
        x.update(id=doc,window=n,text_hash=x['identity']['text_hash'],
                 source={k:ref[k] for k in ['T000']+list(ref)[a:b+1]})
        rows.append(x)
    return rows


def run(private, dest=OUT):
    replay=audit(ARCHIVE,private)
    require(replay==get_json(RUN/'audit.json'),'Replay differs')
    refs,docs,_,ra,rb,_=freeze(private)
    ids=sorted(docs,key=lambda v:(refs.at[v,'date'],v))
    require(sum(ra[k]['grade']==rb[k]['grade'] for k in ra)==84,'Unexpected reference pair')
    weights=shared_draws([refs.at[v,'group_id'] for v in ids])
    results=dict(replay_sha256=replay['archive_sha256'],draws=len(weights),seed=1701,
                 labels=LABELS,extra_column=BAD,adjudicated=False,models={})
    bymodel={}
    with ZipFile(ARCHIVE) as z:
        for m in SCOPE:
            rows=read_windows(z,m,docs)
            parts=[profile(m,r) for r in rows]
            bydoc={v:[x for x in rows if x['id']==v] for v in ids}
            pred={v:consolidate(w)['grades'] for v,w in bydoc.items()}
            bymodel[m]=pred
            spec=get_json(RUN/f'{m}_summary.json')
            time=sum(x['seconds'] for x in rows)
            slices={k:summarize([d for d,x in zip(parts,rows) if filter_(x)]) for k,filter_ in
                    [('all',lambda r:True),('cut',lambda r:not r['complete']),('valid',lambda r:r['complete'])]}
            def many_ids(block):
                return any(i>=10 for t in block for i in t['ids'])
            tally=lambda fn:[sum(fn(x) for x in bydoc[v]) for v in ids]
            wins=tally(lambda x:1)
            valid=[int(BAD not in pred[v]) for v in ids]
            info=dict(json_rate=ratio(spec['syntax'],29),schema_rate=ratio(spec['schema'],29),
                window_rate=ci(weights,tally(lambda x:x['complete']),wins),
                document_rate=ci(weights,valid,[1]*17),tokens_in=spec['tokens_in'],
                tokens_out=describe([x['output_tokens'] for x in rows]),generation_s=spec['generation_s'],
                seconds_per_window=describe([round(x['seconds'],5) for x in rows]),
                peak_GiB=round(spec['peak_bytes']/2**30,4),gpu_hours=round(time/3600,6),
                units_at_historical_rate=round(13.1*time/3600,4),billed_units=None,
                changed_argmax_share=ratio(spec['changed_argmax'],spec['tokens_out']),
                windows_with_repeated_16gram=sum(len({tuple(x['token_ids'][j:j+16]) for j in range(len(x['token_ids'])-15)})<len(x['token_ids'])-15 for x in rows),
                end_state=next(k['end_states'] for k in replay['models'] if k['model']==m),
                lists_10plus_windows={k:sum(many_ids(part) and x['complete']==flag for x,part in zip(rows,parts))
                                      for k,flag in [('valid',True),('cut',False)]},
                lengths=slices,flags=semantic(rows),
                comparisons={role:contrast(ids,pred,ref,weights) for role,ref in [('A',ra),('B',rb)]})
            results['models'][m]=info
    for i,j in [('B3','B1'),('B3','B2'),('B1','B2')]:
        delta=[int(BAD not in bymodel[i][v])-int(BAD not in bymodel[j][v]) for v in ids]
        results.setdefault('paired_completion',{})[i+'-'+j]=ci(weights,delta,[1]*len(ids))
    results['common_complete']=sum(all(BAD not in bymodel[m][v] for m in SCOPE) for v in ids)
    dest=Path(dest)
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'diagnostic.json').write_text(json.dumps(results,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    return results


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('private')
    p.add_argument('--output',type=Path,default=OUT)
    a=p.parse_args()
    result=run(a.private,a.output)
    for k,v in result['models'].items():
        print(k,v['document_rate'],v['flags'])

