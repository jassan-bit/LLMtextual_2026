"""Uso: python cruce_mediacloud.py carpeta_csv carpeta_gdelt_previa carpeta_gdelt_adicional"""
from gal_btc import *
import collections
from validar_tiempo import fecha_mc,objetivo
out=Path('agregados_mc')
out.mkdir(exist_ok=True)
files=sorted(root.glob('mc_20*.csv'))
data=pd.concat([pd.read_csv(p,dtype=str) for p in files],ignore_index=True)
assert len(data)==data.id.nunique()==38678 and not data.isna().any().any()
total=pd.read_csv(root/'mc_atencion.csv').set_index('date')['count']
assert len(total)==1096 and data.publish_date.value_counts().reindex(total.index,fill_value=0).eq(total).all()
pd.DataFrame([(p.name,len(pd.read_csv(p)),hashlib.sha256(p.read_bytes()).hexdigest()) for p in files],columns=['archivo','filas','sha256']).to_csv(out/'manifest.csv',index=False)
data['stamp']=data.indexed_date.map(fecha_mc)
assert data.stamp.notna().all()
data['pub']=pd.to_datetime(data.publish_date,utc=True)
data['day']=data.stamp.dt.floor('D')
data['lag']=(data.day-data.pub).dt.days
data['same']=data.lag.eq(0)
data['late']=data.lag.gt(0)
data['early']=data.lag.lt(0)
data['eligible']=data.language.eq('en') & data.title.str.contains(pattern,case=False,na=False)&~data.title.str.contains(exclude,case=False,na=False)
data['target']=data.day+pd.Timedelta('1d')
data['ready30']=data.same & (data.stamp+pd.Timedelta(minutes=30)<data.target)
def report(x):
    return x.agg(filas=('id','size'),anterior=('early','sum'),mismo_dia=('same','sum'),posterior=('late','sum'),mismo_dia_30min=('ready30','sum'),mediana_dias=('lag','median'),dias_editoriales=('pub','nunique'),dias_indexacion=('day','nunique'))
data['year']=data.pub.dt.year
print(report(data.groupby('year')).to_string())
print(report(data.groupby('media_name')).to_string())
report(data.groupby(['year','media_name'])).to_csv(out/'medios.csv')
print('filas por ventana',len(data),data.eligible.sum(),len(data[data.same & data.eligible]),'dias',(data[data.same & data.eligible].day.nunique()))
print('cinco fechas de junio')
gaps=pd.to_datetime(['2025-06-'+str(x) for x in [19,24,26,27,28]],utc=True)
print(report(data[data.eligible & data.pub.isin(gaps)].groupby('pub')).to_string())
src=Path('corpus_btc_v1.csv')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='5a2e4200ac4548329693d65cdfa608e9d8ff57b22b17a21d013c5e77d6298b9b'
c=pd.read_csv(src,usecols='id_noticia fuente_id idioma titular dia_publicacion_reportado url_original url_registro publicado_en_utc'.split(),low_memory=False)
c=c[c.fuente_id.isin(['CDA','CP','YAH']) & c.idioma.eq('en') & c.titular.str.contains(pattern,case=False,na=False)&~c.titular.str.contains(exclude,case=False,na=False)].copy()
c['day']=pd.to_datetime(c.dia_publicacion_reportado,utc=True,errors='coerce')
start=c.groupby('id_noticia').day.min()
start=start[start.dt.year.between(2023,2025)]
assert len(start)==110523
pairs,links,titles=[collections.defaultdict(set) for _ in range(3)]
hours={}
for r in c[c.id_noticia.isin(start.index)].itertuples():
    h=title(r.titular)
    if not h:continue
    titles[h].add(r.id_noticia)
    for url in [r.url_original,r.url_registro]:
        u=canon(url)
        if not u:continue
        links[u].add(r.id_noticia)
        pairs[u,h].add(r.id_noticia)
        if pd.notna(r.publicado_en_utc):
            hh=pd.Timestamp(r.publicado_en_utc)
            hours[u,h]=min(hh,hours.get((u,h),hh))
def keyid(u,h):
    ids=pairs.get((u,h),())
    return next(iter(ids)) if len(ids)==1 else None
gd={}
for base in sys.argv[2:4]:
    for p in (Path(base)/'privado').glob('*.json'):
        obj=json.loads(p.read_text())
        if obj['status']!='200':continue
        stamp=max(pd.to_datetime(obj['batch'],format='%Y%m%d%H%M%S',utc=True),pd.Timestamp(obj['modified']))
        for u,h in obj['items']:
            i=keyid(u,h)
            if i:gd[i]=min(stamp,gd.get(i,stamp))
