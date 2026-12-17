"""Build a provisional screening ledger. Never inspect outcomes or assign splits."""
from pathlib import Path
import json,re,sys,unicodedata,csv
import numpy as np,pandas as pd
from bs4 import BeautifulSoup
from dateutil.parser import parse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from scipy.sparse.csgraph import connected_components
from datasketch import MinHash
from .harvest import sha,ROOT

OUT=ROOT/'results/feasibility'
TOPICS=dict(M=r'\b(?:volatility|price (?:drop|of bitcoin|decline|movement|increase)|market value|liquidations?)\b',
 C=r'\b(?:default|reimburse|counterparty|insolven\w*|bankrupt\w*|repayment|creditor\w*)\b',
 L=r'\b(?:withdraw\w*|liquidity|market depth|bid.ask|congestion|illiquid\w*)\b',
 R=r'\b(?:commission|regulator\w*|prohibition|penalt\w*|lawsuit|enforcement)\b',
 U=r'\b(?:uncertain\w*|potential loss\w*|risk of loss|at risk|could lose|may lose)\b')
def norm(s):return ' '.join(unicodedata.normalize('NFKC',s).split())
def canon(s):return sha(norm(s).casefold().encode())
def clean(path,r):
    raw=path.read_bytes()
    meta=json.loads(path.with_suffix('.json').read_text())
    if sha(raw)!=meta['sha256']:raise ValueError('capture drift')
    b=BeautifulSoup(raw.decode('utf-8','replace'),'html.parser')
    for x in b.select('nav,footer,script,style,aside'):x.decompose()
    if r['collection']=='OP':
        node=b.select_one('article.newsletter .post-content')
        date=b.select_one('time[datetime]')
        dated=date is not None and date['datetime'][:10]==r['day']
        complete=node is not None and bool(b.select_one('article header h1'))
    else:
        node=b.find('pre') or b
        first=norm(node.get_text(' '))[:450]
        day=re.search(r'\w+day, (\w+ \d{1,2}, \d{4})',first)
        dated=bool(day and str(parse(day[1]).date())==r['day'])
        complete=bool(b.find('pre') and r['uid'][2:] in first and 'BILLING CODE' in node.get_text()[-500:])
    if node is None:return None
    text=norm(node.get_text(' ',strip=True))
    english=len(re.findall(r'\b(?:the|and|of|to|by|from|this|that|is|are)\b',text,re.I))>=8
    topictext=text if r['collection']=='OP' else text.split('SUPPLEMENTARY INFORMATION:')[-1]
    ids=re.findall(r'\bSR-[A-Z0-9]+-20\d\d-\d+\b',text[:1800],re.I)
    entities=sorted(set(re.findall(r'\b(?:[A-Z][\w&.-]+ ){1,4}(?:Inc\.?|LLC|Trust|Exchange|Corp\.?|Commission|Fund|ETF)\b',text)))[:15]
    events=sorted(set(re.findall(r'\b(?:approv\w*|withdraw\w*|filing|reject\w*|liquidat\w*|halt\w*|suspend\w*|settle\w*|default\w*|breach\w*|congestion)\b',text.lower())))
    sents=re.split(r'(?<=[.?!])\s+(?=[A-Z0-9])',text)
    sentences={f'S{i:03}':s for i,s in enumerate(sents,1)}
    assert ' '.join(sentences.values())==text
    info=dict(**r,**meta,date_match=dated,complete=complete,words=len(text.split()),segments=len(sents),
        en=english,btc=len(re.findall(r'\b(bitcoins?|BTC)\b',text,re.I)),canonical=canon(text),
        dossier=ids[0].upper() if ids else '',entities='|'.join(entities),events='|'.join(events),
        adapted='�' in text,**{k:int(bool(re.search(v,topictext,re.I))) for k,v in TOPICS.items()})
    path.with_suffix('.segments.json').write_text(json.dumps(sentences,ensure_ascii=False))
    return info,text
