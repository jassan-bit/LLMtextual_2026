"""Ejecutar en copia privada con rutas del ajuste M2. Sin inferencia."""
import sys,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from fijo import verify,digest
from m0_m1_mc import panel,loss,ci,gain,backtest
import piloto
from scipy.signal import lfilter
out=Path('diagnostico')
verify()
assert __debug__
for file,h in json.loads(Path('verificacion.json').read_text())['sha256'].items():
    if file in ('pronosticos','perdidas','factor_2025'):assert digest(file+'.csv')==h
assert digest('../training.npz')==json.loads(Path('pca.json').read_text())['sha256']['training.npz']
assert digest('test.npz')==json.loads(Path('ejecucion.json').read_text())['sha256']
z=panel(sys.argv[1])
df=pd.DataFrame(json.loads(Path('privado.json').read_text()))
df['date']=pd.to_datetime(df.publish_date)+pd.Timedelta(days=1)
df['S']=df.media_name.eq('newsbtc.com').astype(float)
x=np.vstack([np.load(p,allow_pickle=False)['x'] for p in ['../training.npz','test.npz']]).astype(float)
assert x.shape==(5922,1536) and np.isfinite(x).all()
day=pd.DataFrame(x).groupby(df.date).mean()
train=day.values[day.index.year==2024]
assert len(train)==250
mu=train.mean(0)
u,s,v=np.linalg.svd(train-mu,full_matrices=False)
v*=np.sign(v[np.arange(len(s)),np.argmax(abs(v),axis=1)])[:,None]
params=pd.read_csv('base_pca.csv',float_precision='round_trip')
np.testing.assert_allclose(v[0],params.pc1,atol=1e-12)
np.testing.assert_allclose(mu,params['mean'],atol=1e-12)
daily=(day.values-mu)@v[:5].T
pc=['Q','PC2','PC3','PC4','PC5']
z[pc]=pd.DataFrame(daily,index=day.index,columns=pc).reindex(z.index,fill_value=0)
def read(name):
    return pd.read_csv(name+'.csv',index_col='target_utc',parse_dates=True,float_precision='round_trip')
raw=pd.concat([read('factor_diario'),read('factor_2025')])
assert raw.index.equals(z.index) and np.array_equal(z.n,raw.n)
np.testing.assert_allclose(raw.Q,z.Q,atol=1e-12,rtol=0)
z['Q']=raw.Q
z['S']=df.groupby('date').S.mean()
tr=(z.index.year==2024)&(z.n>0)
beta=np.polyfit(z.S[tr],z.Q[tr],1)
z['res']=(z.Q-np.polyval(beta,z.S)).fillna(0)
np.testing.assert_allclose(z.S.fillna(z.S[tr].mean()).loc['2025'],raw.S.loc['2025'],atol=1e-12)
df['q']=(x-mu)@params.pc1.to_numpy()
df['words']=df.title.str.split().str.len()
df['digits']=df.title.str.count(r'\d')
df['price']=df.title.str.contains(r'\bprice\b',case=False).astype(float)
df['question']=df.title.str.contains('?',regex=False).astype(float)
df['caps']=df.title.str.count(r'[A-Z]')/df.title.str.len()
sources=[]
for yr in (2024,2025):
    a=z[(z.index.year==yr)&z.S.notna()]
    b=df[(df.date.dt.year==yr)&df.media_name.isin(['newsbtc.com','yahoo.com'])].copy()
    both=b.groupby('date').S.nunique().eq(2)
    b=b[b.date.isin(both[both].index)]
    cols=['q','S','words','digits','price','question','caps']
    r=b[cols]-b.groupby('date')[cols].transform('mean')
    w=r.S.to_numpy()
    base=r.q@w/(w@w)
    within=(r.q.corr(r.S))**2
    W=r[cols[2:]].to_numpy()
    err=lambda t:t-W@np.linalg.lstsq(W,t,rcond=None)[0]
    adjusted=np.linalg.lstsq(r[cols[1:]],r.q,rcond=None)[0][0]
    part=np.corrcoef(err(w),err(r.q))[0,1]**2
    sources.append([yr,len(a),a.S.mean(),a.S.corr(a.Q),a.S.corr(a.Q)**2,1-(a.res**2).sum()/((a.Q-z.Q[tr].mean())**2).sum(),int(both.sum()),len(b),base,within,adjusted,part])
pd.DataFrame(sources,columns='periodo dias cuota correlacion R2_diario R2_fijo dias_mixtos titulares_mixtos diferencia_intradía R2_intradía diferencia_ajustada R2_parcial'.split()).to_csv(out/'fuente.csv',index=False)
q0=read('pronosticos')
test=z.index.year==2025
assert q0.index.equals(z.index[test])
names={'M2':['logn','Q'],'residual':['logn','res'],'PC1-3':['logn']+pc[:3],'PC1-5':['logn']+pc}
pred={};details=[];contrib={};frozen={}
orig=piloto.minimize
def record(*args,**kw):
    o=orig(*args,**kw)
    if o.success and np.isfinite(o.fun):fits.append(o)
    return o
piloto.minimize=record
for name,cols in names.items():
    for m in range(1,13):
        ids=np.flatnonzero(test&(z.index.month==m))
        n=ids[0]
        for p in [.05,.01]:
            fits=[]
            y=z.y.values[:n]
            X=z[cols].to_numpy()
            q,ok,spread=piloto.fit_cav(y,z.lag.values[:ids[-1]+1],X[:ids[-1]+1],n,p)
            pred.setdefault((name,p),np.full(618,np.nan))[ids]=q[ids]
            if name!='M2':continue
            np.testing.assert_allclose(q[ids],q0['M2_'+str(p)].values[ids-253],rtol=0,atol=1e-10)
            b=min(fits,key=lambda o:o.fun).x
            inp=X/np.maximum(X[:n].std(0),1e-8)
            parts=np.column_stack([np.full(618,b[0]),b[2]*abs(z.lag.values),inp*b[3:]])
            effects=lfilter([1],[1,-b[1]],parts,axis=0)
            effects[:,0]+=np.quantile(y,p)*b[1]**np.arange(1,619)
            np.testing.assert_allclose(effects[ids].sum(1),q[ids],atol=1e-10,rtol=0)
            contrib.setdefault(p,np.full((618,4),np.nan))[ids]=effects[ids]
            if m==10:frozen[p]=effects.sum(1)[test]
            details.append([m,p,*b,spread,ok])
    print(name,flush=True)
pd.DataFrame(details,columns='mes alfa intercepto persistencia abs_retorno logn Q rango_objetivo inicios'.split()).to_csv(out/'parametros.csv',index=False)
np.savez('diagnostico_privado.npz',**{k+str(p):v[test] for (k,p),v in pred.items()},**{'contrib'+str(k):v[test] for k,v in contrib.items()},**{'fijo'+str(k):v for k,v in frozen.items()})
