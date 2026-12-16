"""Two complete D1 readings. Matrices index A by row and B by column."""
import numpy as np

def ratio(a,b):
    return np.divide(a,b,out=np.full(np.broadcast_shapes(np.shape(a),np.shape(b)),np.nan),where=np.abs(b)>1e-14)

def measures(c,ordinal=False):
    """Vector of contingency tables, with fixed categories including empty margins."""
    q=c.shape[-1]
    n=c.sum((1,2))
    a=ratio(c.sum(2),n[:,None])
    b=ratio(c.sum(1),n[:,None])
    p=(a+b)/2
    distance=1-np.eye(q)
    def avg(x,w):return (x*w).sum((1,2))
    def loss(w):return ratio(avg(c,w),n)
    def kappa(w):
        return 1-ratio(loss(w),avg(a[:,:,None]*b[:,None,:],w))
    def alpha(w):
        # Two complete ratings per document, pooled margins without replacement.
        expected=avg(p[:,:,None]*p[:,None,:],w)*ratio(2*n,2*n-1)
        return 1-ratio(loss(w),expected)
    def gwet(w):
        pe=(1-w).sum()*(p*(1-p)).sum(1)/(q*(q-1))
        return 1-ratio(loss(w),1-pe)
    out=dict(n=n,exact=1-loss(distance))
    if ordinal:
        delta=np.abs(np.subtract.outer(np.arange(q),np.arange(q)))
        linear=delta/(q-1)
        mid=p.cumsum(1)-p/2
        out.update(mae=loss(delta),kappa_linear=kappa(linear),
                   kappa_quadratic=kappa(linear**2),AC2=gwet(linear**2),
                   alpha_ordinal=alpha((mid[:,:,None]-mid[:,None,:])**2))
    else:
        out.update(kappa=kappa(distance),AC1=gwet(distance),alpha_nominal=alpha(distance))
    return out

def summarize(c):
    gate=np.array([[1,0]]+[[0,1]]*4)
    result={}
    for name,t in [('nominal',c),('gate',gate.T@c@gate),('ordinal',c[:,1:,1:])]:
        stats={}
        for k,x in measures(t,name=='ordinal').items():
            missing=int((~np.isfinite(x[1:])).sum())
            stats[k]=dict(value=float(x[0]) if np.isfinite(x[0]) else None,
                          undefined=missing,ci95=None if missing or not np.isfinite(x[0]) or k=='n'
                          else np.quantile(x[1:],[.025,.975]).tolist())
        result[name]=dict(matrix=t[0].astype(int).tolist(),stats=stats)
    n=c.sum((1,2))
    # Removing double NE is a descriptive sensitivity analysis only.
    g=result['gate']['matrix']
    result['sensitivity']={
        'both_NE_share':float(c[0,0,0]/n[0]),'always_NE_against_A':float(c[0,0].sum()/n[0]),
        'exact_excluding_joint_NE':None if n[0]==c[0,0,0] else float(c[0].trace()-c[0,0,0])/(n[0]-c[0,0,0]),
        'gate_by_A':[row[i]/sum(row) if sum(row) else None for i,row in enumerate(g)]}
    return result

def compare(a,b,ids,groups=None,reps=10000,seed=1701):
    a,b=np.asarray(a),np.asarray(b)
    n=len(ids)
    if not n or len(set(ids))!=n or a.shape!=b.shape or a.shape!=(n,5) or not np.isin([a,b],range(-1,4)).all():
        raise ValueError('complete unique document pairs required')
    if reps<1 or (groups is not None and len(groups)!=n):raise ValueError('resampling')
    _,idx=np.unique(ids if groups is None else groups,return_inverse=True)
    m=idx.max()+1
    draws=np.random.default_rng(seed).multinomial(m,np.ones(m)/m,size=reps)
    weights=np.vstack((np.ones(m),draws))[:,idx]
    total=np.zeros((reps+1,5,5))
    out=dict(seed=seed,replicates=reps,clusters=int(m),disagreements=[])
    for j,d in enumerate('MCLRU'):
        codes=(a[:,j].astype(int)+1)*5+b[:,j].astype(int)+1
        c=(weights@np.eye(25)[codes]).reshape(-1,5,5)
        total+=c
        out[d]=summarize(c)
        out['disagreements'].extend([ids[i],d,'gate' if -1 in (a[i,j],b[i,j]) else 'severity']
                                   for i in np.where(a[:,j]!=b[:,j])[0])
    out['pooled']=summarize(total)
    return out

def after_close(v,k,groups=None):
    from .d1_lock import recover,resume,seal,validate
    key=(k/'B.key').read_bytes()
    packet=recover(key,v/'B.enc')
    if len(packet)!=50 or resume(v,key,'B',packet)!=(50,None):raise ValueError('B open')
    link=recover((k/'link.key').read_bytes(),v/'link.enc')['mapping']
    a=recover((k/'A.key').read_bytes(),v/'records.enc')
    b={}
    for i,d in enumerate(packet,1):
        row=recover(key,v/f'B-{i:06}.enc')
        if row['id']!=d['id']:raise ValueError('order')
        validate(row['answer'],d['sentences'])
        b[link[row['id']]]=row
    if set(a)!=set(b) or len(b)!=50:raise ValueError('pairs')
    ids=sorted(a)
    def matrix(r):return [[r[i]['answer'][j][0] for j in 'MCLRU'] for i in ids]
    result=compare(matrix(a),matrix(b),ids)
    if groups is not None:result['families']=compare(matrix(a),matrix(b),ids,[groups[i] for i in ids])
    seal((k/'link.key').read_bytes(),v/'agreement.enc',result)
