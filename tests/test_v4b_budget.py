import time
import pytest
from src.v4b_budget import Budget

def test_fresh():
    b=Budget(13.1,50,time.time()-1,0)
    assert 34.5<b.projected<34.6
    assert b.record({'seconds':3600})['reference_units']==13.1

@pytest.mark.parametrize('rate,balance,prior',[(16,50,0),(13.1,30,0),(13.1,50,7)])
def test_refuse(rate,balance,prior):
    with pytest.raises(PermissionError):Budget(rate,balance,time.time(),prior)

def test_reserve():
    with pytest.raises(PermissionError):Budget(13,50,time.time(),39.9,1)
