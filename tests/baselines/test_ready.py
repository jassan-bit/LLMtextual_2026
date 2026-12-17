"""No external requests. Simulated slots only."""
from pathlib import Path
from types import SimpleNamespace as NS
import sys,time,json
import pytest,numpy as np,pandas as pd
from src.e2 import session as s,stats
from src.baselines.evaluation import alternatives,diagnostic,scored_frame,paired_readings
from src.baselines.power import exact_grid
from src.e21.inference import power
from src.v4b import synthetic,verify

def test_score():
    a=pd.DataFrame([dict(doc=i,family=i,truth=i-1,pred=i-1,dim=d,review=False,valid=True,reason_valid=True,supported=True,literal=True)
                    for i in [0,1] for d in 'MCLRU'])
    assert stats.score(stats.counts(scored_frame(a)).sum(0))==1
    a.loc[0,'reason_valid']=False
    assert stats.score(stats.counts(scored_frame(a)).sum(0))==.9
    a.loc[5,'literal']=False
    assert stats.score(stats.counts(scored_frame(a)).sum(0))==.8
    a['supported']=a['supported'].astype(object)
    a.loc[5,'supported']=None
    with pytest.raises(ValueError):scored_frame(a)
def test_numeric():
    a=diagnostic([-1,0,1,3],[3,-1,1,3])
    assert a['qwk']==1 and a['numeric_exact']==pytest.approx(2/3)
    assert diagnostic([-1],[3])['qwk'] is None
def test_power():
    assert exact_grid(1,41)[40,1]==pytest.approx(power(41,.1))
def test_alternatives():
    a=alternatives(['BTC price fell 20 percent'],'M',['btc rises','no information'],[1,-1])
    assert len(a)==8 and a['rule_presence'][0] and a['tfidf_svm'] is not None
def test_fake_reference():
    y=np.random.default_rng(919).integers(-1,4,(50,5))
    a=paired_readings(y,y,list(range(50)),list(range(43))+[0]*7)
    assert a['clusters']==43 and a['pooled']['ordinal']['rmse']==0
def test_fake_run(monkeypatch,tmp_path):
    docs={f'D1-{i:03}':dict(T000='synthetic',S001='test',**({'S002':'test2','S003':'test3'} if i<=9 else {})) for i in range(1,51)}
    tasks=[dict(doc=d,w=w,a=w,b=w+1 if len(x)==4 else 1) for d,x in docs.items() for w in range(1,3 if len(x)==4 else 2)]
    s.validate_windows(docs,tasks)
    with pytest.raises(ValueError):s.validate_windows(docs,[dict(tasks[0],a=2)]+tasks[1:])
    trace=[];cache={}
    class Store:
        def __init__(self,*_):pass
        def read(self,k):return cache.get(k)
        def create(self,k,val):
            assert k not in cache
            cache[k]=val
    class Dummy:
        @classmethod
        def from_pretrained(cls,*args,**kwargs):return cls()
        def to(self,*args):return self
        def eval(self):return self
    def plan(tok,m,arms,doc,t):
        for arm in arms:
            for item in t:
                yield dict(item,arm=arm,source=synthetic(arm)[0],ids=[1],request_hash='test')
    def stub(model,vocab,t,limit):
        assert limit==2048
        trace.append('slot')
        source,raw=synthetic(t['arm'])
        return dict(raw=raw,output_sha256=s.sha(raw.encode()),stop='EOS',complete=True,schema=True,**verify(raw,source,t['arm']))
    (tmp_path/'manifest.json').write_bytes(b'test')
    for m in ['B1','B2','B3']:monkeypatch.setitem(s.v4.CFG['assets'][m],'snapshot',s.sha(b'test'))
    monkeypatch.setitem(sys.modules,'torch',NS(cuda=NS(empty_cache=lambda:trace.append('free')),manual_seed=lambda x:None,bfloat16=None))
    monkeypatch.setitem(sys.modules,'transformers',NS(AutoTokenizer=Dummy,AutoModelForCausalLM=Dummy))
    monkeypatch.setattr(s.v3,'runtime_lock',lambda:None)
    monkeypatch.setattr(s.e1,'require_a100',lambda x:None)
    monkeypatch.setattr(s.e1,'access',lambda ids,t:dict.fromkeys(ids))
    monkeypatch.setattr(s.e1,'snapshot',lambda *args,**kwargs:tmp_path)
    monkeypatch.setattr(s,'Vault',Store)
    monkeypatch.setattr(s,'Vocabulary',lambda *a:None)
    monkeypatch.setattr(s,'plan',plan)
    monkeypatch.setattr(s.v4,'generate_one',stub)
    raw=json.dumps([docs,tasks]).encode();monkeypatch.setattr(s,'PIN',s.sha(raw))
    def launch():
        return s.run(raw,dict.fromkeys(['GITHUB_TOKEN','E2_ARCHIVE_KEY','HF_TOKEN'],'00'*32),tmp_path,enabled=True,cap=2,prior=0,rate=1,balance=2,start=time.time(),design='B',release='f'*40)
    assert launch()==354 and launch()==354 and trace.count('slot')==354
    assert sum(len(cache[m+'-summary'])*5 for m in ('B1','B2','B3'))==1500
    del cache['B1-001-result']
    with pytest.raises(RuntimeError,match='orphan'):launch()
    assert trace[-1]=='free' and trace.count('slot')==354
