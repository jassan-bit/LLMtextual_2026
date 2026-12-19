"""Problema convexo condicional en la persistencia original. Perfil de control, sin elegir por resultados futuros."""
from scipy.optimize import linprog
from scipy.signal import lfilter
from scipy.sparse import hstack,eye
from pathlib import Path
import sys,pandas as pd,numpy as np
from m0_m1_mc import panel,loss,gain,ci,backtest
import piloto
out=Path('diagnostico')
z=panel(sys.argv[1])
def read(name):
    return pd.read_csv(name+'.csv',index_col='target_utc',parse_dates=['target_utc'],float_precision='round_trip')
z['Q']=pd.concat([read('factor_diario'),read('factor_2025')]).Q
prev=read('pronosticos')
assert z.Q.notna().all()
pr={};diag=[]
orig=piloto.minimize
def rec(*args,**kw):
    o=orig(*args,**kw)
    if o.success and np.isfinite(o.fun):fits.append(o)
    return o
piloto.minimize=rec
for m in range(1,13):
    ids=np.flatnonzero((z.index.year==2025)&(z.index.month==m))
    n=ids[0]
    y=z.y.values[:n]
    for p in [.05,.01]:
        vals=[]
        for name,cols in [('M1',['logn']),('M2',['logn','Q'])]:
            fits=[]
            X=z[cols].to_numpy()
            pred,_,_=piloto.fit_cav(y,z.lag.values[:ids[-1]+1],X[:ids[-1]+1],n,p)
            np.testing.assert_allclose(pred[ids],prev[name+'_'+str(p)].values[ids-253],rtol=0,atol=1e-10)
            b=min(fits,key=lambda x:x.fun).x
            rho=b[1]
            a=X/np.maximum(X[:n].std(0),1e-8)
            H=lfilter([1],[1,-rho],np.column_stack([np.ones(len(z)),abs(z.lag),a]),axis=0)
            offset=np.quantile(y,p)*rho**np.arange(1,len(z)+1)
            np.testing.assert_allclose(H[:n]@np.delete(b,1)+offset[:n],pred[:n],atol=1e-9,rtol=0)
            k=H.shape[1]
            lp=linprog(np.r_[np.zeros(k),np.full(n,p),np.full(n,1-p)],A_eq=hstack([H[:n],eye(n),-eye(n)]),
                b_eq=y-offset[:n],bounds=[(-20,20)]+[(-5,5)]*(k-1)+[(0,None)]*(2*n),method='highs')
            assert lp.success
            q=H@lp.x[:k]+offset
            old=loss(y,pred[:n],p).mean()
            new=loss(y,q[:n],p).mean()
            assert abs(new-lp.fun/n)<1e-7 and new<=old+1e-7
            pr.setdefault((name,p),np.full(365,np.nan))[ids-253]=q[ids]
            vals.extend([rho,old,new,100*(1-new/old)])
        diag.append([m,p,*vals,vals[5]-vals[1]])
pd.DataFrame(diag,columns=['mes','alfa']+[name+'_'+t for name in ['M1','M2'] for t in ['rho','powell','LP','mejora_pct']]+['diferencia_anidada']).to_csv(out/'optimizacion.csv',index=False)
rows=[]
y=z.y.values[253:]
for p in [.05,.01]:
    ref=loss(y,pr['M1',p],p)
    for name in ['M1','M2']:
        point=pr[name,p]
        L=loss(y,point,p)
        rows.append([name,p,L.mean(),gain(ref,L),*ci(ref,L,14),*backtest(y,point,p),int((pr[name,.01]>pr[name,.05]).sum())])
pd.DataFrame(rows,columns='modelo alfa QL ganancia_M1 inferior superior excepciones p_UC p_ind p_CC p_DQ exceso cruces'.split()).to_csv(out/'condicional.csv',index=False)
