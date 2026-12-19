"""Recálculo por calendario, sin volver a estimar el control."""
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
if not __debug__:raise RuntimeError('Usar Python sin -O')
out=Path('vd608')
z=pd.read_csv('privado_vd608.csv',index_col=0,parse_dates=True,float_precision='round_trip')
assert hashlib.sha256(Path('privado_vd608.csv').read_bytes()).hexdigest()==json.loads((out/'integridad.json').read_text())['sha256']
months=pd.read_csv(out/'mensual.csv')
runs=pd.read_csv(out/'rachas.csv')
prev=np.load('privado_controles.npz',allow_pickle=False)
np.testing.assert_allclose(prev['VD'],z[['q05','q01']].values[-243:],rtol=0,atol=1e-9)
records=[]
for c in ['05','01']:
    q=z['q'+c]
    hit=(z.y<q)&z.n.gt(0)
    assert (z.y!=q).all() and hit.sum()==months[months.cola==int(c)].con_texto.sum()
    for k in [1,3,7,14]:
        starts=hit&~hit.shift(1,fill_value=False).rolling(k,min_periods=1).max().astype(bool)
        row=runs[(runs.periodo=='total')&(runs.cola==int(c))&(runs.separacion==k)].iloc[0]
        assert starts.sum()==row.episodios
        if k==7:
            groups=z[hit].groupby(starts.cumsum()[hit])
            for _,x in groups:
                records.append([c,str(x.index.min().to_period('M')),str(x.index.max().to_period('M')),len(x),x['exceso'+c].sum()])
            assert groups.size().max()==row.max_tamano
pd.DataFrame(records,columns=['cola','inicio_mes','fin_mes','dias','exceso']).groupby(['cola','inicio_mes','fin_mes']).agg(episodios=('dias','size'),excepciones=('dias','sum'),exceso_maximo=('exceso','max')).to_csv(out/'concentracion.csv')
print('Controles superados')
