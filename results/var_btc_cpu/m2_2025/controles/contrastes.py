"""Análisis posterior, con datos locales y sin cargar Qwen."""
from conjunto import fit,grid,history,digest,Path,json,pd,np,sys
from evaluar26 import inputs
import re
from scipy.signal import lfilter
if not __debug__:raise RuntimeError('Usar Python sin -O')
out=Path('controles')
z=inputs(sys.argv[1])
_,coef=history(sys.argv[1])
assert digest(sys.argv[2])=='98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880'
words=set(pd.read_csv(sys.argv[2]).term)
def density(t):
    w=re.findall('[a-z]+',t.lower())
    return 1000*sum(i in words for i in w)/len(w)
df=pd.DataFrame(json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text()))
df['date']=pd.to_datetime(df.publish_date)+pd.Timedelta(days=1)
df['D']=df.title.map(density)
z['D']=df.groupby('date').D.mean().reindex(z.index,fill_value=0.)
assert len(df)==9908
np.testing.assert_allclose(z.loc['2025','D'],pd.read_csv('factor_2025.csv').D,atol=1e-10,rtol=0)
a=df[df.date.dt.year==2026].copy()
x=np.load('test26.npz',allow_pickle=False)['x'].astype(float)
pca=pd.read_csv('base_pca.csv',float_precision='round_trip')
a['Q']=(x-pca['mean'].values)@pca.pc1.values
a['S']=a.media_name.eq('newsbtc.com').astype(float)
a['B']=a.media_name.eq('bitcoin.com')
assert a.B.sum()==986 and len(a)==3986
new=z.index.year==2026
dates=z.index[new]
assert len(dates)==243
s=a[~a.B].groupby('date')
n=s.size().reindex(dates,fill_value=0)
z['V0']=z.logn.copy()
z['R0']=z.R.copy()
z['D0']=z.D.copy()
z.loc[new,'V0']=np.log1p(n).values
z.loc[new,'D0']=s.D.mean().reindex(dates,fill_value=0).values
z.loc[new,'R0']=(s.Q.mean()-np.polyval(coef,s.S.mean())).reindex(dates,fill_value=0).values
# Si al retirar Bitcoin.com el día queda vacío, R0 es cero.
z['soloR']=z.R0
has=a.groupby('date').B.sum().reindex(dates,fill_value=0)>0
assert np.allclose(z.loc[dates[~has],'R'],z.loc[dates[~has],'R0'])
assert n.sum()==3000 and z.notna().all().all()
print('Dias con B, dias vacios sin B',has.sum(),sum(n==0),flush=True)
models={'V':['logn'],'VR':['logn','R'],'VD':['logn','D'],'VDR':['logn','D','R'],
        'sinB_V':['V0'],'sinB_VR':['V0','R0'],'sinB_VD':['V0','D0'],'sinB_VDR':['V0','D0','R0'],
        'solo_factor':['logn','R0']}
pred={};log=[];aux={}
def run(name,X,skip=0):
    for m in range(1,9):
        ix=np.flatnonzero(new&(z.index.month==m))
        start=ix[0];end=ix[-1]+1
        y=z.y.values[skip:start]
        lag=z.lag.values[skip:end]
        sols=[fit(y,lag,X[skip:end],r) for r in grid if r<=.95]
        rho=grid[np.argmin([u[0] for u in sols])]
        val,q,b,scale=min(sols,key=lambda u:u[0])
        pred.setdefault(name,np.full((243,2),np.nan))[ix-618]=q[ix-skip]
        log.append([name,m,len(y),rho,val])
        if name in ['VR','VDR']:
            # Reutilizar parámetros y estado al cierre del mes previo. Cambiar solo R durante los pronósticos.
            for delay in range(1,91):
                t=X[ix].copy()
                t[:,-1]=X[ix-delay,-1]
                u=np.column_stack([np.ones(len(t)),abs(z.lag.values[ix]),np.clip(t/scale,-1,1)])
                f=lfilter([1],[1,-rho],u@b,axis=0,zi=rho*q[[start-1]])[0]
                aux.setdefault(name+str(delay),np.full((243,2),np.nan))[ix-618]=f
    print(name,flush=True)
for name,cols in models.items():
    run(name,z[cols].values)
    if name in ['V','VR']:
        key='M10.95' if name=='V' else 'M2R0.95'
        np.testing.assert_allclose(pred[name],np.load('privado_r26_pronosticos.npz')[key],atol=1e-9,rtol=0)
# Contraste de sensibilidad con reestimación completa y periodo común de ajuste.
for k in [0,1,7,14,28,56]:
    X=z[['logn','R']].values.copy()
    X[:,1]=z.R.shift(k)
    run('lag'+str(k),X,56)
run('lag_base',z[['logn']].values,56)
for v in [*pred.values(),*aux.values()]:
    assert np.isfinite(v).all() and (v[:,1]<=v[:,0]+1e-8).all() and v.max()<1e-8
pd.DataFrame(log,columns='modelo mes n rho objetivo'.split()).to_csv(out/'ajustes.csv',index=False)
np.savez('privado_controles.npz',**pred,**aux,y=z.y.values[new],has=has.to_numpy(),active=n.values>0)
