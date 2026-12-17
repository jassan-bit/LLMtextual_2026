"""Design scenarios only. No experimental inputs. Conditional planning variance."""
import numpy as np,pandas as pd
from scipy.special import ndtr
from itertools import combinations
from pathlib import Path
OUT=Path('results/feasibility')
GRID=[50,75,100,150,200,250,300,400,500,700,900,1200,1600,2300]
EFFECTS=[0,.05,.10,.15]
PAIRS=np.array(list(combinations(range(10),2)))
def strata(rare):
    p=np.array([.02,.05,.4,.2,.3]) if rare else np.full(5,.3)
    high=np.minimum(4*p,.70)
    low=(p-.2*high)/.8
    # Neyman allocation for paired differences at the null, constant cost
    sd=lambda t:np.sqrt(np.sum(t/p**2+(1-t)/(1-p)**2))
    share=.2*sd(high)/(.2*sd(high)+.8*sd(low))
    return p,high,low,share

def increments(rng,n,rate,gain,b):
    # Five independent binary eligibility trials, paired common uniform with probability .60.
    graded=rng.binomial(n,rate,(b,5))
    count=np.column_stack([n-graded,graded])
    p=np.repeat([.65,.35],5)
    common=rng.binomial(count,.6)
    shared=rng.binomial(common,p)
    hits=shared[:,None,:]+rng.binomial((count-common)[:,None,:],np.broadcast_to(p,(10,10)))
    if gain:
        # Conditional extra successes for model 0, preserving the latent uniform draw.
        hits[:,0]+=rng.binomial(count-hits[:,0],gain/(1-p))
    return count,hits
def panel(parts):
    den=sum(w*d for w,d,_ in parts)
    hit=sum(w*x for w,_,x in parts)
    sq=sum(w*w*d for w,d,_ in parts)
    safe=np.maximum(den,1e-15)
    score=(hit/safe[:,None,:]).mean(2)
    # All ten strata have identical discordance under the null.
    se=np.sqrt((sq/safe**2).sum(1)*(.4*2*.65*.35)/100)
    return score,se,(den>0).all(1)

def evaluate(info,alpha,finalists=None):
    s,se,ok=info
    b=len(s)
    if finalists is None:
        finalists=np.broadcast_to(np.arange(10),(b,10))
        pairs=PAIRS
    else:
        pairs=np.array([[0,1],[0,2],[1,2]])
    val=np.take_along_axis(s,finalists,axis=1)
    delta=val[:,pairs[:,0]]-val[:,pairs[:,1]]
    pval=2*ndtr(-abs(delta)/np.maximum(se[:,None],1e-12))
    order=pval.argsort(axis=1)
    ranked=np.take_along_axis(pval,order,axis=1)
    reject=np.logical_and.accumulate(ranked<=alpha/np.arange(len(pairs),0,-1),axis=1)
    unsorted=np.zeros_like(reject);np.put_along_axis(unsorted,order,reject,axis=1)
    diff=val[:,0,None]-val[:,1:]
    win=(finalists[:,0]==0)&ok&np.all(unsorted[:,:val.shape[1]-1]&(diff>.02),axis=1)
    best=finalists[np.arange(b),val.argmax(axis=1)]
    lead=np.sort(val,axis=1)
    return ok&reject[:,0],win,ok&(best==0)&(lead[:,-1]>lead[:,-2]),ok

def sim(rare,gain,b=5000,seed=1701):
    rng=np.random.default_rng(seed)
    p,hi,lo,share=strata(rare)
    snapshots={}
    total=np.zeros((b,10),int);hits=np.zeros((b,10,10),int)
    start=0
    for n in sorted(set(GRID+[n//2 for n in GRID]+[n//3 for n in GRID])):
        a,x=increments(rng,n-start,p,gain,b)
        total+=a;hits+=x;start=n
        snapshots[n]=(total.copy(),hits.copy())
    for n in GRID:
        d,x=snapshots[n]
        full=panel([(1,d,x)])
        a=evaluate(full,.05)
        # New families for round two. If the screen lacks support the design fails closed.
        f=n//3;d1,x1=snapshots[f]
        first=panel([(1,d1,x1)])
        top=np.argsort(-(first[0]+rng.random((b,10))*1e-12),axis=1)[:,:3]
        top.sort(axis=1)
        second=evaluate(panel([(1,d-d1,x-x1)]),.05,top)
        prog=tuple(y&first[2] for y in second)
        nh=round(n*share);nl=n-nh
        strat=panel([(.2/nh,*increments(rng,nh,hi,gain,b)),(.8/nl,*increments(rng,nl,lo,gain,b))])
        half=panel([(1,*snapshots[n//2])])
        early=evaluate(half,.025);late=evaluate(full,.025)
        # Stop only if a leading candidate clears every contrast, including the practical margin.
        order=half[0].argsort(axis=1)[:,::-1]
        ordered=(np.take_along_axis(half[0],order,axis=1),half[1],half[2])
        stop=evaluate(ordered,.025)[1]
        seq=(early[0]|(~stop&late[0]),np.where(stop,early[1],late[1]),np.where(stop,early[2],late[2]),stop|late[3])
        for design,z,docs,pairs in [('A',a,n,10*n),('B',prog,f+(n-f)*first[2].mean(),10*f+3*(n-f)*first[2].mean()),('C',evaluate(strat,.05),n,10*n),('D',seq,n-(n-n//2)*stop.mean(),10*(n-(n-n//2)*stop.mean()))]:
            # D3 is a separate single fixed paired comparison, identically planned across designs.
            delta=full[0][:,0]-full[0][:,1]
            sig=(abs(delta)>1.95996398454*full[1])&full[2]
            confirm=sig&(delta>.02)
            yield dict(scenario='sparse' if rare else 'uniform',effect=gain,n=n,design=design,reps=b,seed=seed,
                support=z[3].mean(),FWER=z[0].mean() if gain==0 else None,power=z[1].mean() if gain else None,
                miss=1-z[1].mean() if gain else None,correct_unique_selection=z[2].mean() if gain else None,
                documents=docs,model_documents=pairs,high_share=nh/n if design=='C' else None,
                D3_typeI=sig.mean() if gain==0 else None,D3_power=confirm.mean() if gain else None,
                D3_miss=1-confirm.mean() if gain else None)
def run():
    rows=[]
    for rare in [False,True]:
        for gain in EFFECTS:
            rows.extend(sim(rare,gain,seed=1701+100*int(rare)+int(100*gain)))
            print(rare,gain,flush=True)
    t=pd.DataFrame(rows)
    t.to_csv(OUT/'simulation.csv',index=False)
    res=[]
    for (name,delta,kind),a in t[t.effect>0].groupby(['scenario','effect','design']):
        def first(metric):
            good=a[a[metric]>=.80]
            return int(good.n.min()) if len(good) else None
        res.append([name,delta,kind,first('power'),first('D3_power'),first('correct_unique_selection')])
    pd.DataFrame(res,columns=['frame','effect','design','D2_80','D3_80','rank_only_80']).to_csv(OUT/'grid.csv',index=False)
if __name__=='__main__':run()
