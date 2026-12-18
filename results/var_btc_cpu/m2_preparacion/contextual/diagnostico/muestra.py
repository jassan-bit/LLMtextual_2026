from gal_btc import canon,title,pattern,exclude
from pathlib import Path
import pandas as pd,json,re,hashlib,sys
from validar_tiempo import fecha_mc
data=pd.concat([pd.read_csv(p,dtype=str) for p in sorted(Path(sys.argv[1]).glob('mc_202[34]Q*.csv'))])
m=data[data.language.eq('en') & data.title.str.contains(pattern,case=False)&~data.title.str.contains(exclude,case=False)].copy()
m['stamp']=m.indexed_date.map(fecha_mc)
m['u']=m.url.map(canon)
m['h']=m.title.map(title)
m=m[m.u.ne('')&m.h.ne('')].sort_values(['stamp','id'])
m=m[~m.u.duplicated()&~m.h.duplicated()]
t=pd.to_datetime(m.publish_date,utc=True)
m=m[(m.stamp.dt.floor('D')==t)&(m.stamp+pd.Timedelta(minutes=30)<t+pd.Timedelta(days=1))&m.publish_date.between('2024-04-22','2024-12-30')&~m.h.str.contains(r'\b(?:bitcoin (?:munari|private|cash|gold|sv)|athena bitcoin|presale|pepeto)\b')]
prior={r['id'] for r in json.loads(Path('panel16.json').read_text())}
print(len(m),len(prior&set(m.id)))
m=m[~m.id.isin(prior)].reset_index(drop=True)
assert len(m)==2074 and prior.isdisjoint(m.id)
import csv
hours={}
with open(sys.argv[2],encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        if not '2023-01-01'<=r['dia_publicacion_reportado'][:10]<='2024-12-31':continue
        if r['fuente_id'] not in ['CDA','CP','YAH'] or r['idioma']!='en' or not r['publicado_en_utc']:continue
        h=title(r['titular'])
        for url in [r['url_original'],r['url_registro']]:
            u=canon(url)
            t=pd.Timestamp(r['publicado_en_utc'])
            hours[u,h]=min(t,hours.get((u,h),t))
valid=m[[t>=hours.get((u,h),t) for u,h,t in zip(m.u,m.h,m.stamp)]]
print('valid',len(valid)+16)
assert len(valid)==2061
# Selección intencional previa, guardada localmente en orden D,D,R,R,E,E,N,N.
sel=valid.loc[json.loads(Path('indices.json').read_text())]
assert len(sel)==sel.id.nunique()==sel.publish_date.nunique()==8
raw=sel[['title','publish_date']].to_json(orient='records',force_ascii=False).encode()
print(hashlib.sha256(raw).hexdigest())
with open('ocho.json','xb') as out:out.write(raw)
