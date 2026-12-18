import numpy as np
from itertools import combinations

def unit(x):
    x=x.astype('float64')
    return x/np.linalg.norm(x,axis=-1,keepdims=True)

def dist(a,b):
    return (1-(a*b).sum(axis=-1)).clip(0,2)

def assess(control,base,padded):
    c=unit(control.reshape(8,4,2,-1))
    same=dist(c[:,:,0],c[:,:,1])
    across=np.stack([dist(c[:,i],c[:,j]) for i,j in combinations(range(4),2)],1)
    gap=np.median(across,axis=(1,2))-np.median(same,axis=1)
    stable=np.median(dist(c[:,2],c[:,3]),axis=1)-np.median(same[:,2:],axis=1)
    noise=float(dist(unit(base),unit(padded)).max())
    ok=bool((gap>0).sum()>=6 and (stable>0).sum()>=6 and noise<min(np.median(gap),np.median(stable)))
    return dict(global_gaps=gap.tolist(),stable_gaps=stable.tolist(),global_pass=int((gap>0).sum()),
                stable_pass=int((stable>0).sum()),max_padding=noise,eligible=ok,
                median_global=float(np.median(gap)),median_stable=float(np.median(stable)))
