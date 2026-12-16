"""Private CPU annotation. Store the keys outside the repository. No generation."""
from src.reference_expansion.audit import *
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from datetime import datetime,timezone
import os,secrets
from sklearn.metrics import cohen_kappa_score,confusion_matrix
import krippendorff
def validate(record,sent):
    if set(record)!=set(DIM):raise ValueError('dimensions')
    for grade,ids,reason in record.values():
        if type(grade)!=int or grade not in range(-1,4) or not reason.strip() or not isinstance(ids,list) or (not ids and grade!=-1) or set(ids)-set(sent):raise ValueError('annotation')
def seal(key,path,obj):
    path=Path(path).resolve()
    if ROOT in path.parents:raise ValueError('private storage only')
    nonce=os.urandom(12)
    raw=json.dumps(obj,ensure_ascii=False,sort_keys=True).encode()
    with os.fdopen(os.open(path,os.O_CREAT|os.O_WRONLY|os.O_EXCL,0o600),'wb') as f:
        f.write(nonce+AESGCM(key).encrypt(nonce,raw,path.name.encode()))
def recover(key,path):
    b=path.read_bytes()
    return json.loads(AESGCM(key).decrypt(b[:12],b[12:],path.name.encode()))
def save_answer(folder,key,role,doc,answer):
    assert role in ['A','B','J']
    validate(answer,doc['sentences'])
    prev=sorted(folder.glob(role+'-*.enc'))
    path=folder/f'{role}-{len(prev)+1:06}.enc'
    seal(key,path,dict(utc=datetime.now(timezone.utc).isoformat(),id=doc['id'],role=role,answer=answer,previous=digest(prev[-1]) if prev else ''))
    return path
def resume(folder,key,role,packet):
    previous='';latest={}
    for n,p in enumerate(sorted(folder.glob(role+'-*.enc')),1):
        z=recover(key,p)
        if z['previous']!=previous or z['role']!=role or p.name!=f'{role}-{n:06}.enc':raise ValueError('history')
        previous=digest(p);latest[z['id']]=z['answer']
    return len(latest),next((d for d in packet if d['id'] not in latest),None)
def packet(path,dest):
    c=read(path)
    panel=read(SPL/'calibration.csv').merge(c,validate='one_to_one').sort_values('date')
    assert len(panel)==7 and not set(panel.id_noticia)&set(read(SPL/'validation.csv').id_noticia)
    dest.mkdir(mode=0o700,exist_ok=False)
    docs=[]
    for i,r in enumerate(panel.itertuples(),1):
        parts=[s.strip() for s in re.split(r'\n\s*\n',r.texto_entregado.strip())]
        ss=[s for b in parts for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])',b)]
        docs.append(dict(id=f'D1-{i:03}',day=r.dia_publicacion_reportado,title=r.titular,body=r.texto_entregado,sentences={f'S{j:03}':s for j,s in enumerate(ss,1)}))
    for role in 'AB':
        key=secrets.token_bytes(32)
        with os.fdopen(os.open(dest/(role+'.key'),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as f:f.write(key)
        order=docs if role=='A' else [docs[i] for i in np.random.default_rng(1701).permutation(len(docs))]
        seal(key,dest/(role+'.enc'),order)
        assert recover(key,dest/(role+'.enc'))==order
def concordance(a,b):
    a,b=np.asarray(a),np.asarray(b)
    if not len(a) or a.shape!=b.shape or not np.isin([a,b],range(-1,4)).all():raise ValueError('pairs')
    keep=(a>=0)&(b>=0)
    out={'agreement':float((a==b).mean()),'gate':float(((a==-1)==(b==-1)).mean()),'ordinal_n':int(keep.sum()),'severity':float((a[keep]==b[keep]).mean()) if keep.any() else np.nan}
    for name,x,y,w in [('nominal',a,b,None),('ordinal',a[keep],b[keep],'linear')]:
        ok=len(np.unique([x,y]))>1
        out['kappa_'+name]=cohen_kappa_score(x,y,weights=w,labels=list(range(4)) if w else list(range(-1,4))) if ok else np.nan
        out['alpha_'+name]=krippendorff.alpha(reliability_data=np.array([x,y])+1,level_of_measurement=name) if ok else np.nan
    return out
def report(pairs,reps=10000):
    # matched table with one row per document and dimension
    assert not pairs.duplicated(['doc','dim']).any() and pairs.groupby('doc').dim.apply(set).eq(set(DIM)).all()
    assert pairs.groupby('doc').family.nunique().eq(1).all()
    for d in ['all',*DIM]:
        t=pairs if d=='all' else pairs[pairs.dim==d]
        groups=[v.index.to_numpy() for _,v in t.reset_index(drop=True).groupby('family')]
        a,b=t.A.values,t.B.values
        rng=np.random.default_rng(SEED)
        def draw():
            idx=np.concatenate([groups[i] for i in rng.integers(len(groups),size=len(groups))])
            return concordance(a[idx],b[idx])
        samples=pd.DataFrame(draw() for _ in range(reps))
        yield d,concordance(a,b),confusion_matrix(a,b,labels=list(range(-1,4))),samples.isna().sum(),samples.dropna(axis=1).quantile([.025,.975])

def freeze_design(frame,quotas,folder,key):
    """One pre-reviewed index per family. Refuse overlaps or an incomplete D2/D3."""
    required={'D0','D1','D2','D3'}
    if set(frame.arm)!=required or not frame.reviewed.eq(True).all():raise ValueError('review')
    if not frame.date.str.fullmatch(r'\d{4}-\d{2}-\d{2}').all():raise ValueError('dates')
    guard(frame)
    if frame.event.duplicated().any() or frame.cluster.duplicated().any():raise ValueError('one family per index')
    selected=[]
    for arm in ['D2','D3']:
        pool=frame[frame.arm==arm]
        if set(pool.stratum)!=set(quotas[arm]):raise ValueError('inclusion')
        selected.append(sample(pool,quotas[arm],SEED+len(selected)))
    result=pd.concat(selected)
    guard(result)
    seal(key,folder/'selection.enc',json.loads(result.to_json(orient='records')))
    return digest(folder/'selection.enc')
