from pathlib import Path
import numpy as np,pandas as pd,sys
from .design import OUT
def run(folder):
    d=pd.read_csv(folder/'review2.csv')
    import json
    shares=[];audit=[]
    for row in d[d.representative].itertuples():
        doc=json.loads((folder/(row.uid+'.segments.json')).read_text())
        idx=set(row.proposed_segments.split('|'))
        neg=sorted(set(doc)-idx)
        check=np.random.default_rng(2800+row.Index).choice(neg,size=int(np.ceil(.1*len(neg))),replace=False)
        shares.append(sum(len(doc[i].split()) for i in idx|set(check)))
        audit.append(dict(uid=row.uid,sample=list(check)))
    (folder/'negative_sample.json').write_text(json.dumps(audit))
    minutes=float(pd.read_csv('results/feasibility/length.csv').iloc[-1].minutes)
    rows=[]
    for n in (100,150,200,250,300):
        for mode,frac,double in [('double',1,1),('full_audit',1,.2),('episode',.4,.2),('retrieve',np.mean(shares)/d[d.representative].words.mean(),.2)]:
            extra=round(n*double)
            # Audit is a second, full review. No inferred NE. First pass uses an assumed word share.
            h=(n*(10+(minutes-10)*frac)+extra*minutes)/60
            e=round(n/3)*5*2*2*(1+double)/60
            rows.append(dict(n=n,mode=mode,word_share=frac,forms=n+extra,decisions=(n+extra)*5,read_h=h,episode_h=e,total=h+e,all_negative_fallback=(n+extra)*minutes/60+e))
    pd.DataFrame(rows).to_csv(OUT/'hours.csv',index=False)
if __name__=='__main__':run(Path(sys.argv[1]))
