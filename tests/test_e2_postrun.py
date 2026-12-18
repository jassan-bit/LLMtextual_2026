"""Synthetic fixtures only. No inference or project secrets."""
from src.e2.audit_sealed import *
import os,pytest
from cryptography.exceptions import InvalidTag

def test_archive(tmp_path):
    key=os.urandom(32)
    def put(name,obj):
        iv=os.urandom(12)
        raw=zlib.compress(dump(dict(body=obj,digest=sha(dump(obj)))))
        cipher=AESGCM(key).encrypt(iv,raw+bytes(10),f'results/sealed/E2-01/{name}.enc'.encode())
        (tmp_path/(name+'.enc')).write_bytes(iv+cipher)
    binding=dict(design='B',release=BASE,input=PIN,arms=ARMS)
    put('binding',binding);put('custody-test',{})
    receipts=[]
    for m in MODELS:
        summary=[]
        for arm in ARMS:
            j=59*ARMS.index(arm)
            for doc in range(50):
                for w in range(1,3 if doc<9 else 2):
                    k=dict(binding,doc=str(doc),model=m,arm=arm,w=w,revision=REVS[m],request='a'*64,ids='b'*64)
                    name=f'{m}-{j:03}'
                    v=dict(raw='x',output_sha256=sha(b'x'),output_tokens=1,token_ids=[1],seconds=1,retries=0,stop='EOS',complete=doc!=1,schema=doc!=1,verified=[{'grade':w}]*5)
                    put(name+'-claim',k);put(name+'-result',dict(id=k,value=v))
                    if name=='B1-009':put(name+'-resume-01',dict(identity=k,previous='5353c6db813802e65d6e3ac533e18a09a21dec2d'))
                    receipts.append(sha(dump([k,v])));j+=1
                summary.append(dict(doc=str(doc),arm=arm,grades=[None if doc==1 else w]*5))
        put(m+'-summary',summary)
    put('closure',dict(binding,count=354,sha=sha(dump(receipts))))
    assert len(audit(tmp_path,key))==354
    f=tmp_path/'closure.enc';raw=f.read_bytes()
    f.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
    with pytest.raises(InvalidTag):audit(tmp_path,key)
    f.unlink()
    with pytest.raises(ValueError):audit(tmp_path,key)

def test_metrics():
    from src.e2.postrun import matrix,metrics,paired
    from src.e2.stats import holm
    from src.v4b_stats import matrix as original
    import numpy as np
    y=[-1,0,1,2,3];p=[None,1,-1,2,3]
    t=matrix(y,p)
    assert np.array_equal(t,original(y,p))
    r=metrics(t[None])
    assert r['accuracy']==.4 and r['accuracy_valid']==.5 and r['invalid']==1
    assert r['numeric_pairs']==3 and r['ordinal_mae']==pytest.approx(1/3)
    assert r['FN']==1 and r['FP']==0 and r['sensitivity']==.75
    with pytest.raises(ValueError):matrix([4],[0])
    z=matrix([-1],[-1]);m=metrics(z[None])
    assert np.isnan(m['macro5']) and np.isnan(m['rmse'])
    assert holm([.01]+[None]*8)==[.09]+[None]*8
    x=np.stack([t,z])
    for _ in range(2):
        d={(k,s):(v,b,ci) for k,s,v,b,ci in paired(x,x)}
        assert d['accuracy','A-B']==(0,0,[0,0])
        assert d['rmse','A'][1]>0 and d['rmse','A'][2] is None
