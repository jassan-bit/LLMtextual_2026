from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode
import hashlib,html,unicodedata,re,sys,json,zipfile,io
import pandas as pd,numpy as np
pattern=r'\b(?:bitcoin|btc|xbt)\b'
exclude=r'\bbitcoin (?:cash|sv|gold)\b'
def title(t):
    return ' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',html.unescape(str(t))).casefold()))
def canon(u):
    a=urlsplit(str(u))
    if not a.hostname:return ''
    q=sorted((k,v) for k,v in parse_qsl(a.query) if not k.lower().startswith('utm_') and k not in ['fbclid','gclid'])
    return a.hostname.removeprefix('www.')+a.path.rstrip('/')+('?' + urlencode(q) if q else '')

def fecha_mc(value):
    if not isinstance(value,str) or not re.search(r'[T ]\d\d:\d\d',value):return None
    try:
        t=pd.Timestamp(value)
        return t.tz_convert('UTC') if t.tzinfo else None
    except (ValueError,TypeError):return None


def read():
    paths=sorted(Path('mc').glob('*.csv'))
    data=pd.concat([pd.read_csv(p,dtype=str) for p in paths],ignore_index=True)
    assert data.id.is_unique
    m=data[data.language.eq('en') & data.title.str.contains(pattern,case=False)&~data.title.str.contains(exclude,case=False)].copy()
    m['stamp']=m.indexed_date.map(fecha_mc)
    m['u']=m.url.map(canon)
    m['h']=m.title.map(title)
    m=m[m.u.ne('')&m.h.ne('')].sort_values(['stamp','id'])
    m=m[~m.u.duplicated()&~m.h.duplicated()]
    t=pd.to_datetime(m.publish_date,utc=True)
    m=m[(m.stamp.dt.floor('D')==t)&(m.stamp+pd.Timedelta(minutes=30)<t+pd.Timedelta(days=1))&m.publish_date.between('2024-04-22','2026-08-30')&~m.h.str.contains(r'\b(?:bitcoin (?:munari|private|cash|gold|sv)|athena bitcoin|presale|pepeto)\b')]
    
    hours={}
    import csv
    with open('raw/corpus_btc_v1.csv',encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if not '2023-01-01'<=r['dia_publicacion_reportado'][:10]<='2026-08-30':continue
            if r['fuente_id'] not in ['CDA','CP','YAH'] or r['idioma']!='en' or not r['publicado_en_utc']:continue
            h=title(r['titular'])
            for url in [r['url_original'],r['url_registro']]:
                u=canon(url)
                t=pd.Timestamp(r['publicado_en_utc'])
                hours[u,h]=min(t,hours.get((u,h),t))
    m=m[[t>=hours.get((u,h),t) for u,h,t in zip(m.u,m.h,m.stamp)]]
    
    with zipfile.ZipFile('BTC_transicion_20260901_20261218.zip') as z:
        x=pd.read_csv(io.BytesIO(z.read('privado_transicion/predictores.csv')),index_col=0,parse_dates=True)
        extra=z.read('privado_transicion/textos.json')
    idx=pd.to_datetime(m.publish_date)+pd.Timedelta(days=1)
    n=np.expm1(x.logn).round().astype(int)
    diff=idx.value_counts().reindex(n.index,fill_value=0)-n
    print(len(paths),len(data),len(m),diff[diff>0].value_counts().to_dict())
    print('días con exceso',diff[diff>0].index[:20].tolist())
    for a,b in [('2024-04-22','2024-12-30'),('2024-04-22','2025-12-30'),('2025-12-31','2026-08-30')]:
        g=m[m.publish_date.between(a,b)][['title','publish_date','media_name']]
        raw=g.to_json(orient='records',force_ascii=False).encode()
        print(a,b,len(g),hashlib.sha256(raw).hexdigest())
    return m,x,extra
def pack():
    m,x,e=read()
    assert __debug__ and len(m)==9908
    dirs=[('privado.json',m.iloc[:5922],'f299c4b0c9e04355f39d3abcf0c694cf9db6fbe62c3fb1016ea5bcfc90a3b6db'),
          ('titulos26.json',m.iloc[5922:],'e080c898a5af5bfb66e221383abf14164cb358410f9f9b6f35e8cbca9e32e3b3')]
    assert hashlib.sha256(e).hexdigest()=='ee63c5945db5619b35724a29b80bb2971ba4f62296a3d37a00b3cbeb883081bc'
    texts=[]
    with zipfile.ZipFile('Titulares_BTC_11053.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name,g,sha in dirs:
            raw=g[['title','publish_date','media_name']].to_json(orient='records',force_ascii=False).encode()
            assert hashlib.sha256(raw).hexdigest()==sha
            z.writestr(name,raw);texts.extend(json.loads(raw))
        z.writestr('textos.json',e);texts.extend(json.loads(e))
    df=pd.DataFrame(texts)
    date=pd.to_datetime(df.publish_date)+pd.Timedelta(days=1)
    assert len(df)==11053 and date.is_monotonic_increasing
    np.testing.assert_allclose(np.log1p(date.value_counts().reindex(x.index,fill_value=0)),x.logn)
    print(len(df),date.nunique(),date.max())
if __name__=='__main__':pack()
