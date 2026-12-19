"""CPU. Ejecutar en la carpeta privada con los insumos históricos."""
import sys,io,platform
from pathlib import Path
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent/'tres'))
from procesar import docs,features,unit,daily,has,np,pd,json,zipfile,hashlib
from cohorte import cohort
import scipy,sklearn,matplotlib
from scipy.spatial.distance import pdist,squareform
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score as auc
from sklearn.manifold import trustworthiness
from collections import defaultdict
tables=defaultdict(list)
def put(file,cols,*row):
    assert len(cols.split())==len(row)
    tables[file].append(dict(zip(cols.split(),row)))
def save():
    for f,rows in tables.items():pd.DataFrame(rows).to_csv(out/(f+'.csv'),index=False,float_format='%.10g')
def sha(b):return hashlib.sha256(b).hexdigest()
def sq(x):return np.sum(x*x)
def cen(x):return x-x.mean(0)
def spectrum(A,stage):
    C=cen(A[T])
    _,s,V=np.linalg.svd(C,full_matrices=False)
    lam=s*s/(len(C)-1); p=lam/lam.sum()
    assert np.isclose(sq(C),sq(s)) and np.allclose(V[:64]@V[:64].T,np.eye(64))
    for i,(a,b,c) in enumerate(zip(s,lam,p.cumsum())):put('espectro','modelo etapa k singular lambda acumulada',name,stage,i+1,a,b,c)
    u=p[p>0]
    put('rango','modelo etapa n d traza efectivo PR estable numerico relativo_1e6 pc1 k50 k90',name,stage,*C.shape,lam.sum(),np.exp(-u@np.log(u)),1/sq(p),1/p[0],sum(s>s[0]*max(C.shape)*np.finfo(float).eps),sum(s>s[0]*1e-6),p[0],*[1+np.searchsorted(p.cumsum(),v) for v in [.5,.9]])
    return V[:64].copy()
def local(A,stage,y):
    B=A[d.year==y]; N=len(B)
    B=np.unique(B,axis=0); n=len(B)
    D=pdist(B); G=squareform(D)
    K=np.sort(G,axis=1)[:,1:21]
    assert K.min()>0
    ratios=np.log(K[:,1]/K[:,0])
    # TwoNN por máxima verosimilitud. LB con promedio armónico.
    def lb(k):return (k-1)/np.log(K[:,k-1,None]/K[:,:k-1]).sum(1).mean()
    put('local','modelo etapa periodo n duplicados empates12 media_dist cv_dist cos_medio TwoNN LB10 LB20',name,stage,y,N,N-n,sum(ratios==0),D.mean(),D.std()/D.mean(),(sq(unit(B).sum(0))-n)/(n*(n-1)),1/ratios.mean(),lb(10),lb(20))
def desc(X):
    D=pdist(X); M=squareform(D); np.fill_diagonal(M,-1)
    order=np.argsort(M,axis=1,kind='stable')
    gram=X@X.T
    H=cen(cen(gram).T)
    return D,pdist(X,'cosine'),H,order[:,1:11],np.argsort(order,axis=1),np.mean(np.sort(M,axis=1)[:,10]==np.sort(M,axis=1)[:,11])
def compare(u,v):
    D,C,H,K,R,_=u
    E,F,J,L,S,t=v
    n=len(K);i=np.arange(n)[:,None]
    def tr(r,l):return 1-2*np.maximum(0,r[i,l]-10).sum()/(n*10*(2*n-31))
    valid=np.isfinite(C+F)
    return (np.sqrt(sq(D-E)/sq(D)),spearmanr(D,E).statistic,np.mean(abs(C[valid]-F[valid])),valid.mean(),spearmanr(C[valid],F[valid]).statistic,tr(R,L),tr(S,K),np.mean(R[i,L]<=10),np.sum(H*J)/np.sqrt(sq(H)*sq(J)),t)
