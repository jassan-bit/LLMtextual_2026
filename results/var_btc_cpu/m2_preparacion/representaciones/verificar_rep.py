"""Recálculo independiente con scipy y contraste exploratorio de puntuación."""
import numpy as np,json,hashlib
from scipy.spatial.distance import cosine,cdist
from itertools import combinations
from statistics import median
from pathlib import Path
out=json.loads(Path('resultados.json').read_text())
assert hashlib.sha256(Path('vectores.npz').read_bytes()).hexdigest()==out['sha256_private']
a=np.load('vectores.npz',allow_pickle=False)
report={}
def d(x,y):
    return cosine(x.astype(float),y.astype(float))
for k,name in enumerate(['last','mean']):
    score=out[name]
    gaps=[]
    for rows in np.split(a['syn'][k],8):
        para=[d(rows[i],rows[i+1]) for i in range(0,8,2)]
        diff=[d(rows[i],rows[j]) for i,j in combinations(range(8),2) if i%2==j%2]
        gaps.append((median(diff)-median(para),median([d(rows[4],rows[6]),d(rows[5],rows[7])])-median(para[2:])))
    np.testing.assert_allclose(gaps,np.array([score['global_gaps'],score['stable_gaps']]).T,rtol=0,atol=1e-12)
    x=a['base'][k]
    pad=max(d(r,s) for r,s in zip(x,a['pad'][k]))
    D=cdist(a['punctuation'][k],x,'cosine')
    change=np.diag(D)
    ref=median([d(r,s) for r,s in combinations(x,2)])
    np.testing.assert_allclose([pad,median(change),ref],[score['max_padding'],score['median_punctuation'],score['median_real_distance']],atol=1e-12)
    assert score['eligible']==all(sum(v>0 for v in g)>=6 and median(g)>pad for g in zip(*gaps))
    report[name]=dict(nearest_original=int((D.argmin(1)==np.arange(len(x))).sum()),
                      beyond_typical_distance=int((change>ref).sum()),ratio=float(median(change)/ref))
print(json.dumps(report,indent=2))
