"""E1-6.3-occ-v1. The historical pilot is immutable. No training or model calls."""
from collections import Counter
from itertools import combinations
import json
import numpy as np
from .common import DIM, PRO, SEED
from . import pilot_metrics as old
from .evaluation import holm
from extraction import parse, validator, check_source

PLAN=json.loads((PRO/'route63/plan.json').read_text())
FIELDS=tuple(PLAN['keys'])
SYSTEMS=('B1','B2','B3')


def diagnose(raw, source):
    """Separate syntax, schema, literal check and unobserved semantic support."""
    check_source(source)
    if not isinstance(raw,str):raise TypeError('Keep the raw string')
    result={'syntax':False,'schema':None,'literal':None,'semantic':None}
    def failure(why):
        return dict(result,reason=why,grades=[old.INVALID]*5,events=[],errors=[why]*5)
    if not raw.strip():return failure('vacía')
    if raw.lstrip().startswith(chr(96)*3):return failure('delimitadores')
    try:
        obj=parse(raw)
    except json.JSONDecodeError as e:
        return failure('fin incompleto' if e.pos>=len(raw.rstrip()) or 'Unterminated' in e.msg else 'sintaxis')
    except ValueError:
        return failure('clave duplicada')
    result['syntax']=True
    result['schema']=validator.is_valid(obj)
    report=old.audit_window(raw,source)
    if result['schema']:
        result['literal']=None if not report['citations'] else report['literal']==report['citations']
    return dict(report,**result,literal_count=report['literal'],reason=report['status'] if result['schema'] else 'esquema')


def consolidate(windows):
    """Single document. Each window carries ordinal, source and original output.
    The occurrence number is local to a signature within a window, never a global set.
    """
    if not windows:raise ValueError('Missing windows')
    ordered=sorted(windows,key=lambda x:x['window'])
    if [w['window'] for w in ordered]!=list(range(1,len(ordered)+1)):
        raise ValueError('Noncontiguous or repeated window')
    if len({(w['id'],w['text_hash']) for w in ordered})!=1:raise ValueError('Mixed documents')
    src={}; unique={}; repeated=overlap=0; reports=[]
    for w in ordered:
        order=check_source(w['source'])
        for sid,words in w['source'].items():
            if src.setdefault(sid,words)!=words:raise ValueError('Changed shared sentence')
        audit=diagnose(w['raw'],w['source'])
        reports.append(audit)
        seen=Counter()
        for ep in audit['events']:
            if not set(ep[5])<=order.keys():raise ValueError('Unlocated quote')
            seen[ep]+=1
            # Equal signatures have the same IDs and verbatim quotes in both source maps.
            key=(ep,seen[ep])
            if key in unique:
                overlap+=1
                unique[key]['windows'].append(w['window'])
                continue
            repeated+=int(seen[ep]>1)
            unique[key]=dict(episode=ep,windows=[w['window']],local_copy=seen[ep])
    grades=old.merge(reports)['grades']
    kept=[u for u in unique.values() if grades[DIM.index(u['episode'][3])]!=old.INVALID]
    kept.sort(key=lambda u:(u['episode'][5][0]!='T000',int(u['episode'][5][0][1:])))
    events=[u['episode'][:5] for u in kept]
    winners={d:next((j for j,t in enumerate(events) if (t[3],t[4])==(d,g)),None)
             for d,g in zip(DIM,grades)}
    return dict(id=ordered[0]['id'],text_hash=ordered[0]['text_hash'],events=events,grades=grades,
                provenance=kept,overlap=overlap,local_copies=repeated,winners=winners,
                collisions=len(events)-len(set(events)),windows=reports)


def maximum(edges,n_ref):
    """Maximum cardinality, stable input order and ascending reference IDs."""
    adj=[sorted(set(row)) for row in edges]
    if any(not 0<=j<n_ref for row in adj for j in row):raise ValueError('Reference index')
    match={}
    def visit(i,used):
        for j in adj[i]:
            if j in used:continue
            used.add(j)
            if j not in match or visit(match[j],used):
                match[j]=i
                return True
        return False
    for i in range(len(adj)):visit(i,set())
    return sorted((i,j) for j,i in match.items())


def multiset(pred,truth):
    p,g=Counter(pred),Counter(truth)
    hit=sum((p & g).values())
    return old.cls(hit,len(pred)-hit,len(truth)-hit)


def tuples(items):
    if items is None:raise ValueError('Missing annotation or unrecorded output')
    if not isinstance(items,(list,tuple)):raise ValueError('Expected event list')
    for t in items:
        if (not isinstance(t,(list,tuple)) or len(t)!=5 or
                not all(isinstance(x,str) and x.strip() for x in t) or
                t[3] not in DIM or t[4] not in ('0','1','2','3')):
            raise ValueError('Malformed 5-field key')
    return [tuple(t) for t in items]


def evaluate(pred,truth,allowed=None):
    """Field projections are diagnostics. Only a complete match earns a TP.
    Optional allowed pairs must be defined before evaluation. They supplement exact matches.
    """
    p,g=tuples(pred),tuples(truth)
    exact=multiset(p,g)
    if allowed is not None:
        edges=[[j for j,b in enumerate(g) if a==b or allowed(a,b)] for a in p]
        pairs=maximum(edges,len(g))
        h=len(pairs)
        exact=old.cls(h,len(p)-h,len(g)-h)
        exact['matching']=pairs
    exact['fields']={k:multiset([t[i] for t in p],[t[i] for t in g]) for i,k in enumerate(FIELDS)}
    exact['repeated_keys']=len(p)-len(set(p))
    return exact


