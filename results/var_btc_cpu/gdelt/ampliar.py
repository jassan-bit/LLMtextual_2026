"""Muestra dirigida adicional. Requiere gal_btc.py y gkg_extra.py del mismo proyecto."""
from gkg_extra import *
def plan():
    src=Path('corpus_btc_v1.csv')
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='5a2e4200ac4548329693d65cdfa608e9d8ff57b22b17a21d013c5e77d6298b9b'
    c=pd.read_csv(src,usecols='fuente_id idioma titular publicado_en_utc url_registro'.split())
    c=c[c.fuente_id.eq('YAH') & c.idioma.eq('en') & c.titular.str.contains(pattern,case=False,na=False)&~c.titular.str.contains(exclude,case=False,na=False)].copy()
    t=pd.to_datetime(c.publicado_en_utc,format='mixed',utc=True)
    t=t[t.dt.year.between(2023,2025)]
    # Cada mes, densidad máxima por intervalo editorial de 30 minutos. Desempatar por el más temprano.
    counts=t.dt.floor('30min').value_counts().sort_index()
    slots=counts.groupby(counts.index.strftime('%Y-%m')).idxmax()
    times=sorted({(s+pd.Timedelta(minutes=k)).strftime('%Y%m%d%H%M%S') for s in slots for k in (30,60,90)})
    return times
if __name__=='__main__':
    times=plan()
    print(len(times),flush=True)
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        files=list(pool.map(gkg,times))
    print(pd.Series([a['status'] for a in files]).value_counts())
