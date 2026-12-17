"""Secondary H1-only stress. Losses beyond those embedded in the main success rates."""
from .design import *
def stress():
 rows=[]
 for n in (100,400,700):
  for p in (.30,.01):
   rng=np.random.default_rng(9800+n)
   counts=rng.binomial(n,[.3]*5 if p==.30 else [.02,.42,p,.88,.30],(10000,5))
   for invalid,unsupported in [(0,0),(.04,.08),(.08,.16)]:
    # Independent extra failure after an otherwise correct response
    ne=rng.binomial(n-counts,.70*(1-invalid))
    num=rng.binomial(counts,.40*(1-invalid)*(1-unsupported))
    with np.errstate(invalid='ignore'):
     sd=(ne/(n-counts)+num/counts)/2
    for j,label in enumerate('MCLRUS'):
     x=sd[:,j] if j<5 else sd.mean(1)
     expected=(1-invalid)*(.7+.4*(1-unsupported))/2
     rows.append(dict(n=n,pL=p,extra_invalid=invalid,extra_unsupported=unsupported,metric=label,defined=np.isfinite(x).sum(),expected=expected,conditional_mean=np.nanmean(x),conditional_sd=np.nanstd(x)))
 save(rows,'extra_failures')
if __name__=='__main__':stress()
