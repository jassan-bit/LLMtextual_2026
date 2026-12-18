"""Reproduce only identifiable transitions and report outer bounds separately."""
from bounds import *
import time
from scipy.stats import spearmanr
from sklearn.metrics import cohen_kappa_score,matthews_corrcoef,f1_score
def div(x,y):return x/y if y else np.nan
def binary(t,n,f,m):
    r=div(t,t+m);s=div(n,n+f)
    return dict(TP=t,TN=n,FP=f,FN=m,accuracy=div(t+n,t+n+f+m),BA=(r+s)/2,recall=r,specificity=s,precision=div(t,t+f),F1=div(2*t,2*t+f+m),FPR=1-s,FNR=1-r,MCC=div(t*n-f*m,np.sqrt(float((t+f)*(t+m)*(n+f)*(n+m)))))
def run():
    begin=time.perf_counter()
    p=read('performance');p=p[p.panel=='FULL']
    labels=['NE','0','1','2','3']
    bins=[];ordinal=[];tables=[];shared=[];evidence=[]
    for (model,arm),v in read('confusion').query("panel=='FULL'").groupby(['model','arm']):
        tag=model+'/'+arm[-2:]
        c=v.set_index('truth').loc[labels,labels].values
        assert np.array_equal(c,c.astype(int)) and list(c.sum(1))==[169,0,25,19,37] and not v.invalid.sum()
        c=c.astype(int);a=c[1:,1:];tables.append(c)
        b=binary(a.sum(),c[0,0],c[0,1:].sum(),c[1:,0].sum())
        bins.append(dict(system=tag,**b))
        # Frequency expansion for univariate statistics only, never across models.
        y,x=np.repeat(np.indices(c.shape).reshape(2,-1),c.ravel(),axis=1)-1
        ok=(x>=0)&(y>=0);u=y[ok];z=x[ok];e=z-u
        row=dict(system=tag,exact=c.trace()/250,macro_supported=f1_score(y,x,labels=[-1,1,2,3],average='macro',zero_division=0),weighted=f1_score(y,x,average='weighted'),kappa=cohen_kappa_score(y,x),MCC5=matthews_corrcoef(y,x),pairs=len(e),MAE=np.mean(abs(e)),RMSE=np.sqrt(np.mean(e**2)),bias=np.mean(e),QWK=cohen_kappa_score(u,z,labels=range(4),weights='quadratic'),rho=spearmanr(u,z).statistic if len(set(z))>1 else np.nan,within_exact=np.mean(e==0),under=(e<0).sum(),over=(e>0).sum(),zero_on_NE=c[0,1],zero_on_grade=c[1:,1].sum(),**{'d'+str(i):sum(abs(e)==i) for i in range(4)},**{'miss'+str(j):c[j+1,0] for j in range(1,4)})
        r=p[(p.model==model)&(p.arm==arm)].iloc[0]
        for k,l in [('MAE','ordinal_mae'),('RMSE','rmse'),('exact','accuracy'),('bias','bias'),('QWK','ordinal_kappa_quadratic'),('kappa','valid_kappa'),('weighted','weighted'),('MCC5','mcc_valid'),('macro_supported','macro_observed')]:
            assert np.isclose(row[k],r[l]),(k,l)
        assert np.isclose(b['BA'],r.balanced_gate)
        ordinal.append(row)
    total=sum(tables)
    pooled=pd.DataFrame(total,columns=labels);pooled.insert(0,'truth',labels);save('matrix',pooled)
    save('ordinal',pd.DataFrame(ordinal))
    save('confusion',read('confusion').query("panel=='FULL'"))
    controls=pd.read_csv(D.parent/'e2_postrun/paired_controls.csv').query("panel=='FULL'").pivot(index='control',columns='metric',values='estimate')
    for k in ['always_NE','always_numeric','dictionary_presence','rule_presence']:
        bins.append(dict(system=k,**binary(*controls.loc[k,['TP','TN','FP','FN']].values)))
    b=pd.DataFrame(bins);save('binary',b)
    c=read('citations').query("panel=='FULL'").copy()
    assert c.quotations.eq(c.literal).all()
    c['Jaccard']=c.intersection/c.union;c['microF1']=2*c.intersection/(c.intersection+c.union)
    save('evidence',c)
    for a,t in read('shared').query("panel=='FULL'").groupby('arm'):
        for r in t.itertuples():
            s=read('strata').query("panel=='FULL' and arm==@a and grouping=='dim' and level==@r.dim")
            single=sum([r.B1_only,r.B2_only,r.B3_only])
            hits=(s.grade_hits+s.TN).sum()
            # exactly two correct iff exactly one error
            triple=(hits-(r.comparable-r.all_wrong)-single)/2
            assert triple>=0 and triple==int(triple)
            shared.append([a,r.dim,r.all_wrong,r.same_wrong,r.comparable-r.all_wrong-single-triple,single,triple,r.B1_only,r.B2_only,r.B3_only])
    save('shared',pd.DataFrame(shared,columns='arm dim all_wrong identical_wrong one_right two_right three_right Q_only_error L_only_error G_only_error'.split()))
    s=read('strata').query("panel=='FULL'").copy()
    s['FPR']=s.FP/(s.FP+s.TN);s['FNR']=s.FN/(s.FN+s.TP)
    save('strata',s)
    # FULL minus published length strata yields the entire 61+ cohort.
    tail=p.set_index(['model','arm'])[['scheduled','FP','FN','TN','TP']]-s[s.grouping=='length'].groupby(['model','arm'])[['scheduled','FP','FN','TN','TP']].sum()
    assert (tail.scheduled==15).all()
    save('long_documents',tail.reset_index())
    iv=read('intervals').query("panel=='FULL' and block==1 and metric=='balanced_gate'")
    save('archived_CI',iv)
    f=pd.read_csv(T/'limits.csv').query("panel=='FULL'").copy()
    out=[]
    for r in f.itertuples():
        k=r.base.replace('ALL','B1');base=b[b.system==k].iloc[0]
        lo=r.BA_lo;hi=r.BA_hi
        if r.TP_hi<base.TP or r.FP_lo>=base.FP or hi<=base.BA+1e-8:decision='reject'
        else:decision='unresolved'
        out.append([r.base,r.rule,base.BA,lo,hi,lo-base.BA,hi-base.BA,lo/base.BA-1,hi/base.BA-1,base.FP,r.FP_lo,r.FP_hi,base.FN,81-r.TP_hi,81-r.TP_lo,decision])
    save('decisions',pd.DataFrame(out,columns='base rule BA_original BA_lo BA_hi diff_lo diff_hi relative_lo relative_hi FP_before FP_lo FP_hi FN_before FN_lo FN_hi decision'.split()))
    print('Report seconds',time.perf_counter()-begin)
if __name__=='__main__':run()
