import numpy as np
import pytest
from sklearn.metrics import cohen_kappa_score
import krippendorff
from src.financial_corpus.d1_metrics import compare
from replication.verifier import balanced_score

def test_coefficients():
    a=np.arange(50)%5-1
    b=np.roll(a,1)
    b[::3]=a[::3]
    x,y=[np.tile(z[:,None],(1,5)) for z in (a,b)]
    r=compare(x,y,list(range(50)))
    assert r['M']==r['U'] and r['M']['ordinal']['stats']==r['C']['ordinal']['stats']
    assert r['M']['gate']['stats']['kappa']['value']==pytest.approx(cohen_kappa_score(a>=0,b>=0))
    assert r['M']['nominal']['stats']['alpha_nominal']['value']==pytest.approx(krippendorff.alpha(reliability_data=np.array([a,b])+1,level_of_measurement='nominal'))
    f=(a>=0)&(b>=0)
    z=r['M']['ordinal']['stats']
    assert z['n']['value']==f.sum()
    assert z['mae']['value']==pytest.approx(np.abs(a[f]-b[f]).mean())
    for w in ['linear','quadratic']:
        assert z['kappa_'+w]['value']==pytest.approx(cohen_kappa_score(a[f],b[f],labels=range(4),weights=w))
    assert z['alpha_ordinal']['value']==pytest.approx(krippendorff.alpha(reliability_data=np.array([a[f],b[f]]),level_of_measurement='ordinal'))
    assert len(r['disagreements'])==5*sum(a!=b)

def test_support():
    x=np.full((4,5),-1)
    r=compare(x,x,list('abcd'),reps=50)
    assert r['M']['gate']['stats']['AC1']['value']==1
    assert r['M']['ordinal']['stats']['mae']['value'] is None
    assert r['M']['nominal']['stats']['kappa']['ci95'] is None
    x[0]=0
    r=compare(x,x,list('abcd'),['a','a','b','b'],reps=100)
    assert r['clusters']==2 and r['M']['ordinal']['stats']['mae']['ci95'] is None
    with pytest.raises(ValueError):compare(x,x,list('aabc'))
    with pytest.raises(ValueError):compare(x,x+5,list('abcd'))

def test_chance():
    x=np.repeat(np.arange(4),5).reshape(4,5)
    y=np.roll(x,1,axis=0)
    r=compare(x,y,list('abcd'),reps=100)
    # Uniform margins, quadratic observed agreement 2/3 and chance 13/18.
    assert r['M']['ordinal']['stats']['AC2']['value']==pytest.approx(-.2)
    x[:2]=-1
    y=x.copy()
    y[[0,2]]=x[[2,0]]
    assert compare(x,y,list('abcd'),reps=30)['M']['gate']['stats']['AC1']['value']==pytest.approx(0)

def test_score():
    y=np.array([['NE']*5,['0']*5])
    ok=np.ones_like(y,bool)
    assert balanced_score(y,y,ok,ok)[0]==1
    assert balanced_score(y,y,ok,~ok)[0]==.5
    ok[0,0]=False
    assert balanced_score(y,y,ok,ok)[0]==pytest.approx(.9)
    with pytest.raises(ValueError):balanced_score(y[:1],y[:1],ok[:1],ok[:1])

def test_reserve():
    from src.financial_corpus.d1_benchmark import preflight, future_panels
    assert preflight()['candidates']==10
    def row(i):return dict.fromkeys(('version','story','canonical','event','date'),str(i))
    future_panels([row(1)],[row(2)],[row(3)])
    with pytest.raises(ValueError):future_panels([row(1)],[row(2)],[dict(row(3),event='1')])
    with pytest.raises(ValueError):future_panels([row(1)],[row(3)],[row(2)])

def test_blind_intake(tmp_path):
    from src.financial_corpus.d1_lock import seal,recover,intake,resume,permutation
    from src.financial_corpus.d1_metrics import after_close
    import secrets
    v=tmp_path/'vault'
    k=tmp_path/'keys'
    v.mkdir()
    k.mkdir()
    key=secrets.token_bytes(32)
    (k/'B.key').write_bytes(key)
    packet=[dict(id='D1-B-001',day='2020-01-01',sentences={'S001':'Un ejemplo.'})]
    seal(key,v/'B.enc',packet)
    msg='D1-B-001 - 01 ENE 2020\n'+'\n'.join(d+' = NE | S___ | Justificación: Sin dato.' for d in 'MCLRU')
    with pytest.raises(ValueError):after_close(v,k)
    with pytest.raises(ValueError):intake(v,k,'B',msg.replace('001','002'),'test')
    with pytest.raises(ValueError):intake(v,k,'B',msg.replace('Sin dato.', 'S001: "Cita incorrecta"'),'test')
    assert intake(v,k,'B',msg,'synthetic')==(1,None)
    with pytest.raises(ValueError):intake(v,k,'B',msg,'test')
    path=v/'B-000001.enc'
    assert recover(key,path)['original']==msg
    from cryptography.exceptions import InvalidTag
    path.write_bytes(path.read_bytes()[:-1])
    with pytest.raises(InvalidTag):resume(v,key,'B',packet)
    assert permutation('abcd','123')==permutation('dcba','123')
