import pytest,base64,requests
from types import SimpleNamespace
from src.e2 import resume_01 as m

class Store(dict):
    read=dict.get
    def create(self,k,v):
        if k in self:raise RuntimeError('exists')
        self[k]=v
    def fence(self,i):self.create('fence',i)

def test_once():
    s=Store({'B1-009-claim':{'key':1}})
    hit=[]
    def fn():hit.append(True);return 123
    for name,key in [('B1-009',2),('B1-000',1),('B1-010',1)]:
        if name=='B1-010':s[name+'-claim']={'key':key}
        with pytest.raises(RuntimeError):m.once(s,name,{'key':key},fn)
    for _ in range(2):assert m.once(s,m.SPECIAL,{'key':1},fn)==123
    del s['B1-009-result']
    with pytest.raises(RuntimeError):m.once(s,m.SPECIAL,{'key':1},fn)
    assert len(hit)==1

@pytest.mark.parametrize('timeout',[False,True])
def test_write(timeout,monkeypatch):
    monkeypatch.setattr(m.time,'sleep',lambda _:None)
    v=m.Vault('test',bytes(32))
    calls=[];reads=[]
    def put(url,json,timeout=40):
        calls.append(base64.b64decode(json['content']))
        if lost:raise requests.Timeout()
        return SimpleNamespace(status_code=201,json=lambda:{'commit':{'sha':'new'}})
    lost=timeout
    def get(path,params):
        assert params=={'ref':'new'}
        reads.append(1)
        if len(reads)==1:return None
        return dict(content=base64.b64encode(calls[0]),sha=m.blob(calls[0]))
    v.http.put=put;v.get=get;v.head=lambda:'new'
    v.create('unit',{'a':2})
    assert len(calls)==1+int(timeout) and len(set(calls))==1
    with pytest.raises(RuntimeError):v.create('unit',{'a':3})

def test_fence():
    v=m.Vault('test',bytes(32));v.head=lambda:'different'
    with pytest.raises(RuntimeError):v.fence({})
    v.head=lambda:m.INTERRUPTION
    v.get=lambda *a:{'sha':'different'}
    with pytest.raises(RuntimeError):v.fence({})
