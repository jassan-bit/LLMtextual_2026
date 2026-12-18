"""Aggregate diagnostic tables only. Supply an already closed E2 panel.
No decision text, prompt modification, model loading, training or imputation.
"""
import numpy as np
import pandas as pd
from .errors import flags
from .closeout import panel
from src.e2.stats import ratio

def tables(full,view='CLEAN',*,availability_confirmed=False):
    a=flags(panel(full,view,availability_confirmed=availability_confirmed))
    if a.valid.isna().any() or (a.valid & ~a.review & a.pred.isna()).any():
        raise ValueError('mark missing output as invalid')
    a['usable']=a.valid & ~a.review & a.pred.notna()
    a['right']=a.usable & a.pred.eq(a.truth)
    a['miss']=~a.right
    rows=[]
    for (model,arm,d),t in a.groupby(['model','arm','dim']):
        y=t.truth
        p=t.pred.where(t.usable)
        n=int(y.ge(0).sum());ne=len(y)-n
        z=(p-y)[p.ge(0)&y.ge(0)]
        called=int(p.ge(0).sum())
        cited=t.loc[p.ge(0)]
        reviewed=cited[['literal','supported']].notna().all(axis=1)
        verified=(reviewed & cited.literal.eq(True) & cited.supported.eq(True))
        rows.append(dict(panel=view,model=model,arm=arm,dim=d,scheduled=len(t),
            invalid=int((~t.valid).sum()),review=int(t.review.sum()),usable=int(t.usable.sum()),
            exact=ratio(t.right.sum(),len(t)),always_NE=ratio(ne,len(t)),
            ne=ne,numeric=n,normal=int(y.eq(0).sum()),numeric_predictions=called,
            false_alarm=int((y.eq(-1)&p.ge(0)).sum()),omission=int((y.ge(0)&p.eq(-1)).sum()),
            ne_recall=ratio((y.eq(-1)&p.eq(-1)).sum(),ne),
            num_recall=ratio((y.ge(0)&p.ge(0)).sum(),n),
            zero_recall=ratio((y.eq(0)&p.eq(0)).sum(),y.eq(0).sum()),
            ordinal_pairs=len(z),mae=z.abs().mean(),rmse=np.sqrt((z*z).mean()),bias=z.mean(),
            over=int(z.gt(0).sum()),under=int(z.lt(0).sum()),
            **{f'distance_{i}':int(z.abs().eq(i).sum()) for i in range(4)},
            support_pending=int((~reviewed).sum()),confirmed=int(verified.sum()),
            supported_exact=ratio((verified & cited.right).sum(),n) if reviewed.all() else None))
    keys=['reading','arm','doc','dim']
    def pivot(k):
        return a.pivot(index=keys,columns='model',values=k)[['B1','B2','B3']]
    usable=pivot('usable').all(axis=1)
    wrong=pivot('miss')
    shared=pd.DataFrame({'comparable':usable,'incomplete':~usable,
        'all_wrong':usable & wrong.all(axis=1),
        'same_wrong':usable & wrong.all(axis=1) & pivot('pred').nunique(axis=1).eq(1),
        **{m+'_only':usable & wrong[m] & wrong.sum(axis=1).eq(1) for m in wrong}})
    return pd.DataFrame(rows),shared.groupby(level=['arm','dim']).sum().reset_index()
