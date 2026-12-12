"""Provisional labels and design calculations. Never read reserved outcomes."""
from .common import *
from scipy import stats as st
from sklearn.metrics import mutual_info_score,cohen_kappa_score
from scipy.spatial.distance import jensenshannon,cdist
from itertools import combinations
from verifier import balanced_score
import krippendorff

def labels():
    z=read(RAW/'anclas_historicas_btc.csv')
    assert len(z)==180 and z.id_familia.nunique()==36
    z['length']=z.oracion_literal.map(lambda x:len(words(x)))
    z['period']=z.fecha_publicacion.str[:4]
    z['evaluable']=z.nivel.ne('NE')
    p=z.pivot(index='id_familia',columns='codigo',values='nivel')[DIM]
    assert p.equals(read(ROOT/'replication/derived/labels.csv').set_index('id_familia')[DIM].sort_index())
    base=z.drop_duplicates('id_familia').set_index('id_familia')[['fecha_publicacion','medio_original','idioma','particion','length']]
    save(base.join(p).reset_index(),TAB/'archive.csv')
    out=[]
    for group in ['all','medio_original','period','idioma','particion']:
        for key,df in z.assign(all='all').groupby(group):
            for d,w in df.groupby('codigo'):
                v=w.nivel.value_counts().reindex(['NE','0','1','2','3'],fill_value=0)
                out.append(dict(by=group,group=key,d=d,n=len(w),**v.to_dict(),**{f'p_{k}':n/len(w) for k,n in v.items()},
                  evaluable=w.evaluable.mean(),entropy=st.entropy(v,base=2),rare=' '.join(v.index[v<3])))
    save(out,TAB/'grade_support.csv')
    a=[]
    for d,e in combinations(DIM,2):
        ok=(p[d]!='NE')&(p[e]!='NE')
        x,y=p.loc[ok,d].astype(int),p.loc[ok,e].astype(int)
        binary=pd.crosstab(p[d]!='NE',p[e]!='NE')
        table=pd.crosstab(p[d],p[e])
        n=len(x)
        a.append(dict(A=d,B=e,joint=n,positive=int(((x>0)&(y>0)).sum()),n_all=len(p),
             V=st.contingency.association(table.to_numpy(),method='cramer'),
             V_evaluable=st.contingency.association(binary.to_numpy(),method='cramer'),
             MI_bits=mutual_info_score(p[d],p[e])/np.log(2),
             spearman=st.spearmanr(x,y).statistic if n>=5 and min(x.nunique(),y.nunique())>1 else np.nan,
             kendall_b=st.kendalltau(x,y).statistic if n>=5 and min(x.nunique(),y.nunique())>1 else np.nan))
    save(a,STA/'associations.csv')
    return p

def demo():
    # A: all entries match. B: all reasoned NE. C: two misses and one inadequate citation.
    y=np.array([['2','NE','3','NE','NE'],['NE','0','NE','2','1']])
    p=np.stack([y,np.full_like(y,'NE'),y.copy()],axis=1)
    p[0,2,0]='1';p[0,2,1]='⊥'
    v=p!='⊥';b=(p!='NE')&v;b[1,2,3]=False
    s=[balanced_score(y,p[:,i],v[:,i],b[:,i])[0] for i in range(3)]
    assert p.shape==(2,3,5) and np.allclose(s,[1,.5,.7])
    return s
def power():
    # Planning scenario for pairwise differences: D in {-1,0,1}, q=P(|D|=1).
    rng=np.random.default_rng(SEED); out=[];alpha=.05/3
    for q in [.1,.2,.4]:
        for delta in [.01,.02,.03,.05]:
            n=int(np.ceil((st.norm.ppf(1-alpha/2)+st.norm.ppf(.80))**2*(q-delta**2)/delta**2))
            for size in [40,86,n]:
                draws=rng.multinomial(size,[(q+delta)/2,(q-delta)/2,1-q],size=10000)
                plus,minus=draws[:,:2].T
                pv=np.minimum(1,2*st.binom.cdf(np.minimum(plus,minus),plus+minus,.5))
                out.append(dict(q=q,delta=delta,n=size,n_normal=n,replicas=len(pv),power=(pv<=alpha).mean()))
    save(out,STA/'power.csv')
