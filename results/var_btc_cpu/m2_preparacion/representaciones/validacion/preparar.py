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
import os
valid=valid.reset_index(drop=True)
assert len(valid)==valid.id.nunique()==valid.h.nunique()==2077
cal=pd.read_csv(sys.argv[3],index_col=0).loc['2024-04-22':'2024-12-30','mc_unicos_30']
assert len(cal)==253 and (valid.publish_date.value_counts().reindex(cal.index,fill_value=0)==cal).all()
old=set()
for name,digest in [('panel16.json','6c5e05ab2eff4a899850082e275bb12c6eb9967e0a8041469cb7c5b21371452f'),
 ('ocho.json','07355ca0a6a1dc75436132cdc423915aab8eeb2f44ca0cb345ef932d96b0eb46'),
 ('real.json','443a4a75c3bc6557f8bf57737d4a097c40d516eeda3acc34f2d28794b3c8a00a')]:
    raw=Path(name).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==digest
    old.update(title(r['title']) for r in json.loads(raw))
assert len(old)==56 and old.issubset(set(valid.h))
valid['price']=valid.title.str.contains(r'\bprice\b',case=False)
valid['key']=valid.id.map(lambda x:hashlib.sha256(('MP-VALID-1701-'+x).encode()).hexdigest())
s=valid[~valid.h.isin(old)&valid.media_name.isin(['yahoo.com','newsbtc.com'])].sort_values('key')
print(s.groupby(['media_name','price']).size())
assert hashlib.sha256(Path(sys.argv[3]).read_bytes()).hexdigest()=='405db1dcba81bf6ecece3cbc6d8206705929abd8a09a2a1797689cbc87ec961c'
groups=['media_name','price']
random=s.groupby(groups).head(16)
assert len(random)==64
topics={'ETF':r'\betfs?\b','mineria':r'\b(?:miners?|mining|hashrate)\b','politica':r'\btrump\b','oferta':r'\b(?:whales?|holders?)\b'}
z=s[~s.index.isin(random.index)].copy()
flags=pd.DataFrame({k:z.title.str.contains(rx,case=False) for k,rx in topics.items()})
z=z[flags.sum(axis=1)==1].copy()
z['topic']=flags.loc[z.index].idxmax(axis=1)
print(z.groupby(['media_name','topic']).size())
theme=z[z.topic!='oferta'].groupby(['media_name','topic']).head(16)
assert len(theme)==96 and len(set(theme.index)|set(random.index))==160
valid['group']='train'
valid.loc[random.index,'group']='robust'
valid.loc[theme.index,'group']=theme.topic
assert old.isdisjoint(valid.loc[valid.group!='train','h'])
raw=valid[['title','publish_date','media_name','price','group']].to_json(orient='records',force_ascii=False).encode()
print(hashlib.sha256(raw).hexdigest(),random.publish_date.nunique(),theme.publish_date.nunique())
with open('training.json','xb') as f:f.write(raw)
