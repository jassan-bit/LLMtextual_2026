from src.baselines.errors import frequencies,flags
from src.baselines.closeout import panel,analyze
import pandas as pd
import numpy as np
import pytest

def mock():
    return pd.DataFrame([dict(model=m,arm=a,reading='artificial',doc=f'D1-{i:03}',dim=d,
        truth=(i%2)-1,pred=(i%2)-1,valid=True,review=False,supported=True,literal=True,reason_valid=True)
        for i in range(1,51) for m in ['B1','B2','B3'] for a in ['V4-B1','V4-B2'] for d in 'MCLRU'])

def test_panels():
    f=mock()
    assert [len(panel(f,x)) for x in ['FULL','CLEAN','DOMAIN','ROBUST']]==[1500,1230,1290,1500]
    with pytest.raises(ValueError):panel(f,'TEMPORAL')
    assert len(panel(f,'TEMPORAL',availability_confirmed=True))==300
    with pytest.raises(ValueError):panel(f.iloc[:-1],'FULL')
    with pytest.raises(ValueError):panel(pd.concat([f.iloc[1:],f.iloc[1:2]]),'FULL')

def test_errors():
    a=panel(mock(),'FULL')
    a=a[(a.model=='B1')&(a.arm=='V4-B1')].iloc[:5].copy()
    a['truth']=[-1,0,2,1,-1];a['pred']=[0,-1,1,3,None]
    z=flags(a)
    assert [z[c].sum() for c in ['E01','E02','E03','E09','E10']]==[1,1,2,1,1]
    assert z['unclassified'].sum()==1
    assert z['E09'].count()==2
    assert frequencies(a).query("code=='E12'").frequency.isna().all()
    a['E04']='false'
    with pytest.raises(ValueError):flags(a)

def test_h1_and_robust():
    for name in ['ROBUST','CLEAN']:
        v=panel(mock(),name)
        result=analyze(v,exchangeable=True)
        assert len(result)==9
        assert result.query('h==1').swap_p.isna().all()
        assert np.allclose(result.query('h==1').delta,.5)
        assert np.allclose(result.query('h!=1').delta,0)
    v['truth']=-1
    assert analyze(v).delta.isna().all()

def test_no_false_support():
    v=panel(mock(),'CLEAN')
    v['supported']=None
    with pytest.raises(ValueError):analyze(v)

def test_blind_manual_assessment():
    a=panel(mock(),'CLEAN')
    a=a[(a.model=='B1')&(a.arm=='V4-B1')].iloc[:5].copy()
    a['E12']=[True,False,None,None,None]
    summary=frequencies(a).query("code=='E12' and view=='all'").iloc[0]
    assert summary.assessed==2 and summary.hits==1 and summary.frequency==.5
