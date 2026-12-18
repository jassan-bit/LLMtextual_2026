"""Offline aggregate analysis and planning only. No model calls."""
from pathlib import Path
import math,itertools
import numpy as np
import pandas as pd
from scipy.stats import norm
D=Path(__file__).resolve().parent
T=D/'tables'
T.mkdir(exist_ok=True)
names=['Qwen','Llama','Gemma']
def read(k):
    v=pd.read_csv(D.parent/'e2_diagnostic'/(k+'.csv'))
    return v.loc[v.panel=='FULL'].reset_index(drop=True) if 'panel' in v else v
def save(name,v):
    v.to_csv(T/(name+'.csv'),index=False,float_format='%.8g',na_rep='NA')
    (T/(name+'.tex')).write_text(v.to_latex(index=False,escape=True,float_format='%.4f',na_rep='NA'))
def audit():
    p=read('performance')
    st=read('structure')
    assert len(st)==6 and st.windows.sum()==354 and (st.complete==59).all() and not st.limit.sum()
    assert p.scheduled.sum()==1500 and (p.families==43).all() and (p.documents==50).all()
    assert list(p[['FP','FN','TP','under','over']].sum())==[941,37,449,299,45]
    cm=read('confusion')
    assert (cm.invalid==0).all()
    for v in p.itertuples():
        a=cm[(cm.model==v.model)&(cm.arm==v.arm)].set_index('truth').loc[['NE','0','1','2','3'],['NE','0','1','2','3']].values
        assert list(a.sum(1))==[169,0,25,19,37]
        b=a[1:,1:]
        assert a[0,1:].sum()==v.FP and a[1:,0].sum()==v.FN and b.sum()==v.TP
        assert np.isclose(a.trace()/250,v.accuracy) and np.isclose((v.TP/81+v.TN/169)/2,v.balanced_gate)
        assert np.isclose((b*abs(np.subtract.outer(range(4),range(4)))).sum()/b.sum(),v.ordinal_mae)
    q=read('strata')
    for g in ['dim','source','length']:
        z=q[q.grouping==g].copy()
        z['negative']=z.FP+z.TN
        z['FPR']=z.FP/z.negative
        z['share941']=z.FP/941
        save(g,z[['model','arm','level','scheduled','negative','FP','FN','FPR','share941']])
        if g=='dim':
            assert z.FP.sum()==941
            save('dimensions',z.groupby(['level','arm'])[['negative','FP','FN','TP','TN','grade_hits']].sum().reset_index())
    assert (p[p.arm=='V4-B1'].FP==169).all()
    save('conditions',p[['model','arm','accuracy','balanced_gate','ordinal_mae','FP','FN','TP','under','over']])
    c=pd.read_csv(D.parent/'e2_postrun/paired_controls.csv')
    c=c[c.panel=='FULL'].pivot(index='control',columns='metric',values='estimate')
    out=[]
    for m in ['dictionary_presence','rule_presence']:
        r=c.loc[m]
        out.append([m,r.TP,r.TN,r.FP,r.FN,r.TP/81,r.TN/169,(r.TP/81+r.TN/169)/2])
    assert np.allclose([x[-1] for x in out],[.671926,.589634],atol=1e-5)
    save('controls',pd.DataFrame(out,columns='control TP TN FP FN recall specificity balanced'.split()))
    return p,st
def design(n,prev,rho,multiplicity,delta,discord=.3,m=1.25,noise=0):
    # Normal approximation to a paired correctness difference on one stratum.
    eff=n*prev/(1+(m-1)*rho)
    z=norm.isf(.025/multiplicity)
    signal=delta*(1-2*noise)
    cut=z*math.sqrt(discord/eff)
    sd=math.sqrt((discord-signal**2)/eff)
    power=norm.sf((cut-signal)/sd)+norm.cdf((-cut-signal)/sd)
    required=math.ceil(((z*math.sqrt(discord)+norm.ppf(.8)*math.sqrt(discord-signal**2))/signal)**2*(1+(m-1)*rho)/prev)
    return eff,1.96*.5/math.sqrt(eff),power,required
def plan():
    rows=[]
    for total,prev,rho,k,delta,noise in itertools.product([100,150,250,550],[.02,.1,.2,.5],[0,.3,.7],[1,3,10],[.1,.15],[0,.1]):
        new=total-50
        test=round(.6*new)
        rows.append([total,new,test,prev,rho,k,delta,noise,*design(test,prev,rho,k,delta,noise=noise)])
    save('power',pd.DataFrame(rows,columns='total new test prevalence ICC tests effect flip effective halfwidth power test_required'.split()))
def budget(st):
    b=st[st.arm=='V4-B2']
    rows=[]
    for new,models,(scenario,w,f,scale),arch in itertools.product([20,50,100,200,500],[3,10],[('low',1,.25,.8),('central',1.18,.5,1),('high',1.6,1,1.5)],list('ABCDEF')+['A0']):
        windows=math.ceil(w*new-1e-9)
        active=math.ceil(f*windows)
        calls={'A0':windows,'A':windows+active,'B':windows+active,'C':windows+2*active,'D':windows,'E':windows,'F':windows+active}[arch]
        n=calls*models
        for gpu,factor,rate in [('A100',1,9.59),('L4',2.5,2.73)]:
            hours=(n*b.seconds.sum()/177*scale*factor/3600+models*5/60)*1.25
            units=hours*rate
            rows.append([new,models,scenario,arch,gpu,windows,active,n,round(n*b.input_tokens.sum()/177*scale),round(n*b.output_tokens.sum()/177*scale),hours,units,units/new,units/(new*5*models)])
    save('budget',pd.DataFrame(rows,columns='documents models scenario architecture gpu windows active calls input_tokens output_tokens hours units units_doc units_position'.split()))
    save('resources',b[['model','windows','seconds','input_tokens','output_tokens','peak_GiB']])
if __name__=='__main__':
    p,s=audit()
    plan()
    budget(s)
