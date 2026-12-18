"""Control exploratorio posterior a la inspección del vocabulario. Mismos argumentos que lexico_mc.py."""
import sys,re
from pathlib import Path
import pandas as pd
import numpy as np
from m0_m1_mc import panel,fit_cav,loss,gain,ci,checked
sys.path.insert(0,str(Path('gdelt').resolve()))
from cruce_mediacloud import mc
z=panel(sys.argv[4])
lex=checked(sys.argv[5],'98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880')
words=set(lex.term)-{'price'}
m=mc[mc.target.dt.tz_localize(None).isin(z.index)].copy()
tokens=m.title.map(lambda x:re.findall('[a-z]+',x.lower()))
m['D']=tokens.map(lambda t:1000*sum(w in words for w in t)/len(t))
z['D']=m.groupby(m.target.dt.tz_localize(None)).D.mean().reindex(z.index,fill_value=0)
print('sin price',sum(m.D>0))
test=z.index.year==2025
y=z.y.to_numpy()
rows=[]
for p in [.05,.01]:
    losses=[]
    for cols in [['logn'],['logn','D']]:
        pred=np.full(len(z),np.nan)
        for month in range(1,13):
            ids=np.flatnonzero(test & (z.index.month==month))
            n=ids[0]
            stop=ids[-1]+1
            q,_,_=fit_cav(y[:n],z.lag.to_numpy()[:stop],z[cols].to_numpy()[:stop],n,p)
            pred[ids]=q[ids]
        assert np.isfinite(pred[test]).all()
        losses.append(loss(y[test],pred[test],p))
    rows.append([p,sum(m.D>0),losses[1].mean(),gain(*losses),*ci(*losses,14)])
pd.DataFrame(rows,columns=['alfa','con_senal','QL','ganancia','inferior','superior']).to_csv('sin_price.csv',index=False)