def cluster(text):
    # Compact TF-IDF and MinHash comparison, LSA flag for human review.
    z=TfidfVectorizer(stop_words='english',ngram_range=(1,2),min_df=2,max_features=55000,sublinear_tf=True,dtype=np.float32).fit_transform(text)
    cos=(z@z.T).toarray()
    L=normalize(TruncatedSVD(96,random_state=1701).fit_transform(z))
    semantic=L@L.T
    np.fill_diagonal(semantic,0)
    H=[]
    for t in text:
        w=t.lower().split();m=MinHash(num_perm=128,seed=1701)
        for start in range(0,len(w)-2,1000):
            m.update_batch([' '.join(w[i:i+3]).encode() for i in range(start,min(start+1000,len(w)-2))])
        H.append(m.hashvalues)
    H=np.asarray(H);links=cos>=.85
    for i,h in enumerate(H):links[i]|=(H==h).mean(1)>=.80
    return links,semantic
def build(folder,corpus):
    if ROOT==folder.resolve() or ROOT in folder.resolve().parents:raise ValueError('private directory only')
    history=pd.read_csv(corpus,low_memory=False,dtype=str).fillna('')
    assert sha(corpus.read_bytes())==json.load(open(ROOT/'protocol/c3/lock.json'))['corpus']
    old=history[history.idioma.eq('en')&history.cuerpo_completo_verificado.eq('1')].texto_entregado.drop_duplicates().tolist()
    from src.financial_corpus.extension import frame
    old+=frame(folder.parent/'raw',folder.parent/'frame.csv').body.tolist()
    for uid in pd.read_csv(ROOT/'results/oev/screen.csv').id:
        old.append((folder.parent/'oev_sources'/(uid+'.txt')).read_text())
    rows=[];texts=[];missing=[]
    for r in csv.DictReader((folder/'frame.csv').open()):
        p=folder/(r['uid']+'.html')
        pair=clean(p,r) if p.exists() else None
        if pair is None:missing.append(r['uid']);continue
        info,text=pair;rows.append(info);texts.append(text)
    d=pd.DataFrame(rows);n=len(d)
    print('parsed',n,'prior',len(old),flush=True)
    links,similar=cluster(texts+old)
    keys={}
    for i,r in d.iterrows():
        for key in [r.canonical,r.dossier,norm(r.title).casefold()]:
            if not key:continue
            j=keys.setdefault(key,i);links[i,j]=links[j,i]=True
    _,family=connected_components(links,directed=False)
    d['cluster']=family[:n]
    d['prior']=np.isin(family[:n],family[n:])
    d['semantic_cosine']=similar[:n].max(1).round(5)
    d['nearest']=[d.iloc[j].uid if j<n else 'historical' for j in similar[:n].argmax(1)]
    d['topic_count']=d[list(TOPICS)].sum(axis=1)
    d['family_size']=d.groupby('cluster').uid.transform('size')
    d['availability_utc']=pd.to_datetime(d.capture,utc=True).dt.strftime('%Y-%m-%dT%H:%M:%SZ')
    d['translation_group']=d.url.str.replace('/en/newsletters/','/newsletters/',regex=False)
    d['event_check']=d.semantic_cosine.ge(.90)|d.title.str.contains('Year-in-Review|Year in Review|Correction',case=False)
    d['full']=d.complete&d.date_match&d.en&~d.adapted&d.words.ge(100)
    d['btc_focus']=d.title.str.contains(r'bitcoin|\bBTC\b',case=False)|d.btc.ge(3)
    d['screen']=d.full&d.btc_focus&~d.prior
    d['representative']=False
    reps=d[d.screen].sort_values(['day','uid']).drop_duplicates('cluster')
    d.loc[reps.index,'representative']=True
    d['status']=np.select([~d.full,~d.btc_focus,d.prior,~d.representative,d.event_check],
        ['incomplete_or_date','weak_link','previous_overlap','same_cluster','linkage_review'],'editorial_review')
    d['historical_forecast_allowed']=False
    d['split']='unassigned'
    d.to_csv(folder/'ledger.csv',index=False)
    from .aggregate import summarize
    summarize(d)
    s=dict(frame=n+len(missing),missing=missing,retrieved=n,full=int(d.full.sum()),prior_texts=len(old),
           eligible_screen=int(d.screen.sum()),groups=len(reps),flags={k:int(reps[k].sum()) for k in TOPICS},
           no_flags=int((reps.topic_count==0).sum()),status=d.status.value_counts().to_dict(),admitted=0)
    print({k:v for k,v in s.items() if k!='missing'})
    (OUT/'flow.json').write_text(json.dumps(s,indent=2)+'\n')
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
