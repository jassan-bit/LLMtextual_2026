from src.oev.core import *
from src.oev.bench import compare,diagnostic,holm
from src.oev.synthetic import smoke
from replication.verifier import balanced_score
import pytest

def test_integration():assert smoke(1701)['dimensions']==5

@pytest.mark.parametrize('t',[.2,1.,10.])
def test_order(t):
    x=np.random.default_rng(1).random((250,4))
    q,Q,m=pool(x,x,T=t,penalty=.4)
    assert np.all(np.diff(q)<=0) and np.all(np.diff(Q)<=0) and np.isclose(m.sum(),1)
    assert np.allclose(pool(np.repeat(x,2,axis=0),np.repeat(x,2,axis=0),t,.4)[1],Q)
    assert (q<=pool(x,x,t,0)[0]).all()

def test_guard():
    doc=segment('Synthetic example.\nNo financial data.')
    assert not cite(doc,dict(ids=['S002'],quotes=['example']))
    assert not cite(doc,dict(ids=['S001'],quotes=['']))
    assert decide(doc,[],None)['status']=='invalid'
    assert decide(doc,[],None,reason='Explicit missing information')['status']=='NE'
    with pytest.raises(ValueError):segment(' ')
    with pytest.raises(ValueError):temperature([[.1]*4],[-1])
    with pytest.raises(ValueError):pool([[1]*4],[[0]*4],T=0)

def test_boundary():
    r=dict(ids=['S001'],quotes=['text'],grade=0,dimension='U',embedding=[0],contradiction=[0]*4)
    w=(np.zeros((11,1)),np.zeros((2,4)))
    assert decide(segment('text'),[r],w)['status']=='review'
    assert decide(segment('text'),[r],w,margin=0)['grade']==0
    assert decide(segment('other'),[r],w)['status']=='invalid'

def test_against_reference():
    y=np.array([['NE']*5,['0']*5]*8);v=np.ones(y.shape,bool)
    ms={f'M{i}':(y,v,v) for i in range(1,11)}
    ms['M2']=(y,v,~v)
    rows=compare(y,ms,np.arange(16)//2,reps=500)
    assert len(rows)==45
    assert rows[0]['delta_S']==balanced_score(y,*ms['M1'])[0]-balanced_score(y,*ms['M2'])[0]
    assert rows[0]['ci95']==[.5,.5] and rows[0]['holm']>=rows[0]['p']
    assert np.allclose(holm([.01,.03,.9]),[.03,.06,.9])
    assert compare(y,ms,list(range(16)),reps=1000,block=1)[0]['delta_S']==.5
    with pytest.raises(ValueError):compare(y,{},range(16))
    v[0]=False
    assert compare(y[:2],{i:tuple(x[:2] for x in m) for i,m in ms.items()},[1,2],reps=100)[0]['ci95'] is None

def test_diagnostics():
    y=['NE','0','1','2','3']
    d=diagnostic(y,y,np.eye(5),[True]*5,[True]*5,[False]*5,[1.],.002)
    assert d['mae']==d['ece']==d['brier']==0
    assert d['kappa']==d['macro_F1']==d['balanced_accuracy']==1
    d=diagnostic(['NE'],['review'],None,[False],[False],[False],[],0)
    assert d['mae'] is None and d['coverage']==0 and d['fidelity'] is None

def test_exposure_and_translation():
    from src.oev.eligibility import confirm
    def r(i):
        x=dict.fromkeys(['translation_family','semantic_family','story','canonical','event','version'],str(i))
        x.update(dict.fromkeys(['full_text','permission_checked','original_verified','linked_btc','event_reviewed','representative'],True))
        return dict(x,date=f'2020-01-0{i}',previous_exposure=False,inclusion_probability=1.)
    assert confirm([r(1)],[r(2)],[r(3)])==(1,1)
    for change in [dict(previous_exposure=True),dict(translation_family='1'),dict(semantic_family='2'),dict(date='2018-01-02'),dict(event='2')]:
        with pytest.raises(ValueError):confirm([r(1)],[r(2)],[dict(r(3),**change)])

def test_manifest():
    from pathlib import Path
    import json,csv
    d=json.loads(Path('protocol/oev/models.json').read_text())
    ref={x['id']:x for x in csv.DictReader(open('protocol/tokenizers.csv'))}
    assert len(d)==10
    for x in d:
        a=ref[x['candidate']]
        assert x['revision']==x['tree_ref']==a['revision']
        assert len(x['tokenizer_git_oid'])==40 and len(x['template_sha256'])==64
        assert int(a['parametros'])==x['parameters']
        if not x['gated']:
            assert x['tokenizer_sha256']==a['sha256_json']
            assert x['context_config']==x['context_registry']
