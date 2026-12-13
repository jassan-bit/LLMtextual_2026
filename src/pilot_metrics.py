"""Strict, model-independent replay. Sources and adjudications are never inferred from predictions."""
from .common import *
from .evaluation import compare,holm
from verifier import balanced_score
from extraction import parse,validate
from itertools import combinations
import argparse
GRADES=['NE','0','1','2','3']
INVALID='⊥'
def ratio(a,b):return float(a/b) if b else None
def audit_window(raw,source):
    # Hash and preserve raw externally. Never strip fences or repair broken arrays.
    try:
        records=parse(raw)
        checked=validate(raw,source)
    except (ValueError,TypeError,KeyError,IndexError,AttributeError):
        return dict(status='vacía' if not raw.strip() else 'JSON o estructura global',grades=[INVALID]*5,
            literal=0,citations=0,events=[],errors=['global']*5,detail=None)
    ep=[];grades=[];errors=[];literal=0;count=0
    for d,r in zip(DIM,records):
        v=checked[d]
        grades.append(v['grade'] if v['valid'] else INVALID)
        errors.append('' if v['valid'] else 'cita' if any('Quote absent' in e for e in v['errors']) else 'esquema')
        es=r.get('episodes')
        if isinstance(es,list):
            for e in es:
                if not isinstance(e,dict):continue
                ids=e.get('sentence_ids');quotes=e.get('quotes')
                if not isinstance(quotes,list):continue
                for j,q in enumerate(quotes):
                    count+=1
                    if isinstance(ids,list) and j<len(ids) and isinstance(ids[j],str) and ids[j] in source:
                        literal+=int(isinstance(q,str) and bool(q.strip()) and q in source[ids[j]])
                if v['valid']:
                    ep.append((e['actor'],e['event'],e['exposure'],d,e['grade'],tuple(e['sentence_ids']),tuple(e['quotes'])))
    return dict(status='válida' if INVALID not in grades else 'fallo local',grades=grades,errors=errors,
                events=ep,citations=count,literal=literal,detail=checked)
def merge(aa):
    if not aa:raise ValueError('Missing windows')
    grade=[]
    for z in zip(*(r['grades'] for r in aa)):
        grade.append(INVALID if INVALID in z else max([v for v in z if v!='NE'],default='NE'))
    episodes=list(dict.fromkeys(it for a in aa for it in a['events'] if grade[DIM.index(it[3])]!=INVALID))
    episodes.sort(key=lambda t:(t[5][0][0]!='T',int(t[5][0][1:])))
    return dict(grades=grade,events=list(dict.fromkeys(t[:5] for t in episodes)),episodes=episodes,
        winners={d:next((t for t in episodes if t[3]==d and t[4]==g),None) for d,g in zip(DIM,grade)})
def one_to_one(pred,truth):
    # Accepted alias resolution must be fixed before scoring. Here: exact 5-field tuples.
    a,b=[set(tuple(t) for t in x) for x in (pred,truth)]
    if any(len(t)!=5 for t in a|b):raise ValueError('Five fields per relation')
    return len(a&b),len(a),len(b)
def keyed(rows):
    v={r['id']:r for r in rows}
    if not v or len(v)!=len(rows):raise ValueError('Empty or duplicate ID')
    return v
def assemble(gold,pred):
    g=keyed(gold);p=keyed(pred)
    if set(g)!=set(p):raise ValueError('ID mismatch. Insert failures explicitly.')
    ids=sorted(g,key=lambda k:(g[k]['date'],k))
    for i in ids:
        if any(g[i][k]!=p[i][k] for k in ['group','stage','text_hash']):raise ValueError('Wrong pairing')
        if not g[i]['group'] or not g[i]['text_hash']:raise ValueError('Missing lineage')
    y=np.asarray([g[i]['grades'] for i in ids],str)
    z=np.asarray([p[i]['grades'] for i in ids],str)
    if y.shape!=(len(g),5) or z.shape!=y.shape:raise ValueError('Dimensions')
    if not np.isin(y,GRADES).all():raise ValueError('Pending or invalid reference')
    if not np.isin(z,GRADES+[INVALID]).all():raise ValueError('Use explicit invalid marker')
    ok=z!=INVALID
    supp=np.asarray([p[i].get('support',[None]*5) for i in ids],object)
    if supp.shape!=y.shape or any(type(t) not in (bool,type(None)) for t in supp.flat):raise ValueError('Blind support must be Boolean or null')
    needed=ok&(z!='NE')
    pending=needed&np.equal(supp,None)
    reviewed=(supp==True)&needed
    return (y,(z,ok,reviewed),[g[i]['group'] for i in ids],int(pending.sum()),[(g[i],p[i]) for i in ids])
def cls(tp,fp,fn):
    return dict(tp=int(tp),fp=int(fp),fn=int(fn),precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),f1=ratio(2*tp,2*tp+fp+fn))
