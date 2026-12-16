import pytest
from src.reference_expansion.reader import *
def test_registry(tmp_path):
    doc={'id':'d','sentences':{'S001':'fixture'}}
    ans={k:[1,['S001'],'fixture'] for k in DIM}
    key=os.urandom(32)
    p=save_answer(tmp_path,key,'A',doc,ans)
    save_answer(tmp_path,key,'A',doc,ans)
    assert resume(tmp_path,key,'A',[doc])==(1,None)
    with pytest.raises(FileExistsError):seal(key,p,doc)
    with pytest.raises(Exception):recover(os.urandom(32),p)
    with pytest.raises(ValueError):validate(dict(ans,M=[1,['S100'],'x']),doc['sentences'])
def test_audit():
    x=pd.DataFrame({'id_version':['a','b'],'stratum':['x','x'],'texto_entregado':['foo bar baz']*2})
    assert sample(x,{'x':1}).pi.iloc[0]==.5
    assert len(set(families(x)))==1
def test_holdout():
    x=pd.DataFrame({k:['a','b'] for k in ['id_version','id_noticia','canonical','cluster','event','arm','date']})
    guard(x)
    with pytest.raises(ValueError):guard(x.assign(event='shared'))
def test_statistics():
    x=pd.DataFrame(dict(doc=[1]*5+[2]*5,dim=DIM*2,A=[-1,0,1,2,3]*2,B=[-1,0,1,2,3]*2,family=[1]*5+[2]*5))
    r=list(report(x,3))
    assert len(r)==6 and r[0][1]['ordinal_n']==8 and r[0][1]['agreement']==1
def test_history():
    assert read(SPL/'validation.csv').shape[0]==17
    assert not set(read(SPL/'calibration.csv').id_noticia)&set(read(SPL/'validation.csv').id_noticia)
def test_freeze(tmp_path):
    x=pd.DataFrame({k:list('abcd') for k in ['id_version','id_noticia','event','cluster','canonical']})
    x=x.assign(date=['2024-01-01','2024-02-01','2025-01-01','2026-01-01'],arm=['D0','D1','D2','D3'],reviewed=True,stratum='X')
    q={'D2':{'X':1},'D3':{'X':1}}
    key=os.urandom(32)
    assert len(freeze_design(x,q,tmp_path,key))==64
    with pytest.raises(FileExistsError):freeze_design(x,q,tmp_path,key)
