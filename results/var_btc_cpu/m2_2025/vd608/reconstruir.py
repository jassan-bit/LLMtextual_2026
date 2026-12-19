"""Control VD mensual. No lee embeddings ni estima PQR."""
from conjunto import fit,grid,digest,panel
import numpy as np,pandas as pd,sys,json,re
from pathlib import Path
if not __debug__:raise RuntimeError("Ejecutar sin -O")
for p,h in [('conjunto/conjunto.py','988cf771867737561ee3ede97c3ca5b691dede0933e24c314e357e23b64fc620'),
 ('privado_panel26.csv','cec50c51c5c430b4ae8b7c135c5cfbb3d2001bcb9e802120cb340230ca215693'),
 ('privado_controles.npz','e514be027318f7f5efbdd01aa5cc50ddcbe7450c2223797fd823eee5a4bd0d56'),
 ('privado.json','f299c4b0c9e04355f39d3abcf0c694cf9db6fbe62c3fb1016ea5bcfc90a3b6db'),
 ('titulos26.json','e080c898a5af5bfb66e221383abf14164cb358410f9f9b6f35e8cbca9e32e3b3'),
 (sys.argv[2],'98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880')]:
    assert digest(p)==h,p
cols=['n','logn','y','lag']
z=pd.concat([panel(sys.argv[1])[cols],pd.read_csv('privado_panel26.csv',index_col=0,parse_dates=True,float_precision='round_trip')[cols]])
assert z.index.equals(pd.date_range('2024-04-23','2026-08-31'))
assert np.array_equal(z.y.values[:-1],z.lag.values[1:])
df=pd.DataFrame(json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text()))
lex=set(pd.read_csv(sys.argv[2]).term)
def density(t):
    words=re.findall('[a-z]+',t.lower())
    return 1000*sum(w in lex for w in words)/len(words)
dates=pd.to_datetime(df.publish_date)+pd.Timedelta(days=1)
assert len(df)==9908 and dates.value_counts().reindex(z.index,fill_value=0).eq(z.n).all()
z['D']=df.title.map(density).groupby(dates).mean().reindex(z.index,fill_value=0.)
np.testing.assert_allclose(z.loc['2025','D'],pd.read_csv('factor_2025.csv').D,atol=1e-10,rtol=0)
z['vol20']=z.lag.rolling(20).std(ddof=0)
z['prev20']=z.lag.rolling(20).sum()
bounds=z.vol20.iloc[:253].dropna().quantile([1/3,2/3]).to_numpy()
z['grupo']=np.searchsorted(bounds,z.vol20)
pred=np.full((861,2),np.nan)
logs=[];maxerr=0.
for month in pd.period_range('2025-01','2026-08',freq='M'):
    ix=np.flatnonzero(z.index.to_period('M')==month)
    n=ix[0];end=ix[-1]+1
    y=z.y.values[:n]
    lag=z.lag.values[:end]
    X=z[['logn','D']].values[:end]
    opts=[(fit(y,lag,X,r),r) for r in grid if r<=.95]
    (val,q,b,scale),rho=min(opts,key=lambda t:(t[0][0],t[1]))
    pred[ix]=q[ix]
    state=np.quantile(y,[.05,.01])
    for i in range(end):
        state=rho*state+b[0]+b[1]*abs(lag[i])+np.clip(X[i]/scale,-1.,1.)@b[2:]
        maxerr=max(maxerr,float(np.max(abs(state-q[i]))))
    logs.append([str(month),n,rho,val,len(ix)])
z[['q05','q01']]=pred
z=z.iloc[253:].copy()
assert len(z)==608 and z.notna().all().all() and (z.q01<=z.q05).all() and (z.q05<=0).all()
a=np.load('privado_controles.npz',allow_pickle=False)
diff=abs(a['VD']-pred[618:])
assert maxerr<1e-9 and diff.max()<1e-9 and np.array_equal(z.y.values[365:],a['y'])
for col in ['05','01']:
    z['hit'+col]=(z.y<z['q'+col]).astype(int)
    z['score'+col]=int(col)/100-z['hit'+col]
    z['exceso'+col]=(z['q'+col]-z.y).clip(lower=0)
assert z.hit01.le(z.hit05).all()
z.insert(0,'texto_utc',z.index-pd.Timedelta(days=1))
z.to_csv('privado_vd608.csv',index_label='objetivo_utc',float_format='%.17g')
pd.DataFrame(logs,columns=['mes','n_ajuste','rho','objetivo','n_prueba']).to_csv('vd608/ajustes.csv',index=False)
stats=dict(n=len(z),n_ajustes=len(logs),cortes_vol20=bounds.tolist(),error_recursion=maxerr,error_2026=float(diff.max()),sha256=digest('privado_vd608.csv'))
Path('vd608/integridad.json').write_text(json.dumps(stats,indent=2))
print(stats)