def claims(labels):
    if labels is None:return None
    c=Counter(labels)
    if set(c)-{'respaldada','contradicha','insuficiente'}:raise ValueError('Unknown claim verdict')
    return dict(verified=len(labels),supported=c['respaldada'],contradicted=c['contradicha'],insufficient=c['insuficiente'],
                unsupported_rate=ratio(c['contradicha']+c['insuficiente'],len(labels)))
def score(gold,pred):
    y,side,groups,pending,pairs=assemble(gold,pred)
    z,v,b=side
    out=dict(n=len(y),groups=len(set(groups)),pending=pending,S=None,S_d=None,dimensions={},
        exact=float((y==z).all(1).mean()),validity=float(v.mean()),numeric_coverage=float(((z!='NE')&v).mean()))
    if not pending:
        try:out['S'],out['S_d']=balanced_score(y,z,v,b)
        except ValueError as err:
            if 'Insufficient support' not in str(err):raise
            out['reason']='estrato ausente'
    else:out['reason']='falta revisión de evidencia'
    for j,d in enumerate(DIM):
        a,c=y[:,j],z[:,j]
        cm=[[int(((a==k)&(c==l)).sum()) for l in GRADES+[INVALID]] for k in GRADES]
        detail={}
        for k in GRADES:
            detail[k]=dict(support=int((a==k).sum()),**cls(((a==k)&(c==k)).sum(),((a!=k)&(c==k)).sum(),((a==k)&(c!=k)).sum()))
        f=[i['f1'] for i in detail.values()]
        pos=(a!='NE');emit=(c!='NE')&v[:,j];ix=pos&emit
        out['dimensions'][d]=dict(matrix=cm,classes=detail,macro_f1=float(np.mean(f)) if None not in f else None,
            evaluable=cls((pos&emit).sum(),(~pos&emit).sum(),(pos&~emit).sum()),mutual=int(ix.sum()),
            mae=float(np.abs(a[ix].astype(int)-c[ix].astype(int)).mean()) if ix.any() else None)
    fs=[x['macro_f1'] for x in out['dimensions'].values()]
    out['macro_f1']=float(np.mean(fs)) if None not in fs else None
    out['events_f1']=None
    if all(isinstance(g.get('events'),list) and isinstance(p.get('events'),list) for g,p in pairs):
        hit,total,ng=np.sum([one_to_one(p['events'],g['events']) for g,p in pairs],axis=0)
        out['events_f1']=ratio(2*hit,total+ng)
    if all(isinstance(p.get('claims'),list) for g,p in pairs):
        out['claims']=claims([x for g,p in pairs for x in p['claims']])
    return out
def intervals(y,side,groups,B=10000,block=1):
    keys=list(dict.fromkeys(groups));n=len(keys)
    if n<2 or not 1<=block<=n:return {'ci':None,'reason':'soporte de grupos'}
    rng=np.random.default_rng(SEED);res=[]
    idx=[np.flatnonzero(np.asarray(groups)==k) for k in keys]
    for _ in range(B):
        starts=rng.integers(n,size=(n+block-1)//block)
        ids=((starts[:,None]+np.arange(block))%n).ravel()[:n]
        rows=np.concatenate([idx[j] for j in ids])
        try:res.append(balanced_score(y[rows],*(a[rows] for a in side))[0])
        except ValueError as e:
            if 'Insufficient support' not in str(e):raise
    return dict(unsupported=B-len(res),ci=np.quantile(res,[.025,.975]).tolist() if len(res)==B else None)
def triplet(gold,systems,B=10000,block=1):
    if set(systems)!={'B1','B2','B3'}:raise ValueError('Require all three')
    result={'models':{},'pairs':{}}
    sides={}
    for k in sorted(systems):
        m=score(gold,systems[k]);result['models'][k]=m
        y,sides[k],groups,missing,_=assemble(gold,systems[k])
        if m['S'] is not None:m.update(intervals(y,sides[k],groups,B,block))
    if any(d['S'] is None for d in result['models'].values()) or len(set(groups))<2:
        result['conclusion']='sin comparación';return result
    for a,b in combinations(sorted(systems),2):
        cmp=compare(y,sides[a],sides[b],groups,B,block)
        cmp['p_holm']=None
        result['pairs'][a+'-'+b]=cmp
    pairs=list(result['pairs'].values())
    if all(x['p_boot'] is not None for x in pairs):
        for x,adj in zip(pairs,holm([x['p_boot'] for x in pairs])):
            x['p_holm']=float(adj)
    return result
if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Score saved, adjudicated validation records only.')
    parser.add_argument('file',type=Path)
    parser.add_argument('--block',type=int,default=1)
    a=parser.parse_args()
    v=json.loads(a.file.read_text())
    if any(row['stage']!='validation' for row in v['gold']):raise ValueError('Validation only')
    ans=triplet(v['gold'],v['systems'],block=a.block) if len(v['systems'])==3 else {k:score(v['gold'],s) for k,s in v['systems'].items()}
    print(json.dumps(ans,indent=2,ensure_ascii=False,allow_nan=False,default=lambda x:x.item()))

