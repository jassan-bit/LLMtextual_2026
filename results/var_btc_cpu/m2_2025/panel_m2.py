from gal_btc import canon,title,pattern,exclude
from pathlib import Path
import pandas as pd,json,re,hashlib,sys
from validar_tiempo import fecha_mc
data=pd.concat([pd.read_csv(p,dtype=str) for p in sorted(Path(sys.argv[1]).glob('mc_20*.csv'))])
m=data[data.language.eq('en') & data.title.str.contains(pattern,case=False)&~data.title.str.contains(exclude,case=False)].copy()
m['stamp']=m.indexed_date.map(fecha_mc)
m['u']=m.url.map(canon)
m['h']=m.title.map(title)
m=m[m.u.ne('')&m.h.ne('')].sort_values(['stamp','id'])
m=m[~m.u.duplicated()&~m.h.duplicated()]
t=pd.to_datetime(m.publish_date,utc=True)
m=m[(m.stamp.dt.floor('D')==t)&(m.stamp+pd.Timedelta(minutes=30)<t+pd.Timedelta(days=1))&m.publish_date.between('2024-04-22','2025-12-30')&~m.h.str.contains(r'\b(?:bitcoin (?:munari|private|cash|gold|sv)|athena bitcoin|presale|pepeto)\b')]
import csv
hours={}
with open(sys.argv[2],encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        if not '2023-01-01'<=r['dia_publicacion_reportado'][:10]<='2025-12-31':continue
        if r['fuente_id'] not in ['CDA','CP','YAH'] or r['idioma']!='en' or not r['publicado_en_utc']:continue
        h=title(r['titular'])
        for url in [r['url_original'],r['url_registro']]:
            u=canon(url)
            t=pd.Timestamp(r['publicado_en_utc'])
            hours[u,h]=min(t,hours.get((u,h),t))
valid=m[[t>=hours.get((u,h),t) for u,h,t in zip(m.u,m.h,m.stamp)]]
import os
valid=valid.reset_index(drop=True)
assert len(valid)==valid.id.nunique()==valid.h.nunique()==5922
cal=pd.read_csv(sys.argv[3],index_col=0).loc['2024-04-22':'2025-12-30','mc_unicos_30']
assert len(cal)==618 and (valid.publish_date.value_counts().reindex(cal.index,fill_value=0)==cal).all()
assert hashlib.sha256(Path(sys.argv[3]).read_bytes()).hexdigest()=='405db1dcba81bf6ecece3cbc6d8206705929abd8a09a2a1797689cbc87ec961c'
assert len(data)==data.id.nunique()==38678
assert valid.stamp.is_monotonic_increasing
assert (valid.publish_date<='2024-12-30').sum()==2077
print(valid.groupby([valid.publish_date.gt('2024-12-30'),'media_name']).size())
raw=valid[['title','publish_date','media_name']].to_json(orient='records',force_ascii=False).encode()
print(hashlib.sha256(raw).hexdigest())
with open('privado.json','xb') as f:f.write(raw)
