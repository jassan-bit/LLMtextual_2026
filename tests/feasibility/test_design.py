import numpy as np
import pandas as pd
import pytest
from src.feasibility.power import panel,strata,sim,OUT
from src.feasibility.budget import ceiling,workload
from src.feasibility.stress import synth,assess,ordinal,stable_fit
from src.feasibility.extract import canon
def test_score():
    den=np.array([[2]*5+[8]*5])
    hits=np.broadcast_to(np.array([2]*5+[0]*5),(1,10,10))
    s,_,ok=panel([(1,den,hits)])
    assert ok[0] and np.allclose(s,.5)
    den[0,0]=0
    assert not panel([(1,den,hits)])[2][0]
def test_allocation():
    p,h,l,f=strata(True)
    assert np.allclose(p,.2*h+.8*l) and .2<f<1
def test_support():
    assert ceiling(2,.5,1)==pytest.approx(.25)
    assert ceiling(300)==pytest.approx(.09407953)
def test_budget():
    assert [workload(100,x) for x in 'ABCD']==[1000,531,1000,1000]
def test_ne_and_review():
    q=np.array([[.2,.1,0,0],[.9,.9,.9,.9],[.51,.4,.2,.1]])
    r=assess(np.array([-1,1,0]),q,np.zeros(3,bool),.1)
    assert r['ordinal_n']==1 and r['ordinal_mae']==2 and r['exact']==1/3
@pytest.mark.parametrize('kind',['CORAL','CLM-logit','CLM-probit','CORN','OEV'])
def test_no_unseen_grade(kind):
    with pytest.raises(ValueError,match='missing grade'):
        x=np.ones((4,4));y=np.arange(-1,3)
        if kind.startswith('C') and kind!='CORN':ordinal(x,y,kind)
        else:stable_fit(x,y,123)
def test_noise():
    a=synth(np.random.default_rng(5),300,'extraction')
    b=synth(np.random.default_rng(5),300,'extraction')
    assert all(np.array_equal(i,j) for i,j in zip(a,b)) and a[-1].any()
def test_records():
    r=pd.read_csv(OUT/'stress.csv')
    assert r.monotone.all() and len(r)==130
    assert np.allclose(r.coverage+r.invalid+r.review,1)
def test_unicode():
    assert canon('ＢＴＣ   USD')==canon('btc USD')
