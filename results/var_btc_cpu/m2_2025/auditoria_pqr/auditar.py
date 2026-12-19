"""Solo contabilidad, geometría descriptiva y planificación. Sin ajuste ni inferencia de modelos."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binom,norm
from fijo import verify,digest
from m0_m1_mc import panel
if not __debug__:raise RuntimeError('Ejecutar sin -O')
out=Path('auditoria_pqr')
verify()
for p,h in {
'../training.npz':'b58ecac081c604745cf2df62e028f1c51e53b3c9e33b4e652fce3feae853abbd',
'test.npz':'379de7dee9175bcf87c2e10c7f536c8cf75ff40f7d20e97bf11cb20fe854fb4e',
'test26.npz':'91e4dbf64e9101a529a6679ae990186351fab098aac7efc2bae263932fef688c',
'titulos26.json':'e080c898a5af5bfb66e221383abf14164cb358410f9f9b6f35e8cbca9e32e3b3',
'privado_r25_pronosticos.npz':'a6dcebb657d59132ae77e1d6b857db60e403b3440b9c10b07e3a19b344ea05a4',
'privado_r26_pronosticos.npz':'bfd78f7681ad1923aecb3f038d84e5f4096a585ab2c397bb6c0a3eb003e130be',
'privado_controles.npz':'e514be027318f7f5efbdd01aa5cc50ddcbe7450c2223797fd823eee5a4bd0d56',
'privado_panel26.csv':'cec50c51c5c430b4ae8b7c135c5cfbb3d2001bcb9e802120cb340230ca215693'
}.items():assert digest(p)==h,p
def save(name,rows,cols):
    pd.DataFrame(rows,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
z=pd.concat([panel(sys.argv[1])[['y','n']],pd.read_csv('privado_panel26.csv',index_col=0,parse_dates=True,float_precision='round_trip')[['y','n']]])
assert z.index.equals(pd.date_range('2024-04-23','2026-08-31')) and z.notna().all().all()
df=pd.DataFrame(json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text()))
dates=pd.to_datetime(df.publish_date)+pd.Timedelta(days=1)
assert dates.value_counts().reindex(z.index,fill_value=0).eq(z.n).all()
x=np.vstack([np.load(f,allow_pickle=False)['x'] for f in ('../training.npz','test.npz','test26.npz')]).astype(float)
assert x.shape==(9908,1536) and np.isfinite(x).all()
daily=pd.DataFrame(x).groupby(dates).mean()
geo=[]; support=[]
for n in [253,618,861]:
    m=z.iloc[:n]
    b=daily.loc[:m.index[-1]].values
    assert len(b)==m.n.gt(0).sum()
    b=b-b.mean(axis=0)
    G=b@b.T
    pr=np.trace(G)**2/(G*G).sum()
    geo.append([n,int(m.n.sum()),len(b),n-len(b),len(b)-1,1536-len(b)+1,pr])
    for a in [.05,.01]:
        h=m.y<m.y.quantile(a,interpolation='linear')
        support.append([n,a,n*a,h.sum(),sum(h&m.n.gt(0)),h.groupby(m.index.to_period('M')).sum().max()])
save('geometria',geo,'fechas titulares activas vacias rango_maximo nulidad_minima participacion')
save('colas',support,'fechas alfa esperadas marginales marginales_activas max_mes')
prev=[np.load('privado_r'+yr+'_pronosticos.npz',allow_pickle=False) for yr in ('25','26')]
c=np.load('privado_controles.npz',allow_pickle=False)
assert np.array_equal(c['y'],z.y.values[-243:])
np.testing.assert_allclose(prev[1]['M10.95'],c['V'],atol=1e-9,rtol=0)
q=np.vstack([a['M10.95'] for a in prev])
r=np.vstack([a['M2R0.95'] for a in prev])
case=[('M1_2025',z.iloc[253:618],q[:365],r[:365]),('M1_2026',z.iloc[618:],q[365:],r[365:]),('M1_total',z.iloc[253:],q,r),('VD_2026',z.iloc[618:],c['VD'],c['VDR'])]
hits=[]; noise=[]
for tag,m,control,expanded in case:
    for j,a in enumerate([.05,.01]):
        active=m.n>0
        e=m.y-control[:,j]
        h=(e<0)&active
        bymonth=h.groupby(m.index.to_period('M')).sum()
        hits.append([tag,a,len(m),active.sum(),(e<0).sum(),h.sum(),len(bymonth),int(sum(bymonth>0)),bymonth.max(),h.sum()-bymonth.max(),(e==0).sum()])
        def qloss(f):
            err=m.y.values-f[:,j]
            return np.maximum(err*a,err*(a-1))
        u,v=qloss(control),qloss(expanded)
        diff=(u-v)/u.mean()
        for L in [7,14,28]:
            w=diff-diff.mean()
            var=(w@w+2*sum((1-k/(L+1))*(w[k:]@w[:-k]) for k in range(1,L+1)))/len(w)
            assert var>0
            for T in [365,730,1095]:
                noise.append([tag,a,L,T,100*np.sqrt(var/T)*(norm.ppf(.975)+norm.ppf(.8))])
save('excepciones',hits,'control alfa fechas activas excepciones con_texto meses meses_con_excepcion max_mes minimo_al_omitir_mes empates')
save('sensibilidad',noise,'referencia alfa rezagos dias_futuros cambio_detectable_pct')
plan=[]
for n in [243,365,618,861,730,1095,2000]:
    for a in [.05,.01]:
        plan.append([n,a,n*a,binom.ppf(.025,n,a),binom.ppf(.975,n,a),binom.cdf(4,n,a),binom.sf(9,n,a),binom.sf(19,n,a)])
save('plan',plan,'dias alfa esperadas p025 p975 prob_menos_5 prob_al_menos_10 prob_al_menos_20')
