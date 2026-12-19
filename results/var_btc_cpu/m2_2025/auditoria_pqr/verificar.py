"""Cruces con las tablas publicadas y comprobación directa de las escalas de planificación."""
import pandas as pd,numpy as np,math
from pathlib import Path
from statistics import NormalDist
root=Path('auditoria_pqr')
get=lambda k:pd.read_csv(root/(k+'.csv'))
hits=get('excepciones')
for yr in ('25','26'):
    prev=pd.read_csv('conjunto/r'+yr+'_metricas.csv').query("modelo=='M1' and limite==0.95")
    for r in prev.itertuples():
        a=hits[(hits.control=='M1_20'+yr)&(hits.alfa==r.alfa)].iloc[0]
        assert (a.fechas,a.excepciones)==(r.n,r.excepciones)
for r in pd.read_csv('controles/metricas.csv').query("modelo=='VD'").itertuples():
    v=hits[(hits.control=='VD_2026')&(hits.alfa==r.alfa)].iloc[0]
    assert v.excepciones==r.excepciones
for r in get('plan').itertuples():
    p=sum(math.comb(r.dias,i)*r.alfa**i*(1-r.alfa)**(r.dias-i) for i in range(5))
    assert abs(p-r.prob_menos_5)<1e-9
a=np.load('privado_controles.npz',allow_pickle=False)
for j,p in enumerate([.05,.01]):
    L=[]
    for k in ['VD','VDR']:
        e=a['y']-a[k][:,j]
        L.append(np.where(e>=0,p*e,(p-1)*e))
    w=(L[0]-L[1])/np.mean(L[0])
    w-=w.mean()
    for r in get('sensibilidad').query("referencia=='VD_2026'").itertuples():
        if r.alfa!=p:continue
        b=r.rezagos+1
        variance=np.square(np.convolve(w,np.ones(b))).sum()/(b*len(w))
        score=100*math.sqrt(variance/r.dias_futuros)*(NormalDist().inv_cdf(.975)+NormalDist().inv_cdf(.8))
        assert abs(score-r.cambio_detectable_pct)<1e-7
print('Verificación correcta')
