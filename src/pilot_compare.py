"""Compute registered contrasts and rank only complete validation snapshots."""
from .common import *
from .pilot_metrics import triplet, score, intervals,assemble
import itertools,math
def practical(star,new=None):
    if not 0<=star<=1 or (new is not None and not 0<=new<=1):raise ValueError('Score outside [0,1]')
    return [dict(margin=d,target=star+d,possible=star+d<=1,difference=None if new is None else new-star,
                 relative_pct=None if star==0 or new is None else 100*(new-star)/abs(star))
                 for d in [.01,.02,.03,.05]]
def rank(models,resource):
    if set(models)!={'B1','B2','B3'} or any(r.get('S') is None for r in models.values()):return None
    out=[]
    for s in sorted({v['S'] for v in models.values()},reverse=True):
        peers=[m for m in models if models[m]['S']==s]
        if len(peers)>1:
            cost=[resource.get(m,{}).get('cost') for m in peers]
            if None in cost:return None
            for c in set(cost):
                equal=[m for m in peers if resource[m]['cost']==c]
                if len(equal)>1 and any(resource[m].get('p95') is None for m in equal):return None
            peers.sort(key=lambda m:(resource[m]['cost'],resource[m].get('p95'),int(m[1:])))
        out+=peers
    return out
def costs(entries):
    if not entries:raise ValueError('No requested cases')
    n=len(set(r['id'] for r in entries))
    amount=[r.get('cost') for r in entries]
    return None if None in amount else 1000*math.fsum(amount)/n
def compare_run(snapshot,block=1,B=10000):
    g=snapshot['gold'];s=snapshot['systems']
    if {d['stage'] for d in g}!={'validation'}:raise ValueError('Validation only')
    ans=triplet(g,s,block=block,B=B)
    ordered=rank(ans['models'],snapshot.get('resource',{}))
    ans.update(validation_order=ordered,reference=ordered[0] if ordered else None)
    if ordered:ans['sensitivity']=practical(ans['models'][ordered[0]]['S'])
    return ans
def paired_loss(gold,pred):
    """For diagnosis only. Do not replace the ratio metric by a document average."""
    y,(p,v,b),families,missing,pairs=assemble(gold,pred)
    if missing:raise ValueError('Blind evidence unavailable')
    den=(y=='NE').sum(0)
    if (den==0).any() or (den==len(y)).any():raise ValueError('No support')
    z=(y==p)&v&((y=='NE')|b)
    weights=np.where(y=='NE',.1/den,.1/(len(y)-den))
    return pd.Series(((~z)*weights).sum(1),index=families).groupby(level=0,sort=False).sum()
if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser();cli.add_argument('file',type=Path);cli.add_argument('--block',type=int,default=1)
    a=cli.parse_args()
    print(json.dumps(compare_run(json.loads(a.file.read_text()),block=a.block),indent=2,allow_nan=False,default=lambda x:x.item()))

