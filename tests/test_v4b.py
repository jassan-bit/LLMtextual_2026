import jsonschema
import pytest
from src.v4b import *
from src.v4b_stats import matrix,metrics,paired,holm,historical,evaluate
from src.v4b_session import run
from src import v4b_custody as vault
from src.structured_audit import schedule

@pytest.mark.parametrize('arm',ARMS)
def test_stream(arm):
    s,raw=synthetic(arm)
    schema=json.loads((DIR/(arm+'.schema.json')).read_text())
    jsonschema.validate(json.loads(raw),schema)
    assert [r['grade'] for r in verify(raw,s,arm)['verified']]==list(CODES)
    assert 'Use integers' in prompt(s,arm)
    wire=Wire(s,arm)
    for i in raw.encode():
        wire=wire.feed(bytes([i]))
        assert wire
    assert wire.action=='complete'
    for bad in ['"-1"','-2','-0','-1.0','4','null','true','"NE"']:
        with pytest.raises(ValueError): verify(raw.replace('-1',bad),s,arm)
    for item in [raw[:-1],raw.replace('S001','S999'),raw.replace('"Party"','""')]:
        with pytest.raises(ValueError): verify(item,s,arm)
    if arm==ARMS[1]:
        with pytest.raises(ValueError): verify(raw.replace('0,-1','1,-1'),s,arm)

def test_mask():
    assert mask(-1)==(0,None) and mask(0)==(1,0)
    for g in [True,False,1.,None,'0',4,-2]:
        with pytest.raises(ValueError):mask(g)

def test_copy():
    a=dict(answers={'a':dict(checked=True,source_reviewed=True,grade='NE',episodes=[],reason='text')})
    assert recode(recode(a),True)==a and a['answers']['a']['grade']=='NE'
    a['answers']['a']['checked']=False
    with pytest.raises(ValueError):recode(a)

def test_metric():
    out=metrics(matrix([-1,0,1,2,3],[0,None,-1,1,3]))
    assert out['pairs']==2 and out['mae']==.5 and out['invalid']==1
    assert out['under']==.5 and out['over']==0
    assert metrics(matrix([-1,1],[-1,-1]))['mae'] is None
    assert metrics(matrix(list(CODES),list(CODES)))['weighted_kappa']==1
    assert len(historical())==156

def test_bootstrap():
    a=[[-1]*5]*17
    b=[[1]*5]*17
    assert paired(a,b,a,1)['ci95']==[1.,1.]
    assert paired(a,b,a,2)['p'] is None
    assert paired(a,b,a,3)['delta']==-1
    assert paired(b,b,b,4)['support']==85
    assert holm([{'p':.03},{'p':None}])[0]['holm']==.06

def test_no_launch():
    with pytest.raises(PermissionError):run(None,None,None,None,execute=True)
    assert len(vault.MEMBERS)==350
    key=vault.synthetic_key()
    cipher=vault.seal(key,'path',vault.example())
    assert vault.unseal(key,'path',cipher)==vault.example()
    with pytest.raises(Exception): vault.unseal(key,'other',cipher)

def test_recovery():
    class Store:
        folder='synthetic'
        items={}
        def inventory(self):return {k:vault.slot_id(k) for k in self.items}
        def allocate(self,n):return [vault.slot_id(k) for k in vault.MEMBERS]
        def create(self,k,f,v):
            assert k not in self.items
            self.items[k]=vault.seal(vault.synthetic_key(),k,v)
        def get(self,k,f):return vault.unseal(vault.synthetic_key(),k,self.items[k])
    store=Store()
    pin=vault.initialize(store)['registry']
    keys=list(range(174))
    for j in range(2):
        log=vault.Journal(store,pin)
        log.bind(dict(keys=keys))
        for i in keys:
            assert log.once(i,i,(lambda:dict(stop='EOS')) if not j else None)==dict(stop='EOS')
    assert len(store.items)==350

def test_full_synthetic():
    from itertools import product
    windows=schedule()[1]
    panel={}
    rows=[]
    for m,a in product(['B1','B2','B3'],ARMS):
        source,raw=synthetic(a)
        for d,w,span in windows:
            k=dict(model=m,arm=a,doc=d,window=w,span=span)
            rows.append((k,dict(**verify(raw,source,a),complete=True,syntax=True,schema=True,stop='EOS',seconds=1,output_tokens=100)))
        for r in 'AB':panel[m,r]={'reference':[list(CODES)]*17,'V3.1':[[1]*5]*17}
    scores,perf,cm,stats=evaluate(rows,panel)
    assert scores.penalized_accuracy.min()==1 and perf.valid_documents.sum()==102
    assert len(stats)==96 and len(cm)==360
    with pytest.raises(ValueError):evaluate(rows[:-1],panel)

@pytest.mark.parametrize('mid',['B1','B2','B3'])
def test_synthetic_byte_vocab(mid):
    from test_structured_transformers import artificial_tokenizer
    from src.structured_v2 import Vocabulary
    vocab=Vocabulary(artificial_tokenizer(mid),mid)
    for arm in ARMS:
        s,raw=synthetic(arm)
        state=Wire(s,arm)
        table={piece:i for i,piece in vocab.pieces.items()}
        ids=[table[bytes([x])] for x in raw.encode()]
        assert vocab.native(ids)==raw
        for token in ids:
            state=state.feed(vocab.pieces[token])
        assert state.action=='complete'
