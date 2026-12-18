"""Label-only information ceilings. No learned mapping is saved or applied."""
from evaluate import *
def run():
    c=tab('confusion')
    out=[]
    for i,model in enumerate(names):
        m=c[(c.model==f'B{i+1}')&(c.arm=='V4-B2')][['NE','0','1','2','3']].to_numpy(int)
        assert list(m.sum(axis=1))==[169,0,25,19,37]
        pos=m[1:].sum(axis=0);neg=m[0]
        # An exchangeable rule sees only the emitted state, without asset, source or text.
        min_fn_drop=int(pos[1:].sum()+1)
        floor=max(61,min_fn_drop)
        # Relax to fractions and sort by FP cost per expected TP; fractional knapsack.
        remaining=floor;fp=0.
        for j in sorted(np.flatnonzero(pos),key=lambda j:neg[j]/pos[j]):
            take=min(remaining,pos[j]);fp+=take*neg[j]/pos[j];remaining-=take
        assert remaining==0
        # Best possible BA for any rule on that one state. Includes randomization in expectation.
        ceiling=.5+.5*np.maximum(pos/81-neg/169,0).sum()
        out.append(dict(model=model,TP_floor=floor,FP_expected_floor=fp,FP_allowed_at_floor=floor//3,
            FP_max_any_target=27,BA_ceiling=ceiling,exact_hits_ceiling=int(m.max(axis=0).sum()),exact_ceiling=m.max(axis=0).sum()/250,
            max_precision_nonempty=np.max(pos[pos+neg>0]/(pos+neg)[pos+neg>0])))
    save('information',out)
    print(pd.DataFrame(out).to_string(index=False))
if __name__=='__main__':run()
