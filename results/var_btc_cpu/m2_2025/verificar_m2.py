"""Verificaciones independientes a partir de los archivos exportados."""
import json,sys,hashlib,numpy as np,pandas as pd
from pathlib import Path
from m0_m1_mc import panel
if not __debug__:raise RuntimeError('Usar Python sin -O')
z=panel(sys.argv[1]).loc['2025']
q,l,f=[pd.read_csv(p+'.csv',index_col='target_utc',parse_dates=['target_utc'],float_precision='round_trip') for p in ['pronosticos','perdidas','factor_2025']]
assert all(z.index.equals(a.index) for a in (q,l,f))
assert np.array_equal(pd.to_datetime(f.day_utc)+pd.Timedelta(days=1),z.index)
assert np.array_equal(f.n,z.n) and f.n.sum()==3845 and (f.n==0).sum()==1
assert f.S.between(0,1).all() and (f.loc[f.n==0,['Q','D','Q_std']]==0).all().all()
assert l.shape==q.shape==(365,18)
stats=pd.read_csv('metricas.csv')
for r in stats.itertuples():
    k=r.modelo+'_'+str(r.alfa)
    diff=z.y-q[k]
    np.testing.assert_allclose(l[k],np.maximum(diff*r.alfa,diff*(r.alfa-1)),atol=1e-13,rtol=0)
    assert sum(diff<0)==r.excepciones and abs(l[k].mean()-r.QL)<1e-11
    assert sum(q[r.modelo+'_0.01']>q[r.modelo+'_0.05'])==r.cruces
for r in pd.read_csv('comparaciones.csv').itertuples():
    base=l[r.base+'_'+str(r.alfa)].sum()
    other=l[r.ampliado+'_'+str(r.alfa)].sum()
    assert abs(100*(base-other)/base-r.ganancia_pct)<1e-8
fit=pd.read_csv('ajustes.csv')
assert fit.groupby(['modelo','alfa']).mes.nunique().eq(12).all() and len(fit)==216
for r in fit.itertuples():
    assert r.entrenamiento==(pd.Timestamp(2025,r.mes,1)-pd.Timestamp('2024-04-23')).days
files='factor_2025 pronosticos perdidas comparaciones periodos ordenadas ajustes metricas'.split()
out={'n_predictions':q.size,'n_fits':len(fit),'min_converged':int(fit.inicios_validos.min()),
'corr_Q_S_active':f.loc[f.n>0,'S'].corr(f.loc[f.n>0,'Q']),
'source_empty':float(f.loc[f.n==0,'S'].iloc[0]),'sha256':{p:hashlib.sha256(Path(p+'.csv').read_bytes()).hexdigest() for p in files}}
Path('verificacion.json').write_text(json.dumps(out,indent=2,allow_nan=False))
print(out['n_predictions'],out['min_converged'])