def drift():
    v=read(TAB/'documents.csv').query("source=='OP' and lang=='en'")
    tr=v[v.stage=='train'].words.to_numpy();va=v[v.stage=='validation'].words.to_numpy()
    bins=np.r_[-np.inf,np.quantile(tr,[.2,.4,.6,.8]),np.inf]
    h= np.median(abs(tr[:,None]-tr))
    def metrics(x,y):
        def hist(t):
            a=np.histogram(t,bins)[0]+.5
            return a/a.sum()
        a,b=hist(x),hist(y)
        def k(u,v):return np.exp(-cdist(u[:,None],v[:,None],'sqeuclidean')/(2*h*h)).mean()
        return np.array([jensenshannon(a,b,base=2)**2,(np.log(a/b)*(a-b)).sum(),
            st.ks_2samp(x,y).statistic,st.wasserstein_distance(x,y),max(0,k(x,x)+k(y,y)-2*k(x,y))])
    rng=np.random.default_rng(SEED)
    def blocks(n):
        starts=rng.integers(len(tr),size=(n+3)//4)
        return tr[((starts[:,None]+np.arange(4))%len(tr)).ravel()[:n]]
    boot=np.stack([metrics(blocks(len(tr)),blocks(len(va))) for _ in range(1000)])
    threshold=np.quantile(boot,.95,axis=0)
    value=metrics(tr,va)
    save(dict(metric=['JS_bits','PSI','KS','W1_words','MMD2'],value=value,screen95=threshold,alert=value>threshold),STA/'drift.csv')
def agreement(a,b):
    a,b=np.array(a),np.array(b)
    if a.ndim!=1 or a.shape!=b.shape or not len(a) or not set(a.tolist()+b.tolist())<=set(['NE','0','1','2','3']):
        raise ValueError('Expected paired, complete grades for one dimension')
    ok=(a!='NE')&(b!='NE')
    def kap(x,y,**kw):
        return cohen_kappa_score(x,y,**kw) if len(x)>0 and len(set(x)|set(y))>1 else np.nan
    out={'exact':np.mean(a==b),'kappa_bin':kap(a!='NE',b!='NE'),'mutual':int(ok.sum()),
         'kappa_w':kap(a[ok],b[ok],labels=list('0123'),weights='linear')}
    data=np.stack((a[ok],b[ok])).astype(int)
    out['alpha_ord']=krippendorff.alpha(reliability_data=data,level_of_measurement='ordinal') if len(np.unique(data))>1 else np.nan
    return out
def agreement_ci(a,b,groups,B=10000):
    """Two complete paired readings, one dimension at a time. Resample whole families."""
    a,b=np.asarray(a),np.asarray(b)
    point=agreement(a,b)
    if len(groups)!=len(a) or B<1: raise ValueError('Check families and replicates')
    families=list(dict.fromkeys(groups))
    if len(families)<2 or any(pd.isna(k) or k=='' for k in families):
        raise ValueError('At least two identified families required')
    ids=[np.flatnonzero(np.asarray(groups)==k) for k in families]
    rng=np.random.default_rng(SEED)
    values={k:[] for k in point if k!='mutual'}
    for _ in range(B):
        ix=np.concatenate([ids[j] for j in rng.integers(0,len(ids),size=len(ids))])
        r=agreement(a[ix],b[ix])
        for k in values:
            if np.isfinite(r[k]):values[k].append(r[k])
    return {k:dict(estimate=point[k],unsupported=B-len(v),
            ci=np.quantile(v,[.025,.975]).tolist() if len(v)==B else None) for k,v in values.items()}
def holm(p):
    p=np.asarray(p,dtype=float)
    if np.any(~np.isfinite(p)) or np.any((p<0)|(p>1)): raise ValueError('Invalid p')
    ids=np.argsort(p)
    a=np.empty_like(p)
    a[ids]=np.minimum(1,np.maximum.accumulate(p[ids]*np.arange(len(p),0,-1)))
    return a
def compare(y,left,right,groups,B=10000,block=1,exchangeable=False):
    """Each side is (predicted,valid,reviewed_support). Ordered family clusters."""
    rng=np.random.default_rng(SEED)
    blocks=list(dict.fromkeys(groups))
    positions=[np.flatnonzero(np.array(groups)==g) for g in blocks]
    def score(rows,side):return balanced_score(y[rows],*(m[rows] for m in side))[0]
    allrows=np.arange(len(y));obs=score(allrows,left)-score(allrows,right);res=[];perm=[]
    n=len(blocks)
    if not 1<=block<=n:raise ValueError('Block size')
    for _ in range(B):
        starts=rng.integers(0,n,size=(n+block-1)//block)
        ix=((starts[:,None]+np.arange(block))%n).ravel()[:n]
        rows=np.concatenate([positions[k] for k in ix])
        try:res.append(score(rows,left)-score(rows,right))
        except ValueError as e:
            if 'Insufficient support' not in str(e):raise
        if exchangeable and block==1:
            mask=np.zeros(len(y),bool)
            for g in positions:mask[g]=rng.integers(2)
            def swap(a,b):return tuple(np.where(mask[:,None],i,j) for i,j in zip(a,b))
            perm.append(score(allrows,swap(left,right))-score(allrows,swap(right,left)))
    return dict(delta=obs,unsupported=B-len(res),ci=np.quantile(res,[.025,.975]).tolist() if len(res)==B else None,
        p_boot=(1+np.sum(abs(np.array(res)-obs)>=abs(obs)))/(B+1) if len(res)==B else None,
        p_random=(1+np.sum(np.abs(perm)>=abs(obs)))/(B+1) if perm else None)
if __name__=='__main__':
    labels();print(demo());power();drift()

