"""Verificación independiente de proyección, exclusiones y primer autovector."""
from pathlib import Path
import numpy as np,pandas as pd,json,hashlib
from scipy.spatial.distance import cosine
if not __debug__:raise RuntimeError('Ejecutar sin -O')
info=json.loads(Path('pca.json').read_text())
for p,h in info['sha256'].items():
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
frame=pd.read_csv('factor_diario.csv',parse_dates=['day_utc','target_utc'])
params=pd.read_csv('base_pca.csv',float_precision='round_trip')
assert len(frame)==253 and len(params)==1536
assert np.array_equal(frame.target_utc,pd.date_range('2024-04-23','2024-12-31'))
assert (frame.target_utc-frame.day_utc==pd.Timedelta('1D')).all()
x=np.load('training.npz',allow_pickle=False)['x'].astype(float)
df=pd.DataFrame(json.loads(Path('training.json').read_text()))
dates=pd.to_datetime(df.publish_date)
assert dates.nunique()==250 and len(df)==len(x)==2077
q=[];means=[]
w=params.pc1.to_numpy()
assert w[np.argmax(abs(w))]>0 and abs(w@w-1)<1e-10
for row in frame.itertuples():
    v=x[dates==row.day_utc]
    assert len(v)==row.n
    if row.n:
        means.append(v.sum(axis=0)/len(v))
        q.append(np.mean((v-params['mean'].to_numpy())@w))
    else:
        assert row.Q_std==row.Q==0
        q.append(0.)
np.testing.assert_allclose(frame.Q,q,atol=1e-12,rtol=0)
np.testing.assert_allclose(frame.Q_std,np.array(q)/info['sigma_active'],atol=1e-11,rtol=0)
b=np.asarray(means)
np.testing.assert_allclose(b.mean(axis=0),params['mean'],atol=1e-12,rtol=0)
b-=b.mean(axis=0)
val,vec=np.linalg.eigh(b@b.T)
u=b.T@vec[:,-1]/np.sqrt(val[-1])
assert abs(abs(u@w)-1)<1e-10 and abs(val[-1]/val.sum()-info['variance'][0])<1e-10
# Estabilidad descriptiva al retirar un mes. No se modifica el factor principal.
sensitivity={}
for mo in sorted(dates.dt.month.unique()):
    y=b[frame.loc[frame.n>0,'day_utc'].dt.month.to_numpy()!=mo]
    y=y-y.mean(axis=0)
    e,h=np.linalg.eigh(y@y.T)
    v=y.T@h[:,-1]/np.sqrt(e[-1])
    sensitivity[str(mo)]=float(abs(v@w))
result=dict(max_error=float(np.max(abs(frame.Q-q))),abs_cosine=float(abs(u@w)),omit_month_cosine=sensitivity)
Path('verificacion.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
print(result)
