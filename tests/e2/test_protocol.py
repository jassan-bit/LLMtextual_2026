import numpy as np,pandas as pd,pytest,json,nbformat
from src.e2 import stats as s
from src.e2.controls import controls
from src.e2.session import gate,once,aggregate,read_bundle,Vault
from src.e2.budget import split
from src.e2.sim import simulate
from src.e2.panel import comparisons
from src.e2 import OUT
def panel():
    return pd.DataFrame([dict(doc=i,dim=d,family=i,truth=i%2-1,pred=i%2-1,supported=True,valid=True) for i in range(12) for d in 'MCLRU'])
def test_scores():
    t=panel();a=s.counts(t);assert s.score(a.sum(0))==1
    t.pred=-1
    assert s.score(s.counts(t).sum(0))==.5
def test_boot():
    a=s.counts(panel())
    assert s.compare(a,a,True,2)['ci']==[0.,0.]
    assert s.compare(a,a,False,2)['swap_p'] is None
    assert s.compare(a[:2],a[:2],True)['ci'] is None
def test_alignment():
    a=s.counts(panel())
    with pytest.raises(ValueError):s.compare(a,a[::-1],True)
def test_missing():
    with pytest.raises(ValueError):s.counts(panel().iloc[:-1])
def test_ne():
    a=s.describe([-1,0,2,3],[0,-1,1,None])
    assert a['pairs']==1 and a['mae']==1 and a['invalid']==1
    assert s.describe([-1],[-1])['mae'] is None
def test_holm():
    assert np.allclose(s.holm([.01,.025,.1]),[.03,.05,.1])
    assert s.holm([None,.01])==[None,.02]
def test_matching():
    assert s.mcnemar([1,0],[1,0])==1
    assert s.independent_proportions(1,2,2,4)==(0,1)
    assert s.gap(0,.5)==(-.5,None)
    assert s.standardize({'a':.2},{'b':1}) is None
def test_quote():
    x=s.fidelity({'S001':'BTC'},{'sentence_ids':['S001'],'quotes':['BTC']},['S001'],None)
    assert x['literal'] and x['unsupported'] is None
def test_control():
    a=controls(['unrelated'],'C')
    assert a['ordinal'] is None and a['lexical'][0]==-1
    b=controls(['BTC reserve'],'L',['word '+k for k in 'alpha beta gamma delta omega'.split()],list(range(-1,4)))
    assert b['ordinal'] is not None
def test_no_launch():
    with pytest.raises(PermissionError):gate('B')
    with pytest.raises(ValueError):read_bundle(b'{}')
def test_guard():
    class Fake(dict):
        read=dict.get
        def create(self,k,v):
            assert k not in self
            self[k]=v
    store=Fake();once(store,'s',1,lambda:4)
    assert once(store,'s',1,lambda:1/0)==4
    del store['s-result']
    with pytest.raises(RuntimeError):once(store,'s',1,lambda:1/0)
def test_merge():
    assert aggregate([dict(complete=False)])==[None]*5
    assert aggregate([dict(complete=True,schema=True,verified=[{'grade':i}]*5) for i in [-1,0,1]])==[1]*5
def test_spans():
    doc={'T000':'t',**{f'S{i:03}':'x' for i in range(1,8)}}
    assert list(split(doc,lambda src,arm:len(src),4))==[(1,3),(3,5),(5,7)]
def test_seal():
    import base64,hashlib
    class Mock:
        def put(self,url,json,**kw):
            self.body=json['content'];self.status_code=201;return self
        def get(self,url,**kw):self.status_code=200;return self
        def raise_for_status(self):pass
        def json(self):
            b=base64.b64decode(self.body)
            return {'content':self.body,'sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
    v=Vault('mock',bytes(32));v.http=Mock()
    v.create('slot',{'data':'artificial'})
    assert v.read('slot')['data']=='artificial'
    from cryptography.exceptions import InvalidTag
    with pytest.raises(InvalidTag):v.read('different')
def test_notebook():
    nb=nbformat.read('colab/E2_GENERALIZATION.ipynb',4);nbformat.validate(nb)
    scope={}
    for c in nb.cells:
        if c.cell_type=='code':exec(c.source,scope)
    assert not scope['EXECUTE'] and not scope['INSTALL']
def test_repro():
    assert simulate(50,False,.1,B=50,draws=19)==simulate(50,False,.1,B=50,draws=19)
def test_counts():
    assert pd.read_csv(OUT/'history.csv').attempts.sum()==522
    assert sorted(pd.read_csv(OUT/'budget.csv').calls.unique())==[177,354,531]
    assert pd.read_csv(OUT/'flags.csv',index_col=0).shape==(50,17)
def test_h1_h2_h3():
    a=panel();b=a.copy();b.pred=-1
    results=s.contrasts(a,b,block=2,B=10000)
    assert [r['delta'] for r in results]==[.5,.5,1.]
    with pytest.raises(ValueError):s.contrasts(a,b.iloc[::-1])
def test_control_missing():
    a=controls(['BTC reserve'],'C',['loan loss','debt due'],[-1,1])
    assert a['ordinal'] is None
def test_semantics():
    assert len(pd.read_csv('protocol/e2/semantic.csv'))==11
def test_groups():
    t=panel().assign(model='demo',arm='V4-B2',reading='demo',source='x',period='2024')
    assert len(list(s.summaries(t)))==13
def test_structure():
    assert not s.structural([dict(doc='demo',w=1,syntax=True,schema=False,complete=False,stop='limit')])['complete_documents']
