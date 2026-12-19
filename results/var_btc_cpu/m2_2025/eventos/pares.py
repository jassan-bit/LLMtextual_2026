"""Selección léxica sin usar embeddings ni retornos."""
import json,re,html,unicodedata
from pathlib import Path
from itertools import combinations
import numpy as np,pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
out=Path('eventos')
def tokens(t):
    s=unicodedata.normalize('NFKD',html.unescape(t)).lower().replace(',','')
    stop=set('bitcoin bitcoins btc xbt crypto cryptocurrency cryptocurrencies price prices market markets news yahoo finance usd says analyst analysts new could may just next now will can after before with from this that what than why how amid here into over under more about above below first time high low hits falls drops rises surges back again still near'.split())
    return [x for x in re.findall(r'[a-z]{3,}|\d+(?:\.\d+)?[kmb]?',s) if x not in stop]
def select():
    d=pd.DataFrame(json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text()))
    d['year']=(pd.to_datetime(d.publish_date)+pd.Timedelta(days=1)).dt.year
    d['s']=d.media_name.str.split('.').str[0]
    words=d.title.map(tokens)
    v=TfidfVectorizer(analyzer=tokens).fit(d.title[d.year==2024]).transform(d.title)
    rows=[]
    for (y,date),g in d[d.year>2024].groupby(['year','publish_date']):
        for a,b in combinations(sorted(g.s.unique()),2):
            l=g.index[g.s==a].values;r=g.index[g.s==b].values
            z=(v[l]@v[r].T).toarray()
            for h,k in enumerate(z.argmax(1)):
                if z[h,k]<.32 or z[:,k].argmax()!=h:continue
                p,q=l[h],r[k]
                if len(set(words[p])&set(words[q]))<2:continue
                rows.append((y,date,a,b,p,q,z[h,k]))
    return d,pd.DataFrame(rows,columns='year date a b p q lex'.split())
