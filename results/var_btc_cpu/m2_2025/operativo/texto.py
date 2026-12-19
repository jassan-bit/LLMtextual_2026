"""Desde M2 con las dependencias de conjunto/seleccion26.py."""
from pathlib import Path
import pandas as pd,json,re,hashlib,sys
from gal_btc import canon,title,pattern,exclude
from validar_tiempo import fecha_mc
p=Path('privado_transicion')
new=pd.read_csv(p/'news.csv',dtype=str)
total=pd.read_csv(p/'counts.csv',index_col='date')['count']
assert __debug__ and list(total.index)==list(pd.date_range('2026-08-31','2026-12-17').strftime('%Y-%m-%d'))
assert total.sum()==len(new)==2907 and not new.isna().any().any()
assert new.publish_date.value_counts().reindex(total.index,fill_value=0).eq(total).all()
data=pd.concat([pd.read_csv(f,dtype=str) for f in sorted(Path(sys.argv[1]).glob('mc_20*.csv'))+sorted(Path('mc26').glob('*.csv'))]+[new],ignore_index=True)
assert data.id.is_unique
m=data[data.language.eq('en') & data.title.str.contains(pattern,case=False)&~data.title.str.contains(exclude,case=False)].copy()
m['stamp']=m.indexed_date.map(fecha_mc)
m['u']=m.url.map(canon)
m['h']=m.title.map(title)
m=m[m.u.ne('')&m.h.ne('')].sort_values(['stamp','id'])
m=m[~m.u.duplicated()&~m.h.duplicated()]
t=pd.to_datetime(m.publish_date,utc=True)
m=m[(m.stamp.dt.floor('D')==t)&(m.stamp+pd.Timedelta(minutes=30)<t+pd.Timedelta(days=1))&m.publish_date.between('2024-04-22','2026-12-17')&~m.h.str.contains(r'\b(?:bitcoin (?:munari|private|cash|gold|sv)|athena bitcoin|presale|pepeto)\b')]
import csv
hours={}
with open(sys.argv[2],encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        if not '2023-01-01'<=r['dia_publicacion_reportado'][:10]<='2026-12-17':continue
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
assert valid.iloc[:9908][cols].to_dict('records')==json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text())
g=valid.iloc[9908:].copy()
assert g.publish_date.between('2026-08-31','2026-12-17').all()
g[cols].to_json(p/'textos.json',orient='records',force_ascii=False)
z=pd.DataFrame({'bruto':total,'admisible':g.publish_date.value_counts().reindex(total.index,fill_value=0)})
z.index=pd.to_datetime(z.index)+pd.Timedelta(days=1)
v=pd.read_csv(p/'control.csv',index_col=0)
assert z.index.equals(pd.to_datetime(v.index,utc=True).tz_localize(None)) and v.coincide.all()
z['cierres']=1
z['activos']=z.admisible.gt(0).astype(int)
z['minutos']=1440
for name,s in g.groupby('media_name'):
    z[name]=s.publish_date.value_counts().reindex(total.index,fill_value=0).values
w=z.groupby(z.index.month).sum()
w.to_csv('operativo/continuidad.csv',index_label='mes_objetivo')
print(w.to_string(),len(g),g.media_name.value_counts())
s=new.copy()
s['mes']=(pd.to_datetime(s.publish_date)+pd.Timedelta(days=1)).dt.month
s['candidato']=s.language.eq('en') & s.title.str.contains(pattern,case=False)&~s.title.str.contains(exclude,case=False)
s['mismo_dia']=s.candidato & (s.indexed_date.map(fecha_mc).dt.floor('D')==pd.to_datetime(s.publish_date,utc=True))
s['final']=s.id.isin(g.id)
s.groupby(['mes','media_name']).agg(bruto=('id','size'),candidato=('candidato','sum'),mismo_dia=('mismo_dia','sum'),final=('final','sum')).to_csv('operativo/medios.csv')
