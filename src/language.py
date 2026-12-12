"""Length, QA and vocabulary on development documents only."""
from .common import *
from itertools import combinations
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.stats import linregress
import langid
lex={'M':'price prices drop fell decline loss losses liquidation volatility selloff',
     'C':'credit loan loans default debt collateral bankruptcy insolvency lender counterparty repayment',
     'L':'liquidity withdrawal withdrawals capacity depth spread slippage routing balance',
     'R':'regulation regulatory court law sec license investigation enforcement ban sanction',
     'U':'uncertainty uncertain unclear unknown pending unresolved risk possible'}
names=['Bitcoin','Lightning','Coinbase','Binance','Kraken','Bitfinex','MtGox','SEC','CFTC','DOJ','Tether','FTX','Federal Reserve']
def ent(c):
    a=np.array(list(c.values()),float);p=a[a>0]/a.sum()
    return -p@np.log2(p)
def mattr(w,k=50):
    if len(w)<k:return np.nan
    c=Counter(w[:k]);tot=len(c)
    for a,b in zip(w,w[k:]):
        c[a]-=1
        if not c[a]:del c[a]
        c[b]+=1;tot+=len(c)
    return tot/k/(len(w)-k+1)
def feature(r):
    s=r.texto_entregado; w=words(s); c=Counter(w); ss=sentences(s)
    assert all(s[i:j]==u for i,j,u in ss)
    assert ''.join(''.join(u.split()) for _,_,u in ss)==''.join(s.split())
    tags=langid.classify(s[:3500])[0]
    q=dict(blank=not s.strip(),html=bool(re.search(r'</?[A-Za-z]+(?:\s[^>]+)?>',s)),url=bool(re.search(r'https?://|www\.',s)),
        encoding=bool(re.search('�|Ã©|Â ',s)),control=bool(re.search('[\x00-\x08\x0b\x0c\x0e-\x1f]',s)),
        nonascii=not s.isascii(),ocr_alert=bool(re.search(r'\b(?:[a-zA-Z] ){6,}',s)),
        header=bool(re.search(r"(?i)this week.s newsletter|^#{1,5} |cette semaine",s[:240])),
        byline=bool(re.search(r'(?mi)^(?:by |written by |par )[A-Z]',s)),tail=s.rstrip()[-1] not in '.!?»”"’)',
        short_title=len(words(r.titular))<3,language_mismatch=r.idioma!=tags,
        repeated=len(ss)>len({norm(v) for _,_,v in ss}))
    return dict(version=r.id_version,story=r.id_noticia,source=r.fuente_id,lang=r.idioma,stage=r.stage,date=r.date,
        chars=len(s),clean_chars=len(norm(s)),words=len(w),sentences=len(ss),mean_word=np.mean(list(map(len,w))),
        mean_sentence=len(w)/len(ss),vocab=len(c),ttr=len(c)/len(w),mattr50=mattr(w),hapax=sum(n==1 for n in c.values()),
        entropy=ent(c),**{key:int(v) for key,v in q.items()})
def run():
    c,_=data(); docs=development(c)
    f=pd.DataFrame([feature(r) for r in docs.itertuples()])
    save(f,TAB/'documents.csv')
    summary=[]
    for k in ['source','lang','stage','year','genre','series']:
        sub=f.assign(year=f.date.str[:4],genre=f.source.map({'OP':'boletín','DOJ':'comunicado'}),series=f.source+'-'+f.lang)
        for group,v in sub.groupby(k):
            for field in f.columns[6:17]:
                summary.append(dict(by=k,group=group,measure=field,**stats(v[field])))
    save(summary,STA/'descriptive.csv')
    eng=docs[docs.stage.eq('train')&docs.idioma.eq('en')]
    docswords=[words(s) for s in eng.texto_entregado]
    freq=Counter(w for doc in docswords for w in doc)
    rank=np.arange(1,len(freq)+1)
    freqv=np.array(sorted(freq.values(),reverse=True))
    b=linregress(np.log(rank),np.log(freqv))
    x=Counter(); growth=[];N=0
    for doc in docswords:
        x.update(doc);N+=len(doc)
        growth.append([N,len(x)])
    a=linregress(*np.log(np.array(growth)).T)
    # Compress rank-frequency to breakpoints of the discrete curve.
    save(pd.DataFrame(dict(rank=rank,freq=freqv)).groupby('freq')['rank'].agg(['min','max']).reset_index(),STA/'zipf.csv')
    save(pd.DataFrame(growth,columns=['tokens','types']),STA/'heaps.csv')
    gram=[]
    for n in [1,2,3]:
        ct=Counter(' '.join(item) for line in eng.texto_entregado for _,_,s in sentences(line)
               for w in [words(s)] for item in zip(*[w[i:] for i in range(n)]))
        for token,fr in ct.most_common(40):gram.append(dict(n=n,term=token,count=fr,total=ct.total(),rate=fr/ct.total()))
    save(gram,TAB/'ngrams.csv')
    tf=TfidfVectorizer(tokenizer=words,token_pattern=None,lowercase=False,norm='l2',smooth_idf=True)
    weight=np.asarray(tf.fit_transform(eng.texto_entregado).mean(0))[0]
    save(pd.DataFrame({'term':tf.get_feature_names_out(),'mean_tfidf':weight}).nlargest(50,'mean_tfidf'),TAB/'tfidf.csv')
    sets=[set(doc) for doc in docswords]
    counts=[Counter(doc) for doc in docswords]
    rows=[]
    for k,s in lex.items():
        for term in s.split():
            rows.append(dict(signal=k,term=term,hits=freq[term],documents=sum(term in z for z in sets)))
    save(rows,PRO/'risk_lexicon.csv')
    namesout=[]
    for name in names:
        nums=[len(re.findall(r'\b'+name+r'\b',s,re.I)) for s in eng.texto_entregado]
        namesout.append(dict(name=name,hits=sum(nums),documents=sum(v>0 for v in nums)))
    save(namesout,TAB/'mentions.csv')
    popular=[row['term'] for row in sorted(rows,key=lambda r:-r['documents']) if row['documents']>=3][:12]
    edges=[]
    for a1,a2 in combinations(popular,2):
        ni,nj,nij=[sum(ok(z) for z in sets) for ok in (lambda z:a1 in z,lambda z:a2 in z,lambda z:{a1,a2}<=z)]
        edges.append(dict(A=a1,B=a2,ni=ni,nj=nj,nij=nij,pmi=np.log2(len(sets)*nij/(ni*nj)) if nij else np.nan))
    save(edges,TAB/'cooccurrence.csv')
    js(STA/'lexical.json',dict(n=len(eng),tokens=N,vocabulary=len(x),TTR=len(x)/N,hapax=sum(v==1 for v in x.values()),
          entropy=ent(x),zipf=-b.slope,zipf_R2=b.rvalue**2,heaps=a.slope,K=np.exp(a.intercept),heaps_R2=a.rvalue**2))
    print((STA/'lexical.json').read_text(),f.iloc[:,16:].sum())
if __name__=='__main__':run()