assert len(gd)==28
lu=set()
lt=set()
rows=[]
for r in data.sort_values('stamp').itertuples():
    u,h=canon(r.url),title(r.title)
    lu.update(links.get(u,()))
    lt.update(titles.get(h,()))
    i=keyid(u,h)
    if i:rows.append((i,r.stamp,r.media_name,r.pub,hours.get((u,h)),r.eligible))
x=pd.DataFrame(rows,columns=['family','stamp','source','pub','hour','en']).drop_duplicates('family').set_index('family')
x['day']=x.stamp.dt.floor('D')
x['base']=start.loc[x.index]
x['prior']=x.day<x.base
x['same']=x.day==x.base
x['late']=x.day>x.base
x['utc_ok']=x.hour.notna()&(x.stamp>=x.hour)
x['bad']=x.hour.notna()&(x.stamp<x.hour)
x['ok']=x.same & ~x.bad & x.en & x.pub.eq(x.base)
x['ok30']=x.ok & (x.stamp+pd.Timedelta(minutes=30)<x.base+pd.Timedelta(days=1))
x['gd']=x.index.isin(gd)
x['year']=x.base.dt.year
print('URL, titular, par, originales + GD',len(lu),len(lt),len(x),len(set(x.index)|set(gd)))
print(x.select_dtypes('bool').sum())
print('dias mismo dia',x[x.same].day.nunique(),'estricto',x[x.ok].day.nunique(),'con 30 min',x[x.ok30].day.nunique())
print('union fechas mismo dia',len(set(x[x.ok].day)|{v.floor('D') for v in gd.values()}),'union familias',len(set(x[x.ok].index)|set(gd)))
s=x.groupby(['year','source']).agg(pares=('stamp','size'),anterior=('prior','sum'),mismo_dia=('same','sum'),posterior=('late','sum'),hora_compatible=('utc_ok','sum'),hora_invertida=('bad','sum'),concordantes=('ok','sum'),con_margen=('ok30','sum'),solapamiento=('gd','sum'))
print(s.to_string())
s.to_csv(out/'cruce.csv')
d=pd.DataFrame(index=pd.date_range('2023-01-01','2025-12-31',tz='UTC'))
for col,df,key in [('consulta',data,'pub'),('titulos_en',data[data.eligible],'pub'),('titulos_en_mismo_dia',data[data.eligible & data.same],'pub'),('familias_base',start.to_frame('day'),'day'),('pares',x,'base'),('concordantes',x[x.ok],'base'),('margen_30',x[x.ok30],'base')]:
    d[col]=df.groupby(key).size().reindex(d.index,fill_value=0)
print(d.loc[gaps].to_string())
print(d.groupby(d.index.year).agg(lambda z:(z>0).sum()).to_string())
d.to_csv(out/'calendario_mc.csv',index_label='dia_editorial',date_format='%Y-%m-%d')
# Rama independiente. La admisión en cada instante usa exclusivamente registros ya indexados.
mc=data[data.eligible].copy()
mc['u']=mc.url.map(canon)
mc['h']=mc.title.map(title)
mc=mc[mc.u.ne('') & mc.h.ne('')].sort_values(['stamp','id'])
mc=mc[~mc.u.duplicated() & ~mc.h.duplicated()].copy()
mc=mc[mc.ready30 & ~mc.h.str.contains(r'\b(?:bitcoin (?:munari|private|cash|gold|sv)|athena bitcoin|presale|pepeto)\b')].copy()
mc['known_inversion']=[(u,h) in hours and t<hours[u,h] for u,h,t in zip(mc.u,mc.h,mc.stamp)]
mc=mc[~mc.known_inversion]
mc['pair']=[keyid(u,h) is not None for u,h in zip(mc.u,mc.h)]
print(mc.groupby(['year','media_name']).size())
print('independiente',len(mc),mc.day.nunique(),mc.pair.sum())
d['mc_unicos_30']=mc.groupby('day').size().reindex(d.index,fill_value=0)
d['mc_medios_30']=mc.groupby('day').media_name.nunique().reindex(d.index,fill_value=0)
print(d.loc[gaps,'mc_unicos_30'])
print(d.groupby(d.index.year).mc_unicos_30.agg(['sum',lambda x:(x>0).sum()]))
d.to_csv(out/'calendario_mc.csv',index_label='dia_editorial',date_format='%Y-%m-%d')
