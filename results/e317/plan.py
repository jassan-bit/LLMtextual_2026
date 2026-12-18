"""No label access in selection. Aggregate publication only."""
from pipeline import *
from statistics17 import fold_indices
from collections import Counter
import pandas as pd
R=D.parent;T=D/'tables';T.mkdir(exist_ok=True)
def save(n,x):
    f=pd.DataFrame(x)
    f.to_csv(T/(n+'.csv'),index=False,float_format='%.9g',na_rep='NA')
    (T/(n+'.tex')).write_text(f.to_latex(index=False,escape=True,float_format='%.4f',na_rep='NA'))
def membership():
    return pd.read_csv(R/'e21/membership.csv').query("panel=='FULL'").reset_index(drop=True)
def pick(m):
    check(len(m)==50 and m.cluster.nunique()==43)
    pool=m[m.segments<=60].copy()
    pool['band']=np.select([pool.segments<=15,pool.segments<=30],[1,2],default=3)
    chosen=[];used=set();cnt=Counter()
    while len(chosen)<20:
        before=len(chosen)
        for src in sorted(pool.source.unique()):
            eligible=[v for v in pool.itertuples() if v.source==src and v.cluster not in used]
            if not eligible:continue
            x=min(eligible,key=lambda v:(cnt[v.band],digest(('1701:'+v.doc).encode())))
            used.add(x.cluster);chosen.append(x);cnt[x.band]+=1
            if len(chosen)==20:break
        check(len(chosen)>before,'insufficient groups')
    return chosen
def selection():
    m=membership();chosen=pick(m);rows=[]
    for n in [5,10,20]:
        x=chosen[:n];c=Counter(v.band for v in x)
        rows.append(dict(N=n,families=len(set(v.cluster for v in x)),sources=len(set(v.source for v in x)),segments=sum(v.segments for v in x),short=c[1],medium=c[2],long=c[3],decisions=5*n,commitment=digest(encode([v.doc for v in x]).encode())))
    save('pilot',rows)
    checks=[]
    for scheme in ['LOGO','Group5','source','forward']:
        for i,(a,b) in enumerate(fold_indices(m.cluster,scheme,m.source,m.day),1):
            check(not set(m.cluster[a])&set(m.cluster[b]))
            if scheme=='forward':check(m.day[a].max()<m.day[b].min())
            checks.append([scheme,len(a),len(b),50-len(a)-len(b),m.cluster[a].nunique(),m.cluster[b].nunique(),0])
    old=pd.read_csv(R/'e316/tables/splits.csv').drop(columns='fold')
    check(checks==old.values.tolist(),'split disagreement')
    save('splits',old.groupby('scheme').agg(folds=('scheme','size'),purged_or_future=('excluded','sum'),overlap=('overlap','sum'),min_test_groups=('test_groups','min')).reset_index())
def audit():
    m=pd.read_csv(R/'e316/tables/metrics.csv')
    check(m.iloc[:6][['TP','FP','FN']].sum().tolist()==[449,941,37])
    q=m[m.system=='Qwen B2'].iloc[0]
    check(list(q[['TP','TN','FP','FN']])==[60,50,119,21])
    save('historical',m[~m.system.isin(['Llama B1','Gemma B1'])].iloc[:,:16])
    save('qwen_dimensions',pd.read_csv(R/'e315/tables/strata.csv').query("grouping=='dim' and model=='B1' and arm=='V4-B2'"))
    fp=[];total=0
    for t in range(82):
        for f in range(170):
            n=169-f;u=81-t
            if t+f in (0,250):continue
            p=t/(t+f);r=t/81;s=n/169;acc=(t+n)/250;ba=(r+s)/2
            pe=(81*(t+f)+169*(n+u))/250**2
            f1=2*t/(2*t+f+u)
            mcc=(t*n-f*u)/math.sqrt(81*169*(t+f)*(n+u))
            k=(acc-pe)/(1-pe)
            if min(p,r,s,acc,ba,f1)>=.75 and min(k,mcc)>=.6:
                total+=1
                if f==t//3:fp.append(dict(TP=t,TN=n,FP=f,FN=u,precision=p,sensitivity=r,specificity=s,accuracy=acc,BA=ba,F1=f1,MCC=mcc,kappa=k,min_net_changes=t-60+119-f))
    check(total==511 and min(v['min_net_changes'] for v in fp)==100)
    save('feasibility',fp)
    p0=read('prompts/P0.txt')
    check(p0==(D.parents[1]/'protocol/v4b/V4-B2.txt').read_text(encoding='utf8'))
    rows=[]
    for j in range(5):
        s=read('prompts/P'+str(j)+'.txt')
        extra=read('prompts/extract.txt') if j>=2 else ''
        rows.append(dict(id='P'+str(j),primary=j==3,template_characters=len(s),extractor_characters=len(extra),nonempty_lines=sum(bool(x.strip()) for x in (extra+s).splitlines()),standalone_instruction_chars=len(extra)+(5 if j else 1)*len(s),tokens=None,per_window_calls=[1,5,6,6,6][j]))
    save('prompts',rows)
def budget():
    h=pd.read_csv(R/'e2_diagnostic/structure.csv').query("model=='B1' and arm=='V4-B2'").iloc[0]
    check(h.windows==59 and h.input_tokens==114846 and h.output_tokens==111375)
    # P3 planning assumptions only, no new outputs. One shared extraction, five full-context decisions.
    rows=[]
    for scenario,ip,extra,length,share,load,guard in [('low',1200,120,256,.05,3,1.15),('central',1950,240,512,.10,5,1.25),('stress',3200,512,1536,.25,8,1.5)]:
        for n in [5,10,20]:
            for device,mult,rate in [('A100',1.,9.59),('L4',2.5,2.73),('CPU',None,None)]:
                pref=h.seconds*share/h.input_tokens
                step=h.seconds*(1-share)/h.output_tokens
                tokens=n*(ip+5*(ip+extra))
                entry=n*ip*pref*mult if mult else None
                dec=n*(length-1)*step*mult if mult else None
                scoring=5*n*(ip+extra)*pref*mult if mult else None
                minutes=(load+(entry+dec+scoring)/60)*guard if mult else None
                units=minutes*rate/60 if mult else None
                rows.append(dict(scenario=scenario,N=n,device=device,windows=n,requests=6*n,score_forwards=5*n,extraction_forwards=n*length,all_forwards=n*(length+5),tokens_in=tokens,tokens_generated=n*length,extract_prefill_s=entry,decode_s=dec,score_prefill_s=scoring,load_minutes=load if mult else None,safety=guard,minutes=minutes,units=units,per_doc=units/n if units else None,per_decision=units/(5*n) if units else None,per_dimension_panel=units/5 if units else None,authorized=0))
    save('budget',rows)
if __name__=='__main__':selection();audit();budget()
