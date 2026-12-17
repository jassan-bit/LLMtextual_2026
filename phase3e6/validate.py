"""Aggregate-only validation. No document sampling."""
import pandas as pd,numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.spatial.distance import jensenshannon
from pathlib import Path
p=Path('results/phase3e6')
a=pd.read_csv(p/'coverage.csv')
c=pd.read_csv(p/'capacity.csv')
d=pd.read_csv(p/'diversity.csv')
rows=[]
for unit in a.unit.unique():
 t=a[a.unit==unit].pivot(index='stratum',columns='frame',values='n').fillna(0)
 for frame in ['previous','expanded','open_groups','certified']:
  x=t[frame]
  b=d[(d.radius=='40')&(d.term=='all')&(d.frame==frame)&(d.unit==unit)].iloc[0]
  assert abs((x@x)/x.sum()**2-b.HHI)<1e-6
  for other in ['previous','expanded','open_groups','certified']:
   rows.append([unit,frame,other,jensenshannon(x,t[other],base=2)**2])
  if unit=='source':
   for r in c[c.frame==frame].itertuples():
    # One variable per publisher, bounded by available distinct representatives.
    z=milp(-np.ones(len(x)),integrality=1,bounds=Bounds(0,np.minimum(r.cap,x.values)))
    assert z.success and round(-z.fun)==r.available
pd.DataFrame(rows,columns='unit frame comparison JS_bits'.split()).to_csv(p/'JS.csv',index=False)
from scipy.stats import hypergeom
from math import comb
for r in pd.read_csv(p/'coverage_probability.csv').itertuples():
 exact=sum(comb(r.n,j)*r.p**j*(1-r.p)**(r.n-j) for j in range(r.k,r.n+1))
 assert abs(r.iid-exact)<1e-7
print('All capacity, concentration and exact coverage checks passed.')
print('P(no discrepancy in 40/100 when exactly 5):',hypergeom.pmf(0,100,5,40))
print('P(no discrepancy in 20/50 when exactly 3):',hypergeom.pmf(0,50,3,20))