def entities(text,pred,truth):
    """Zero-based Python Unicode code points. Literal form is given separately."""
    def extract(arr):
        for a,b,t,form in arr:
            if not 0<=a<b<=len(text) or text[a:b]!=form or not t:raise ValueError('Wrong offset')
            yield a,b,t
    p,g=list(extract(pred)),list(extract(truth))
    return dict(multiset(p,g),by_type={k:multiset([s for s in p if s[-1]==k],
                                           [s for s in g if s[-1]==k]) for k in sorted({s[-1] for s in p+g})},
                partial=sum(a<c2 and c<b and t==u and (a,b)!=(c,c2) for a,b,t in p for c,c2,u in g))


def qa(passage,answers,response,quote,reviewed=None):
    if answers is None:raise ValueError('Reference pending')
    if response is None:return 'rechazo indebido' if answers else 'abstención correcta'
    if not answers or response not in answers:return 'respuesta incorrecta'
    if not quote or quote not in passage:return 'cita inválida'
    if reviewed is None:return 'revisión pendiente'
    return 'respuesta respaldada' if reviewed is True else 'respaldo insuficiente'


def group_rows(gold,predictions):
    y,(z,valid,b),families,pending,pairs=old.assemble(gold,predictions)
    counts=[]
    for g,p in pairs:
        if g['stage']!='validation' or p['date']!=g['date']:raise ValueError('Validation pairing only')
        if any(t[3] in [d for d,v in zip(DIM,p['grades']) if v in ['NE',old.INVALID]]
               for t in tuples(p.get('events'))):raise ValueError('Episode in invalid or NE slot')
        value=evaluate(p['events'],g.get('events'))
        counts.append(value)
    n=y=='NE'
    passed=(y==z)&valid
    event=np.array([[v['tp'],v['fp'],v['fn']] for v in counts])
    suff=np.column_stack([event,n,~n,n&passed,(~n)&passed&b]).astype(int)
    keys=list(dict.fromkeys(families))
    data=np.array([suff[np.asarray(families)==fam].sum(0) for fam in keys])
    return keys,data,pending,{g['id']:c for (g,_),c in zip(pairs,counts)}


def paired(gold,systems,B=10000,block=1):
    """Shared draw for all models, retaining every row of each event family.
    Ratios are recomputed from sums of exact, within-document counts.
    """
    if set(systems)!=set(SYSTEMS):raise ValueError('Three aligned systems required')
    cluster=[];missing=[];details={}
    for m in SYSTEMS:
        groups,values,pending,docs=group_rows(gold,systems[m])
        cluster.append(values);missing.append(pending);details[m]=docs
    n=len(groups)
    if B<1 or not 1<=block<=n:raise ValueError('Check number of draws or block length')
    # Dimension layout [replicate, model, statistic]. First row is the observed sample.
    x=np.stack(cluster,axis=1)
    rng=np.random.default_rng(SEED)
    counts=np.zeros((B+1,3,23),dtype=np.int64)
    counts[0]=x.sum(0)
    for start in range(1,B+1,128):
        size=min(128,B+1-start)
        starts=rng.integers(n,size=(size,(n+block-1)//block))
        idx=((starts[:,:,None]+np.arange(block))%n).reshape(size,-1)[:,:n]
        weights=np.zeros((size,n),dtype=int)
        np.add.at(weights,(np.arange(size)[:,None],idx),1)
        counts[start:start+size]=(weights@x.reshape(n,-1)).reshape(size,3,23)
    tp=counts[:,:,0]
    with np.errstate(divide='ignore',invalid='ignore'):
        f=2*tp/(2*tp+counts[:,:,1]+counts[:,:,2])
        s=(counts[:,:,13:]/counts[:,:,3:13]).mean(axis=-1)
    s[:,np.array(missing)>0]=np.nan
    def estimate(v,contrast=False):
        ok=np.isfinite(v)
        usable=ok.all() and n>=2 and n>=2*block
        out=dict(value=float(v[0]) if ok[0] else None,unsupported=int((~ok[1:]).sum()),
                 ci95=np.quantile(v[1:],[.025,.975]).tolist() if usable else None)
        if contrast:
            out['p_boot']=float((1+np.count_nonzero(np.abs(v[1:]-v[0])>=abs(v[0])))/(1+B)) if usable else None
            out['p_holm']=None
        return out
    out=dict(B=B,seed=SEED,block=block,groups=n,documents=details,
             support_pending=dict(zip(SYSTEMS,missing)),inadequate_blocks=n<2*block)
    for k,mat in [('F1',f),('S',s)]:
        models={m:estimate(mat[:,i]) for i,m in enumerate(SYSTEMS)}
        pairs={SYSTEMS[i]+'-'+SYSTEMS[j]:estimate(mat[:,i]-mat[:,j],k=='S')
               for i,j in combinations(range(3),2)}
        if k=='S' and all(a['p_boot'] is not None for a in pairs.values()):
            for a,p in zip(pairs.values(),holm([v['p_boot'] for v in pairs.values()])):
                a['p_holm']=float(p)
        out[k]=dict(models=models,pairs=pairs)
    return out

