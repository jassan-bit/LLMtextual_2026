"""Reduce the private extraction ledger to non-identifying summaries."""
from .power import OUT
import pandas as pd
import numpy as np
def summarize(d):
    d.assign(year=d.day.str[:4]).groupby(['collection','year']).agg(retrieved=('day','size'),full=('full','sum'),screen=('screen','sum'),representatives=('representative','sum')).to_csv(OUT/'calendar.csv')
    d[d.screen].groupby('cluster').size().value_counts().sort_index().rename_axis('size').rename('groups').to_csv(OUT/'sizes.csv')
    x=d[d.representative].copy()
    perdoc=np.ceil(1.5*x.words)
    x['w']=np.maximum(1,np.ceil((perdoc-128)/1920))
    x['input']=perdoc+128*(x.w-1)+1024*x.w
    x['minutes']=x.words/160+10
    profile=x.groupby('collection')[['words','w','input','minutes']].mean()
    profile.loc['mixed']=x[['words','w','input','minutes']].mean()
    profile.to_csv(OUT/'length.csv')
