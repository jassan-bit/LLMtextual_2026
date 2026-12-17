"""Reproducible smoke test on invented features, no downloaded model or text."""
import numpy as np
import json
from pathlib import Path
from .core import fit,temperature,predict_heads,extract,segment
from .bench import compare,diagnostic
def smoke(seed):
    rng=np.random.default_rng(seed)
    x=rng.normal(size=(500,13))
    y=rng.integers(-1,4,500)
    w=fit(x[:400],['NE' if i<0 else str(i) for i in y[:400]],width=3,seed=seed,maxiter=1500)
    t=temperature(predict_heads(x[400:],w),y[400:])
    doc=segment('Synthetic statement.')
    packet={d:dict(records=[dict(ids=['S001'],quotes=[doc['S001']],dimension=d,grade=1,embedding=[0.0]*4,contradiction=[0]*4)]) for d in 'MCLRU'}
    out=extract(doc,packet,w,T=t)
    assert len(out)==5 and all(np.isclose(sum(x['mass']),1) for x in out.values())
    return {'seed':seed,'fit':400,'temperature_holdout':100,'width_smoke_only':3,'dimensions':len(out),'T':t}

def benchmark():
    rng=np.random.default_rng(1701)
    y=rng.choice(['NE','0','1','2','3'],size=(200,5),p=[.5,.1,.15,.15,.1])
    models={f'M{i}':(rng.permutation(y),rng.random(y.shape)>.05,rng.random(y.shape)>.1) for i in range(1,11)}
    tests=[]
    for block in [1,2,4,8]:
        rows=compare(y,models,np.arange(200)//2,block=block)
        assert len(rows)==45
        tests.append(dict(block=block,replicates=10000,pairs=45,undefined=rows[0]['undefined']))
    return tests
if __name__=='__main__':
    data=dict(scope='SYNTHETIC ONLY. No candidate outputs.',runs=[smoke(i) for i in range(1701,1706)],bootstrap=benchmark())
    Path('results/oev/synthetic.json').write_text(json.dumps(data,indent=2)+'\n')
