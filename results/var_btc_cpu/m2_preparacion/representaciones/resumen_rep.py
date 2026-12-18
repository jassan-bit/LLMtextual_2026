import numpy as np,json,hashlib,re
from pathlib import Path
from scipy.stats import spearmanr
from criterio import unit,dist,assess
from itertools import combinations
from collections import Counter
rows=json.loads(Path('real.json').read_text())
a=np.load('vectores.npz',allow_pickle=False)
meta=json.loads(a['metadata'].item())
assert len(rows)==32 and meta['device']=='cpu'
for k,n in [('base',32),('syn',64),('pad',32),('punctuation',32)]:
    assert a[k].shape==(2,n,1536) and np.isfinite(a[k]).all()
    assert np.allclose(np.linalg.norm(a[k],axis=2),1,atol=1e-6,rtol=0)
ij=np.array(list(combinations(range(32),2)))
i,j=ij.T
out={'execution':meta,'sha256_private':hashlib.sha256(Path('vectores.npz').read_bytes()).hexdigest(),
     'dates':len(set(r['publish_date'] for r in rows)),'strata':dict(Counter(r['media_name']+'_'+str(r['price']) for r in rows))}
digits=np.array([len(re.findall(r'\d',r['title'])) for r in rows])
for idx,method in enumerate(['last','mean']):
    x=unit(a['base'][idx])
    score=assess(a['syn'][idx],x,a['pad'][idx])
    d=dist(x[i],x[j])
    p=dist(x,unit(a['punctuation'][idx]))
    score.update(median_punctuation=float(np.median(p)),median_real_distance=float(np.median(d)),
                 max_norm_error=float(abs(np.linalg.norm(a['base'][idx].astype(float),axis=-1)-1).max()))
    for field in ['media_name','price']:
        u=np.array([r[field] for r in rows])
        eq=u[i]==u[j]
        score[field]=dict(sim_same=float(1-np.median(d[eq])),sim_diff=float(1-np.median(d[~eq])))
    for key,u in [('tokens',a['lengths']),('digits',digits)]:
        score[key+'_rho']=float(spearmanr(abs(u[i]-u[j]),d).statistic)
    out[method]=score
out['choice']=next((m for m in ['last','mean'] if out[m]['eligible']),None)
print(json.dumps(out,indent=2,allow_nan=False))
