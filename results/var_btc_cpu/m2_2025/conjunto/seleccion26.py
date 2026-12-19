from gal_btc import canon,title,pattern,exclude
from pathlib import Path
import pandas as pd,json,re,hashlib,sys
from validar_tiempo import fecha_mc
data=pd.concat([pd.read_csv(p,dtype=str) for p in sorted(Path(sys.argv[1]).glob('mc_20*.csv'))])
files=sorted(Path('mc26').glob('*.csv'))
new=pd.concat([pd.read_csv(p,dtype=str) for p in files])
total=pd.read_csv('counts26.csv',index_col='date')['count']
assert len(data)==38678 and len(total)==242 and total.sum()==len(new)
assert list(total.index)==list(pd.date_range('2026-01-01','2026-08-30').strftime('%Y-%m-%d'))
assert new.publish_date.value_counts().reindex(total.index,fill_value=0).eq(total).all()
data=pd.concat([data,new],ignore_index=True)
assert data.id.is_unique and not new.isna().any().any()
print('Registros',len(new))
m=data[data.language.eq('en') & data.title.str.contains(pattern,case=False)&~data.title.str.contains(exclude,case=False)].copy()
m['stamp']=m.indexed_date.map(fecha_mc)
m['u']=m.url.map(canon)
m['h']=m.title.map(title)
m=m[m.u.ne('')&m.h.ne('')].sort_values(['stamp','id'])
m=m[~m.u.duplicated()&~m.h.duplicated()]
t=pd.to_datetime(m.publish_date,utc=True)
m=m[(m.stamp.dt.floor('D')==t)&(m.stamp+pd.Timedelta(minutes=30)<t+pd.Timedelta(days=1))&m.publish_date.between('2024-04-22','2026-08-30')&~m.h.str.contains(r'\b(?:bitcoin (?:munari|private|cash|gold|sv)|athena bitcoin|presale|pepeto)\b')]
import csv
hours={}
with open(sys.argv[2],encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        if not '2023-01-01'<=r['dia_publicacion_reportado'][:10]<='2026-08-30':continue
        if r['fuente_id'] not in ['CDA','CP','YAH'] or r['idioma']!='en' or not r['publicado_en_utc']:continue
        h=title(r['titular'])
        for url in [r['url_original'],r['url_registro']]:
            u=canon(url)
            t=pd.Timestamp(r['publicado_en_utc'])
            hours[u,h]=min(t,hours.get((u,h),t))
valid=m[[t>=hours.get((u,h),t) for u,h,t in zip(m.u,m.h,m.stamp)]]
import os
valid=valid.reset_index(drop=True)
cols=['title','publish_date','media_name']
assert valid.iloc[:5922][cols].to_json(orient='records',force_ascii=False).encode()==Path('privado.json').read_bytes()
part=valid.iloc[5922:].copy()
assert part.publish_date.between('2025-12-31','2026-08-30').all()
print(len(part),part.media_name.value_counts(),part.publish_date.nunique())
part['objetivo']=pd.to_datetime(part.publish_date)+pd.Timedelta(days=1)
assert (part.stamp+pd.Timedelta(minutes=30)<part.objetivo.dt.tz_localize('UTC')).all()
counts=part.groupby('objetivo').size().reindex(pd.date_range('2026-01-01','2026-08-31'),fill_value=0)
print(counts.groupby(counts.index.month).agg(['sum','min','max']))
raw=part[cols].to_json(orient='records',force_ascii=False).encode()
print(hashlib.sha256(raw).hexdigest())
with open('titulos26.json','xb') as f:f.write(raw)
pd.DataFrame([(p.name,hashlib.sha256(p.read_bytes()).hexdigest()) for p in files+[Path('counts26.csv')]],columns=['archivo','sha256']).to_csv('conjunto/insumos.csv',index=False)
