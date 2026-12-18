"""CPU-only arithmetic on immutable aggregate counts. No model code."""
from pathlib import Path
import math, json, itertools
import pandas as pd
import numpy as np
D=Path(__file__).resolve().parent
T=D/'tables';T.mkdir(exist_ok=True)
R=D.parent
names=['Qwen','Llama','Gemma']
def save(n,x):
    x=pd.DataFrame(x)
    x.to_csv(T/(n+'.csv'),index=False,na_rep='NA',float_format='%.10g')
    (T/(n+'.tex')).write_text(x.to_latex(index=False,escape=True,na_rep='NA',float_format='%.4f'),encoding='utf8')
def tab(n):return pd.read_csv(R/'e315/tables'/(n+'.csv'))
def ratio(x,d):return x/d if d else np.nan
def metrics(t,f,p=81,n=169):
    tn=n-f;fn=p-t;m=p+n
    se=ratio(t,p);sp=ratio(tn,n);acc=(t+tn)/m
    pe=(p*(t+f)+n*(tn+fn))/m**2
    return dict(TP=t,FP=f,TN=tn,FN=fn,accuracy=acc,BA=(se+sp)/2,precision=ratio(t,t+f),recall=se,specificity=sp,FPR=1-sp,FNR=1-se,F1=ratio(2*t,2*t+f+fn),F2=ratio(5*t,5*t+f+4*fn),MCC=ratio(t*tn-f*fn,math.sqrt(p*n*(t+f)*(tn+fn))),kappa=ratio(acc-pe,1-pe))
def feasible(r):
    return all(r[k]>=.75-1e-12 for k in ('accuracy','BA','precision','recall','specificity','F1')) and all(r[k]>=.60-1e-12 for k in ['MCC','kappa']) and max(r['FPR'],r['FNR'])<=.25
def run():
    b=tab('binary');o=tab('ordinal');cm=tab('confusion')
    assert len(tab('decisions'))==28 and tab('decisions').decision.eq('reject').all()
    assert tab('selectors').query("panel=='FULL' and target=='six_exact_outer'").upper.item()==129
    assert b.iloc[:6][['TP','FP','FN']].sum().tolist()==[449,941,37]
    assert o[['d0','under','over']].sum().tolist()==[105,299,45]
    st=pd.read_csv(R/'e2_diagnostic/structure.csv')
    assert st.windows.sum()==354 and st.complete.sum()==354 and st.limit.sum()==0
    rows=[];cost=[]
    for i,r in b.iterrows():
        a=metrics(int(r.TP),int(r.FP))
        for k in a.keys()&r.index:
            assert np.isclose(a[k],r[k],equal_nan=True)
        tag=names[i//2]+' B'+str(i%2+1) if i<6 else r.system
        row=dict(system=tag,**a,binary_coverage=1,binary_risk=1-a['accuracy'])
        if i<6:
            v=o.iloc[i];m=st.iloc[i];assert r.system==v.system==m.model+'/'+m.arm[-2:]
            c=cm[(cm.model==m.model)&(cm.arm==m.arm)][['NE','0','1','2','3']].to_numpy(int)
            assert c.sum(1).tolist()==[169,0,25,19,37] and c.trace()==round(v.exact*250)
            assert c[1:,1:].sum()==r.TP and c[0,1:].sum()==r.FP and c[1:,0].sum()==r.FN
            row.update({k:v[k] for k in ['exact','macro_supported','weighted','MCC5','MAE','RMSE','bias','QWK','rho','within_exact','pairs','under','over']})
            row.update(kappa5=v.kappa,exact_hits=c.trace(),numeric_hits=v.d0,exact_ceiling_fixed_gate=a['accuracy'],shortfall_exact=max(0,188-c.trace()),grade_recall=v.d0/81,grade3_hits=c[4,4],grade3_missed=c[4,0],grade3_as_zero=c[4,1])
            cost.append(dict(system=tag,windows=m.windows,input_tokens=m.input_tokens,output_tokens=m.output_tokens,minutes=m.seconds/60,peak_GiB=m.peak_GiB,argmax_changes=m.changed_argmax,pressure=m.pressure,zero_flags=m.zero_without_affirmation))
        rows.append(row)
    save('metrics',rows);save('resources',cost)
    space=pd.DataFrame([metrics(t,f) for t,f in itertools.product(range(82),range(170))])
    ok=space[space.apply(feasible,axis=1)].copy()
    env=ok.loc[ok.groupby('TP').FP.idxmax()].copy()
    env['exact_grade_hits_needed']=188-env.TN
    env['max_total_abs_error']=np.floor(.75*env.TP)
    env['binary_points']=ok.groupby('TP').size().values
    save('envelope',env)
    targets=[]
    for i in (1,3,5):
        v=rows[i]
        z=ok[(ok.TP>v['TP'])&(ok.FP<v['FP'])].copy()
        z['changes']=z.TP-v['TP']+v['FP']-z.FP
        near=z.sort_values(['changes','FP']).iloc[0]
        targets.append(dict(model=names[i//2],binary_candidates=len(z),TP_min=z.TP.min(),FP_max_any=z.FP.max(),best_case_FP_drop=v['FP']-z.FP.max(),nearest_TP=int(near.TP),nearest_FP=int(near.FP),min_gate_changes=int(near.changes),FP_drop=v['FP']-int(near.FP),FN_drop=int(near.TP)-v['TP'],exact_more=v['shortfall_exact'],nearest_grade_hits_needed=188-int(near.TN),BA=near.BA,precision=near.precision,MCC=near.MCC,kappa=near.kappa))
    save('targets',targets)
    q=tab('strata').query("grouping=='source'");groups=[]
    members=pd.read_csv(R/'e21/membership.csv').query("panel=='FULL'")
    assert len(members)==50 and members.cluster.nunique()==43
    for i,v in enumerate(rows[:6]):
        sub=q[(q.model=='B'+str(i//2+1))&(q.arm=='V4-B'+str(i%2+1))]
        assert sub.scheduled.sum()==250
        for r in sub.itertuples():
            p=r.TP+r.FN;n=r.FP+r.TN
            a=metrics(r.TP,r.FP,p,n);u=metrics(v['TP']-r.TP,v['FP']-r.FP,81-p,169-n)
            ids=members[members.source==r.level].cluster
            overlap=members[(members.source!=r.level)&members.cluster.isin(ids)]
            groups.append(dict(system=v['system'],source=r.level,positions=r.scheduled,positives=p,negatives=n,source_BA=a['BA'],source_FPR=a['FPR'],source_FNR=a['FNR'],BA_without_source=u['BA'],delta_pp=100*(u['BA']-v['BA']),other_docs_in_shared_families=len(overlap)))
    save('source_influence',groups)
    priors=[]
    for v in rows:
        for pi in [.05,.1,.2,.324,.5,.75]:
            tp=v['recall']*pi;fp=(1-v['specificity'])*(1-pi)
            priors.append(dict(system=v['system'],prevalence=pi,precision_if_rates_fixed=ratio(tp,tp+fp),accuracy_if_rates_fixed=tp+(1-pi)*v['specificity'],min_specificity_at_sensitivity_075=1-.75*pi/(3*(1-pi))))
    save('prior',priors)
    print('Integer cells',len(space),'feasible',len(ok))
    print(pd.DataFrame(targets).to_string(index=False))
    print(env.iloc[[0,-1]].to_string(index=False))
    print(pd.DataFrame(groups).query("system.str.endswith('B2')",engine='python').groupby('system').BA_without_source.agg(['min','max']))
if __name__=='__main__':run()
