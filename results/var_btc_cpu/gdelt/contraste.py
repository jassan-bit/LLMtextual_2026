from gal_btc import *
import collections

def audit():
    first,c,_,gaps,regular=run()
    c=c[c.id_noticia.isin(first.id_noticia)]
    dates=first.set_index('id_noticia').day.dt.strftime('%Y%m%d').to_dict()
    pairs=collections.defaultdict(set)
    links=collections.defaultdict(set)
    labels=collections.defaultdict(set)
    names=collections.defaultdict(set)
    for obj in c.itertuples():
        key=title(obj.titular)
        labels[key].add(obj.id_noticia)
        names[obj.id_noticia].add(key)
        for link in (obj.url_original,obj.url_registro):
            url=canon(link)
            if url:
                pairs[url,key].add(obj.id_noticia)
                links[url].add(obj.id_noticia)
    results=[]
    manifest=[]
    for path in sorted(cache.glob('*.json')):
        z=json.loads(path.read_text())
        kind='GKG' if '.gkg.' in path.name else 'GAL'
        batch=z['batch']
        row={k:v for k,v in z.items() if k!='items'}
        row.update(product=kind,mentions=len(z['items']))
        manifest.append(row)
        if z['status']!='200':continue
        stamp=max(pd.Timestamp(z['modified']),pd.to_datetime(batch,format='%Y%m%d%H%M%S',utc=True))
        for url,key in z['items']:
            if not key:continue
            results.append((stamp,url,key,kind,batch))
    out=root/'publico'
    out.mkdir(exist_ok=True)
    pd.DataFrame(manifest).sort_values(['batch','product']).to_csv(out/'lotes.csv',index=False)
    data=pd.DataFrame(results,columns='stamp url key kind batch'.split()).sort_values('stamp')
    data['date']=data.stamp.dt.strftime('%Y%m%d')
    data['explicit']=data.key.str.contains(r'\bbitcoin\b')
    data["strict"]=data.explicit & ~data.key.str.contains(r"\b(?:bitcoin (?:munari|private|cash|gold|sv)|athena bitcoin|presale|pepeto)\b")
    data['family']=data.apply(lambda x: next(iter(pairs[x.url,x.key])) if len(pairs[x.url,x.key])==1 else None,axis=1)
    print('all',len(data),'distinct url title',len(data.drop_duplicates(['url','key'])),'linky',data.url.isin(links).sum())
    print('links available',len(set.union(*links.values())))
    print('URL families',len(set().union(*(links[x] for x in data.url))))
    print('titles families',len(set().union(*(labels[x] for x in data.key))))
    print('both families',data.family.nunique())
    m=data.dropna(subset=['family']).drop_duplicates('family')
    print('same',sum(m.date==m.family.map(dates)),'before',sum(m.date<m.family.map(dates)),'after',sum(m.date>m.family.map(dates)))
    print('dates per year',data.groupby(data.date.str[:4]).agg({'url':'nunique','family':'nunique','date':'nunique'}))
    g=gaps.strftime('%Y%m%d')
    sub=data[data.date.isin(g)&data.explicit]
    print('38 gaps',len(sub),sub.date.nunique(),sub.url.nunique(), 'missing',sorted(set(g)-set(sub.date)))
    print('hits',sub.groupby('date').url.nunique().to_dict())
    strict=sub[sub.strict].sort_values("stamp").drop_duplicates("key")
    print("strict",len(strict),strict.date.nunique(),sorted(set(g)-set(strict.date)))
    print("url only, label only",len(set().union(*(links[x] for x in data.url))-set(m.family)),len(set().union(*(labels[x] for x in data.key))-set(m.family)))
    days=pd.date_range('2023-01-01','2026-08-31',tz='UTC')
    d=pd.DataFrame(index=days.strftime('%Y%m%d'))
    d['regular']=d.index.isin(regular.strftime('%Y%m%d')).astype(int)
    d['gap']=d.index.isin(g).astype(int)
    d['candidates']=first.groupby(first.day.dt.strftime('%Y%m%d')).size().reindex(d.index,fill_value=0)
    d.loc[d.index>'20251231','candidates']=None
    mf=pd.DataFrame(manifest)
    ok=mf[mf.status=='200'].copy()
    ok['date']=[max(b[:8],a[:10].replace('-','')) for b,a in zip(ok.batch,ok.modified)]
    d['files']=ok.groupby('date').size().reindex(d.index,fill_value=0)
    d['urls']=data.groupby('date').url.nunique().reindex(d.index,fill_value=0)
    d['bitcoin_urls']=data[data.explicit].groupby('date').url.nunique().reindex(d.index,fill_value=0)
    d['first_match']=m.groupby('date').family.nunique().reindex(d.index,fill_value=0)
    d["gap_screened"]=strict.groupby("date").size().reindex(d.index,fill_value=0)
    d.loc[(d.gap==0)|(d.files==0),"gap_screened"]=None
    d.loc[d.files==0,['urls','bitcoin_urls','first_match']]=None
    d.to_csv(out/'calendario.csv',index_label='fecha_utc',float_format='%.0f')
    print('reports',mf.groupby(['product','status']).size(),ok.rows.sum(),ok.bad.sum())
    print('days with archives',sum(d.files>0),sum((d.files>0)&(d.gap==1)))
    print('regular only',d[d.regular==1].groupby(d[d.regular==1].index.str[:4]).count().urls)
    print('gaps domains',sub.url.str.split('/').str[0].value_counts().head(8))
    sub.to_csv(root/'privado'/'control.csv',index=False)
if __name__=='__main__':audit()
