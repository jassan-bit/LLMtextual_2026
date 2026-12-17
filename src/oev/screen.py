"""Metadata only for publication. Families are provisional. Never assigns a label."""
from pathlib import Path
import pandas as pd
import numpy as np
import json,re,sys,hashlib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from src.financial_corpus.panel import groups,norm
from .acquire import sha
# Link enforcement actions/republications. Conservative shared-family flags.
LINKS={'bitfinex':['76de','6ef9','ff0b','5bd9','6a11','ab1c'],'spence':['871c','2fb8'],
       'mti':['689d','e5d6'],'etp-redemption':['a1ed','e444'],'historical-sec-hack':['94a1'],
       'historical-gaw':['55bd'],'aggregate-ftc':['9551','bc3b']}
def screen(dest,history):
    old=pd.read_csv(history,low_memory=False,dtype=str).fillna('')
    assert sha(history.read_bytes())==json.load(open('protocol/c3/lock.json'))['corpus']
    new=pd.DataFrame(json.loads((dest/'inventory.json').read_text()))
    if 'error' in new:new=new[new.error.isna()].copy()
    prior=pd.read_csv('protocol/c3/sources.csv')
    def key(url):return str(url).split('?')[0].rstrip('/').split('/')[-1]
    known=set(old.url_original.map(key))|set(prior.url.map(key))
    historical=old[old.idioma.eq('en') & old.cuerpo_completo_verificado.eq('1')]
    oldtext=historical.texto_entregado.drop_duplicates().tolist()
    from src.financial_corpus.extension import frame
    previous=frame(dest.parent/'raw',dest.parent/'frame.csv')
    if len(oldtext)<200 or len(previous)!=75:raise ValueError("historical screen incomplete")
    oldtext+=previous.body.tolist()
    texts=[(dest/(i+'.txt')).read_text() for i in new.id]
    assert all(sha(x.encode())==s for x,s in zip(texts,new.sha256))
    documents=texts+oldtext
    grp=groups(documents)
    # Latent semantic screening is a review flag, never proof of independence.
    x=TfidfVectorizer(stop_words='english',sublinear_tf=True).fit_transform(documents)
    z=normalize(TruncatedSVD(min(100,len(documents)-1),random_state=1701).fit_transform(x))
    cos=z[:len(new)]@z.T
    np.fill_diagonal(cos,0)
    new['lsa_review']=cos.max(1)>=.82
    new['canonical']=[sha(norm(t).encode()) for t in texts]
    new['family']=[next((a for a,b in LINKS.items() if u[:4] in b),u) for u in new.id]
    new['prior']=[key(u) in known or g in grp[len(new):] or c in set(prior.canonical) or f.startswith('historical') for u,g,c,f in zip(new.url,grp,new.canonical,new.family)]
    new['duplicate']=pd.Series(grp[:len(new)],index=new.index).duplicated()|new.duplicated('family')
    def reason(r):
        if not r.btc or r.lang!='en' or r.words<120 or r.title=='Press Releases':return 'screen-out'
        if r.id[:4] in ['f278','c6ea','52dd','0a9a','1945','f934','6d97','8288','50bf']:return 'mixed or contextual'
        if r.prior:return 'prior'
        if r.duplicate:return 'related'
        if r.permission=='review required' or r.agency=='FTC':return 'rights/context'
        if r.lsa_review:return 'semantic review'
        return 'candidate only'
    new['status']=new.apply(reason,axis=1)
    new.to_csv('results/oev/screen.csv',index=False)
    print('historical texts',len(oldtext),len(old),old.fuente_id.nunique())
    print(new.groupby('status').size())
    print(new[new.status=='candidate only'].id.str[:4].tolist())
if __name__=='__main__':screen(*map(Path,sys.argv[1:]))
