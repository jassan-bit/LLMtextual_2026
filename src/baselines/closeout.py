"""Post-adjudication only. Call on private frames after references and predictions close."""
from pathlib import Path
import numpy as np
import pandas as pd
from src.baselines.errors import flags
from src.baselines.evaluation import scored_frame
from src.e2 import stats

def panel(full,name,*,availability_confirmed=False):
    """Always slice from a single complete model run. Keep invalid rows."""
    if name=='TEMPORAL' and not availability_confirmed:
        raise ValueError('as-of evidence required')
    registry=pd.read_csv('results/e21/membership.csv')
    ids=registry.loc[registry.panel=='FULL','doc']
    selected=registry[registry.panel==name].rename(columns={'cluster':'family'})
    if not len(selected):raise ValueError('unknown panel')
    if full.reading.nunique()!=1:raise ValueError('one reading')
    expected=pd.MultiIndex.from_product([['B1','B2','B3'],['V4-B1','V4-B2'],ids,list('MCLRU')])
    index=pd.MultiIndex.from_frame(full[['model','arm','doc','dim']])
    if len(index)!=1500 or not index.is_unique or len(expected.difference(index)):raise ValueError('incomplete grid')
    out=full.drop(columns=['source','family','day','panel'],errors='ignore').merge(selected,on='doc',validate='many_to_one')
    flags(out)
    out['first_day']=out.groupby('family').day.transform('min')
    return out.sort_values(['first_day','family','doc','dim','model','arm']).reset_index(drop=True)

def analyze(data,*,block=1,exchangeable=False):
    """Nine positions retained. No sign-swap p for the ideal constant in H1."""
    if data.panel.nunique()!=1 or data.reading.nunique()!=1:raise ValueError('one panel and reading')
    flags(data)
    out=[]
    for model in ['B1','B2','B3']:
        arms=[data[(data.model==model)&(data.arm==arm)].copy() for arm in ['V4-B2','V4-B1']]
        x,y=arms
        if not len(x) or not x[['doc','dim','family','truth']].reset_index(drop=True).equals(y[['doc','dim','family','truth']].reset_index(drop=True)):
            raise ValueError('unaligned pair')
        for a in arms:
            for k in ['supported','literal','reason_valid']:
                if not a[k].dropna().map(lambda v:isinstance(v,(bool,np.bool_))).all():
                    raise ValueError('invalid adjudication')
        # Detection uses technical validity. Reason and citation checks enter S.
        d1,d2=[stats.detection_counts(a.assign(valid=a.valid & ~a.review)) for a in arms]
        u,v=[stats.counts(scored_frame(a)) for a in arms]
        if data.panel.iloc[0]=='ROBUST':
            # Equal total mass per family, retaining each document's five dimensions.
            size=u[:,1,:].sum(1)[:,None,None]/5
            d1,d2,u,v=[a/size for a in (d1,d2,u,v)]
        ideal=u.copy()
        ideal[:,0,:5]=ideal[:,1,:5];ideal[:,0,5:]=0
        for h,(a,b) in enumerate([(u,ideal),(d1,d2),(u[:,:,5:],v[:,:,5:])],1):
            res=stats.compare(a,b,True,block=block,B=10000,seed=1701)
            if h==1 or not exchangeable or res['invalid'] or not np.isfinite(res['delta']):res['swap_p']=None
            out.append(dict(model=model,h=h,groups=len(a),block=block,left=stats.score(a.sum(0)),
                            right=stats.score(b.sum(0)),**res))
    corrected=stats.holm([r['swap_p'] for r in out])
    for row,q in zip(out,corrected,strict=True):row['holm']=q
    return pd.DataFrame(out)
