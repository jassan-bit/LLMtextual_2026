import pandas as pd
import numpy as np
import pytest
from agregar import panel_m2
def datos():
    t=pd.DataFrame({'id':[1,2],'indexed_date':['2024-12-31T23:29:59Z','2024-12-31T18:00:00-05:00'],'publish_date':['2024-12-31']*2})
    p=pd.DataFrame([(i,d,0.,np.log(3) if i==1 else 0.,True) for i in [1,2] for d in 'MCLRU'],columns=['id','dimension','zA','zB','valido'])
    return t,p,pd.Series([2,0],index=pd.date_range('2025-01-01',periods=2))
def test_media():
    t,p,n=datos()
    r=panel_m2(t,p.sample(frac=1,random_state=9),n)
    assert np.allclose(r.Q,[.625,0]) and list(r.sin_titulares)==[False,True]
@pytest.mark.parametrize('caso',['ausente','duplicado','error','na','limite','zona','dia','n','id','dimension'])
def test_parada(caso):
    t,p,n=datos()
    if caso=='ausente':p=p.iloc[1:]
    if caso=='duplicado':p.loc[0,'dimension']='C'
    if caso=='error':p.loc[0,'valido']=False
    if caso=='na':p.loc[0,'zB']=np.nan
    if caso=='limite':t.loc[0,'indexed_date']='2024-12-31T23:30:00Z'
    if caso=='zona':t.loc[0,'indexed_date']='2024-12-31T22:00:00'
    if caso=='dia':t.loc[0,'publish_date']='2024-12-30'
    if caso=='n':n.iloc[0]=1
    if caso=='id':t.loc[0,'id']=2
    if caso=='dimension':p.loc[0,'dimension']='X'
    with pytest.raises(ValueError):panel_m2(t,p,n)
