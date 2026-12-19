"""Desde M2. Comprueba el archivo de desarrollo sin estimar modelos."""
import json,hashlib,sys
from pathlib import Path
import pandas as pd
import numpy as np
out=Path('protocolo_2027')
def check(ok):
    if not ok:raise ValueError('El archivo no coincide con el protocolo')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dates(a,b):return pd.date_range(a,b,freq='D')
def audit(market):
    check(sha(market)=='29365e4453e209e1e217cf29136ecdc5eb1025066a7fe59f86d2bbeda4ceaec0')
    check(sha('conjunto/conjunto.py')=='988cf771867737561ee3ede97c3ca5b691dede0933e24c314e357e23b64fc620')
    for file,digest in pd.read_csv('conjunto/insumos.csv').values:
        check(sha(file if file=='counts26.csv' else Path('mc26')/file)==digest)
    a=pd.read_csv(market,usecols=['symbol','date','complete']).query("symbol=='BTCUSDT' and complete")
    check(sha('cierres.csv')=='6d1e93a4472a9d1dded7225198f32c9ca936112ddc14bc7d6439a96d999d6622')
    b=pd.read_csv('cierres.csv',usecols=[0,1])
    check(b.BTCUSDT.gt(0).all())
    dt=pd.to_datetime(b.iloc[:,0],utc=True).dt.tz_localize(None)
    check(pd.DatetimeIndex(dt).equals(dates('2026-01-01','2026-08-31')))
    ix=pd.DatetimeIndex(pd.to_datetime(a.date,utc=True).dt.tz_localize(None)).append(pd.DatetimeIndex(dt))
    check(ix.is_unique and dates('2024-04-21','2026-08-31').isin(ix).all())
    raw=pd.read_csv('counts26.csv')
    check(pd.DatetimeIndex(raw.date).equals(dates('2026-01-01','2026-08-30')))
    rawdays=pd.concat([pd.read_csv(p,usecols=['publish_date']) for p in sorted(Path('mc26').glob('*.csv'))]).publish_date
    check(rawdays.isin(raw.date).all() and (rawdays.value_counts().reindex(raw.date,fill_value=0).values==raw['count'].values).all())
    panels=[pd.read_csv(f,usecols=['target_utc','n']).rename(columns={'target_utc':'date'}) for f in ['factor_diario.csv','factor_2025.csv']]
    panels.append(pd.read_csv('privado_panel26.csv',usecols=[0,1]).set_axis(['date','n'],axis=1))
    z=pd.concat(panels,ignore_index=True)
    z.index=pd.DatetimeIndex(z.date)
    check(z.index.equals(dates('2024-04-23','2026-08-31')))
    docs=pd.DataFrame(json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text()))[['publish_date']]
    days=pd.to_datetime(docs.publish_date)+pd.Timedelta(days=1)
    check(days.isin(z.index).all() and (z.n==days.value_counts().reindex(z.index,fill_value=0)).all())
    rows=[]
    for (year,g),p in zip(z.groupby(z.index.year),['../training.npz','test.npz','test26.npz']):
        with np.load(p,allow_pickle=False) as obj:shape=obj['x'].shape
        check(shape==(g.n.sum(),1536))
        rows.append([year,g.date.iloc[0],g.date.iloc[-1],len(g),int((g.n>0).sum()),int(g.n.sum()),shape[0]])
    check(len(rows)==3 and z.n.sum()==9908)
    pd.DataFrame(rows,columns='periodo inicio fin dias activos titulares vectores'.split()).to_csv(out/'inventario.csv',index=False)
if __name__=='__main__':audit(sys.argv[1])
