import pandas as pd
import pytest
from src.baselines.retrospective import tables
from src.baselines.closeout import analyze,panel

def sample():
    return pd.DataFrame([dict(model=m,arm=a,reading='synthetic',doc=f'D1-{i:03}',dim=d,
        truth=-1 if d=='L' else (i%2)*2-1,pred=-1,valid=True,review=False,
        supported=True,literal=True,reason_valid=True)
        for i in range(1,51) for m in ['B1','B2','B3'] for a in ['V4-B1','V4-B2'] for d in 'MCLRU'])

def test_undefined():
    t=sample()
    a,b=tables(t)
    assert a.scheduled.sum()==1230 and a.ordinal_pairs.sum()==0
    assert a.mae.isna().all() and a.zero_recall.isna().all()
    assert b.comparable.sum()==410 and b.all_wrong.sum()==b.same_wrong.sum()
    z=analyze(panel(t,'CLEAN'),exchangeable=True)
    assert len(z)==9 and z.delta.isna().all() and z.holm.isna().all() and z.invalid.eq(10000).all()

def test_failure_modes():
    f=sample()
    f.loc[0,'pred']=3
    f['supported']=f.supported.astype(object)
    f.loc[0,'supported']=None
    f.loc[1,'valid']=False
    a,b=tables(f,'FULL')
    assert a.distance_2.sum()==1 and a.support_pending.sum()==1 and a.invalid.sum()==1
    assert b.incomplete.sum()==1 and a.loc[a.support_pending.eq(1),'supported_exact'].isna().all()
    f.loc[0,'pred']=None
    with pytest.raises(ValueError):tables(f,'FULL')
    with pytest.raises(ValueError):tables(sample(),'TEMPORAL')

