"""Contraste independiente por dualidad, pronósticos, DQ y bootstrap directo."""
import numpy as np,pandas as pd
from scipy.stats import chi2
from scipy.optimize import linprog
from pathlib import Path
out=Path(__file__).resolve().parent
assert __debug__
def close(x,y):np.testing.assert_allclose(x,y,atol=1e-8,rtol=0)
z=np.load('pool_reservado.npz',allow_pickle=False)
q=z['q'];y=z['y'];s=z['s'];n=365
assert pd.DatetimeIndex(z['fechas']).equals(pd.date_range('2025-01-01','2026-12-18'))
cal=pd.read_csv(out/'calibracion.csv');m=pd.read_csv(out/'metricas.csv');c=pd.read_csv(out/'contrastes.csv')
assert (len(cal),len(m),len(c))==(13,28,234)
close(z['Base'],q[n:]);close(z['TFIDF_Mean'],z['Llama_Cross'])
results=[]
for r in cal.itertuples():
    u=z['u_'+r.modelo]
    close(max(abs(u[:n])),r.escala)
    v=np.clip(u/r.escala,-1,1);h=np.stack([s,v,s*v],1)
    f=q*(1+h@np.array([r.a,r.b,r.c]))[:,None]
    close(z[r.modelo],f[n:])
    e=(y[:n,None]-q[:n]).ravel()
    a=np.tile([.05,.01],n)
    B=(q[:n,:,None]*h[:n,None,:]).reshape(-1,3)
    # Dual: maximizar e'v - 0.1 ||B'v|| infinito para alfa-1 <= v <= alfa.
    mat=np.c_[np.vstack([B.T,-B.T]),-np.ones(6)]
    opt=linprog(np.r_[-e,.1],A_ub=mat,b_ub=np.zeros(6),bounds=list(zip(a-1,a))+[(0,None)],method='highs-ipm')
    assert opt.success
    err=(y[:n,None]-f[:n]).ravel()
    cost=np.maximum(err*a,err*(a-1)).sum()/n
    close([cost,cost],[r.QL_suma_2025,-opt.fun/n])
    results.append([r.modelo,abs(cost+opt.fun/n),int((f[:,1]>f[:,0]).sum())])
pd.DataFrame(results,columns=['modelo','brecha_dual_por_dia','cruces']).to_csv(out/'dualidad.csv',index=False)
for j,a in enumerate([.05,.01]):
    L={}
    for r in m[m.alfa==a].itertuples():
        f=z[r.modelo];assert (f[:,1]<=f[:,0]).all()
        e=y[n:]-f[:,j];u=(e<0)-a
        X=np.c_[np.ones(348),f[4:,j],np.stack([u[4-k:352-k] for k in range(1,5)],1)]
        stat=u[4:]@X@np.linalg.lstsq(X,u[4:],rcond=None)[0]/(a*(1-a))
        L[r.modelo]=np.maximum(e*a,e*(a-1))
        close([L[r.modelo].mean(),sum(e<0),chi2.sf(stat,6)],[r.QL,r.excepciones,r.p_DQ])
    for b in (7,14,28):
        start=np.random.default_rng(20261218).integers(352,size=(5000,(351+b)//b))
        ix=np.hstack([(u[:,None]+np.arange(b))%352 for u in start.T])[:,:352]
        V={k:v[ix].mean(1) for k,v in L.items()}
        for r in c[(c.alfa==a)&(c.bloque==b)].itertuples():
            B=r.base;K=r.candidato
            gains=100*(V[B]-V[K])/V[B]
            close([100*(L[B]-L[K]).mean()/L[B].mean(),*np.percentile(gains,[2.5,97.5])],[r.ganancia,r.inferior,r.superior])
print('OK',max(v[1] for v in results))
