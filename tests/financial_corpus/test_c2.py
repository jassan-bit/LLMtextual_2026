import pytest
from src.financial_corpus.stats import *
from src.financial_corpus.power import simulate
def test_near():
    a=groups(['red apple orchard','red apple orchard','green forest tree'])
    assert a[0]==a[1]!=a[2]
def test_score():
    x,h=statistics([[-1,1,1,1,1]])
    assert h['coverage']==.8 and x[1].sum()==0
    with pytest.raises(ValueError):statistics([[None]*5])
def test_gate():
    x=pd.DataFrame([[True]*8],columns='body permission btc date source version primary relevant'.split())
    assert check_eligibility(x).all()
    for c in x:assert not check_eligibility(x.assign(**{c:False})).any()
def test_selection():
    x=pd.DataFrame(dict(ok=True,stratum=['R']*20,event=range(20),canonical=range(20)))
    assert len(select(x))==8 and select(x).equals(select(x))
    with pytest.raises(AssertionError):select(x.assign(event=1))
def test_power():
    x=simulate([0]*5,.05,.2,reps=10)
    assert not x.defined.any() and x.conditional.isna().all()
def test_integration(tmp_path):
    x=pd.DataFrame(dict(ok=[True],stratum=['M'],event=['e'],canonical=['a'],document_id=['h'],titular=['demo'],texto_entregado=['One. Two.'],dia_publicacion_reportado=['2020-01-01']))
    folder=tmp_path/'pilot';make_packet(x,folder)
    key=(folder/'A.key').read_bytes();docs=recover(key,folder/'A.enc')
    assert docs[0]['id']=='D1-008'
    save_answer(folder,key,'A',docs[0],{j:[-1,[],'fixture'] for j in DIM})
    assert resume(folder,key,'A',docs)==(1,None)
