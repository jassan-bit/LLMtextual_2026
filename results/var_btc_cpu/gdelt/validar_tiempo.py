"""Auditoría sin transmitir el corpus. Usar con los scripts del directorio gdelt."""
import csv,collections
from gal_btc import *

def fecha_mc(value):
    if not isinstance(value,str) or not re.search(r'[T ]\d\d:\d\d',value):return None
    try:
        t=pd.Timestamp(value)
        return t.tz_convert('UTC') if t.tzinfo else None
    except (ValueError,TypeError):return None

def objetivo(t,latencia=0):
    return (t+pd.Timedelta(minutes=latencia)).floor('D')+pd.Timedelta(days=1)

def entrada_mc(f):
    with f.open(encoding='utf-8-sig') as stream:
        rows=csv.DictReader(stream)
        if not {'url','title','indexed_date'}<=set(rows.fieldnames or []):raise ValueError('Faltan campos')
        for row in rows:
            stamp=fecha_mc(row['indexed_date'])
            if stamp is None or not row['title'] or not row['url']:
                yield None
            else:yield stamp,canon(row['url']),title(row['title'])

def audit():
    src=Path('corpus_btc_v1.csv')
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='5a2e4200ac4548329693d65cdfa608e9d8ff57b22b17a21d013c5e77d6298b9b'
    c=pd.read_csv(src,usecols='id_noticia fuente_id idioma titular dia_publicacion_reportado url_original url_registro publicado_en_utc primera_disponibilidad_verificada_utc estado_disponibilidad uso_texto'.split(),low_memory=False)
    c=c[c.fuente_id.isin(['CDA','CP','YAH']) & c.idioma.eq('en') & c.titular.str.contains(pattern,case=False,na=False)&~c.titular.str.contains(exclude,case=False,na=False)].copy()
    c['day']=pd.to_datetime(c.dia_publicacion_reportado,utc=True,errors='coerce')
    start=c.groupby('id_noticia').day.min()
    start=start[start.dt.year.between(2023,2025)]
    c=c[c.id_noticia.isin(start.index)]
    assert len(start)==110523 and c.estado_disponibilidad.eq('solo_instantanea_retrospectiva').all()
    assert c.uso_texto.eq('solo_metadatos').all()
    out=root/'agregados'
    out.mkdir(exist_ok=True)
    g=c.groupby('fuente_id')
    g.agg(filas=('id_noticia','size'),familias=('id_noticia','nunique'),url_original=('url_original','count'),hora_utc=('publicado_en_utc','count'),marcas_archivo=('primera_disponibilidad_verificada_utc','nunique'),primera_copia=('primera_disponibilidad_verificada_utc','min')).to_csv(out/'fuentes_tiempo.csv')
    flags=c.assign(utc=c.publicado_en_utc.notna(),direct=c.url_original.notna()).groupby('id_noticia').agg(utc=('utc','max'),direct=('direct','max'),fuentes=('fuente_id','nunique'),dias=('day','nunique'))
    flags['mes']=start.dt.strftime('%Y-%m')
    flags['varias']=flags.fuentes>1
    flags['discrepan']=flags.dias>1
    flags.groupby('mes').agg(familias=('utc','size'),con_hora_utc=('utc','sum'),con_url_original=('direct','sum'),multifuente=('varias','sum'),fechas_distintas=('discrepan','sum')).to_csv(out/'meses.csv')
    print(flags[['utc','direct','varias','discrepan']].sum())
    print(flags.groupby(['direct','utc']).size())
    pairs=collections.defaultdict(set)
    titles=collections.defaultdict(set)
    links=collections.defaultdict(set)
    utc_pair={}
    for r in c.itertuples():
        h=title(r.titular)
        if not h:continue
        titles[h].add(r.id_noticia)
        for s in [r.url_original,r.url_registro]:
            u=canon(s)
            if u:
                pairs[u,h].add(r.id_noticia)
                links[u].add(r.id_noticia)
                if pd.notna(r.publicado_en_utc):
                    pub=pd.Timestamp(r.publicado_en_utc)
                    utc_pair[u,h]=min(pub,utc_pair.get((u,h),pub))
    summaries=[]
    def compare(group,records):
        lt=set()
        tt=set()
        first={}
        n=bad=amb=0
        delay={}
        for row in records:
            n+=1
            if row is None:
                bad+=1
                continue
            t,u,h=row
            if not u or not h:
                bad+=1
                continue
            lt.update(links.get(u,()))
            tt.update(titles.get(h,()))
            ids=pairs.get((u,h),())
            if len(ids)>1:amb+=1
            if len(ids)!=1:continue
            i=next(iter(ids))
            if i not in first or t<first[i]:
                first[i]=t
                delay[i]=(t-utc_pair[u,h]).total_seconds()/60 if (u,h) in utc_pair else None
        same=sum(t.floor('D')==start[i] for i,t in first.items())
        late=sum(t.floor('D')>start[i] for i,t in first.items())
        near=sum(objetivo(t,30)!=objetivo(t) for t in first.values())
        summaries.append([group,n,bad,len(lt),len(tt),amb,len(first),same,late,len(first)-same-late,near,sum(x is not None for x in delay.values()),sum(x is not None and x<0 for x in delay.values()),len({objetivo(t) for t in first.values()})])
    files=[]
    def gd(path):
        for f in sorted(path.glob('*.json')):
            a=json.loads(f.read_text())
            if path==cache:
                files.append({k:v for k,v in a.items() if k!='items'})
            if a['status']!='200':continue
            stamp=max(pd.to_datetime(a['batch'],format='%Y%m%d%H%M%S',utc=True),pd.Timestamp(a['modified']))
            for u,h in a['items']:yield stamp,u,h
    new=list(gd(cache))
    if len(files)!=90:raise ValueError('Falta ejecutar ampliar.py')
    pd.DataFrame(files).to_csv(out/'lotes_extra.csv',index=False)
    compare('GKG_adicional',new)
    if len(sys.argv)>2 and sys.argv[2]!='-':
        base=list(gd(Path(sys.argv[2])/'privado'))
        compare('GDELT_previo',base)
        compare('GDELT_union',base+new)
    if len(sys.argv)>3:compare('MediaCloud',entrada_mc(Path(sys.argv[3])))
    res=pd.DataFrame(summaries,columns='origen filas invalidas familias_url familias_titulo pares_ambiguos familias_par mismo_dia posterior anterior cambio_corte_30min par_con_hora_editorial_utc captura_antes_publicacion dias_objetivo'.split())
    print(res.to_string(index=False))
    res.to_csv(out/'contraste.csv',index=False)
if __name__=='__main__':audit()