def geo(A,V,stage):
    B=A-A[T].mean(0)
    P=B@V.T
    for year in [2024,2025,2026]:
        ix=np.flatnonzero(d.year==year)
        j=np.random.default_rng(871+year).choice(ix,600,False)
        base=desc(B[j])
        items={str(k):P[:,:k] for k in [1,2,4,8,16,32,64]}
        if stage=='Y':items.update(eje=(B@w)[:,None],filtro=g[:,None])
        items['total']=B
        for k,F in items.items():
            v=base if k=='total' else desc(F[j])
            stats=compare(base,v)
            if k=='4':assert np.isclose(stats[5],trustworthiness(B[j],F[j],n_neighbors=10))
            if k=='total':assert np.allclose(stats[:9],[0,1,0,1,1,1,1,1,1])
            if k=='filtro':
                err=sq(B[ix]-((g[ix]-A[T].mean(0)@w)[:,None]*w))/sq(B[ix])
            else:err=1-sq(F[ix])/sq(B[ix])
            if k=='4':assert np.isclose(err,sq(B[ix]-F[ix]@V[:4])/sq(B[ix]))
            put('geometria','modelo etapa periodo representacion n muestra retencion error stress rho_dist mae_cos cobertura_cos rho_cos confianza continuidad vecinos CKA empates10',name,stage,year,k,len(ix),len(j),1-err,err,*stats)
            if k=='4':print(name,stage,year,round(err,4),flush=True)
def series(s):
    assert len(s)==970 and np.isfinite(s).all() and s.index.equals(pd.date_range('2024-04-23','2026-12-18'))
    for year,b in s.groupby(s.index.year):put('series','modelo periodo dias ceros media sd',name,year,len(b),sum(b==0),b.mean(),b.std())
def init():
    global d,T,Z,ref,meta,name
    d=docs();T=d.train.values
    assert not d.title.isna().any() and not d.s.duplicated().any() and d.date.nunique()==965
    H=np.array([features(t) for t in d.title])
    Z=np.column_stack([np.ones(len(d)),(H-H[T].mean(0))/H[T].std(0)])
    meta=json.loads((out.parent/'tres/ejecucion.json').read_text())
    _,ix,m=cohort(d)
    a=Path('lectura_temporal_btc.txt').read_bytes()
    assert sha(a)=='6c9fa34eb3d59e66390bb12b7412cb399a0beb00ea023735e4e62e53ca28f93d'
    ref=pd.Series(list(''.join(a.decode().split())),index=ix)[m]
    assert list(ref.value_counts().reindex(list('DUBAMX')))==[42,34,12,28,13,71]
    with zipfile.ZipFile('BTC_transicion_20260901_20261218.zip') as f:raw=f.read('privado_transicion/predictores.csv')
    assert sha(raw)=='4b14deaf5c26338aec972462e67826e24c804dd23501a4a6970b5ab3a3219a8b'
    name='Qwen'
    series(pd.read_csv(io.BytesIO(raw),index_col=0,parse_dates=True,usecols=[0,list(pd.read_csv(io.BytesIO(raw),nrows=0)).index('Q')]).Q)
def prepare(key):
    global X,R,Y,w,z,g
    a=np.load(key+'.npz',allow_pickle=False)['x']
    info=meta['modelos'][key]
    assert list(a.shape)==info['forma'] and sha(a.tobytes())==info['sha256_matriz']
    X=a.astype(float);e=abs(np.linalg.norm(X,axis=1)-1).max()
    assert np.isfinite(X).all() and e<1e-5
    R=X-Z@np.linalg.lstsq(Z[T],X[T],rcond=None)[0];Y=unit(R)
    parts=[]
    for src in ['newsbtc.com','yahoo.com']:
        j=T&(d.media_name.values==src)
        parts.append(Y[j&(d.seed==1)].mean(0)-Y[j&(d.seed==-1)].mean(0))
    w=unit(np.mean(parts,axis=0));z=Y@w;g=z*d.modal.values
    f=Path(key+'.csv')
    assert sha(f.read_bytes())==meta['sha256'][f.name]
    s=pd.read_csv(f,index_col=0,parse_dates=True).signal
    series(s); delta=np.max(abs(s.values-daily(d,z).values))
    assert delta<1e-9
    put('integridad','modelo n d faltantes infinitos error_norma duplicados_X duplicados_Y error_diario',name,*X.shape,0,0,e,*[len(d)-len(set(map(lambda r:hashlib.sha256(r.tobytes()).digest(),a))) for a in [X,Y]],delta)
