"""Finite identification via integer counts, no synthetic predictions or assignments."""
from pathlib import Path
import itertools as it
import pandas as pd,numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import csr_matrix
D=Path(__file__).resolve().parent
T=D/'tables'
def read(s):return pd.read_csv(D.parent/'e2_diagnostic'/(s+'.csv'))
def save(name,data):
    data.to_csv(T/(name+'.csv'),index=False,float_format='%.10g',na_rep='NA')
    (T/(name+'.tex')).write_text(data.to_latex(index=False,float_format='%.4f',escape=True,na_rep='NA'))
def solve(panel='FULL'):
    panels=['CLEAN','DOMAIN','FULL'][:['CLEAN','DOMAIN','FULL'].index(panel)+1]
    def diff(df,p):
        x=df.loc[p]
        return x if p=='CLEAN' else x-df.loc[panels[panels.index(p)-1]]
    arms=['V4-B1','V4-B2']
    models=['B1','B2','B3']
    strata=read('strata').query("grouping=='dim'").set_index(['panel','arm','level','model']).sort_index()[['TP','TN','FP','FN','grade_hits']]
    shared=read('shared').set_index(['panel','arm','dim']).sort_index()
    cnt=pd.read_csv(T/'control_calls.csv').set_index(['panel','dim']).sort_index()
    ctr=pd.read_csv(D.parent/'e2_postrun/paired_controls.csv').pivot(index=['panel','control'],columns='metric',values='estimate').sort_index()
    pairs=read('common_pairs').set_index(['panel','left','right']).sort_index().pairs
    # For B2, 0=NE, 1=wrong numeric, 2=exact numeric. For B1 all calls are numeric.
    cells=[]
    for p in panels:
        for k in 'MCLRU':
            c=diff(cnt,p).loc[k]
            for d,r in it.product(range(2),repeat=2):
                n=[c.n-c.D-c.R+c.both,c.R-c.both,c.D-c.both,c.both][2*d+r]
                if n:
                    for y in (0,1):
                        for v in it.product(range(2+y),repeat=3):
                            cells.append((p,k,d,r,y,*v))
    data=pd.DataFrame(cells,columns=list('pkdryabc'))
    Y=data.y.values.astype(bool)
    P=data[list('abc')].values
    G=P>0
    hit=np.where(Y[:,None],P==2,P==0)
    dc=data.d.values.astype(bool);rc=data.r.values.astype(bool)
    rows=[];rhs=[]
    def add(mask,n):
        if not mask.any() and n==0:return
        rows.append(mask.astype(float));rhs.append(n)
    for p in panels:
        use=data.p.values==p
        for col,key in [(dc,'dictionary_presence'),(rc,'rule_presence')]:
            add(use&col&Y,diff(ctr,p).loc[key,'TP'])
        for i,j in it.combinations(range(3),2):
            add(use&Y&G[:,i]&G[:,j],diff(pairs,p).loc[(models[i]+'/V4-B2',models[j]+'/V4-B2')])
        for k in 'MCLRU':
            sel=use&(data.k.values==k)
            c=diff(cnt,p).loc[k]
            for cond,n in [(sel,c.n),(dc&sel,c.D),(rc&sel,c.R),(dc&rc&sel,c.both)]:add(cond,n)
            s=diff(shared,p).loc['V4-B2',k]
            add(sel&~hit.any(axis=1),s.all_wrong)
            for i,m in enumerate(models):
                v=diff(strata,p).loc['V4-B2',k,m]
                if i==0:add(sel&Y,v.TP+v.FN)
                add(sel&Y&G[:,i],v.TP)
                add(sel&~Y&G[:,i],v.FP)
                add(sel&Y&hit[:,i],v.grade_hits)
                add(sel&~hit[:,i]&(hit.sum(1)==2),s[m+'_only'])
    lc=LinearConstraint(csr_matrix(rows),rhs,rhs)
    def opt(a):
        z=milp(a.astype(float),integrality=np.ones(len(Y)),bounds=Bounds(0,np.inf),constraints=lc,options={'mip_rel_gap':0.0})
        if not z.success:raise ValueError(z.message)
        return z.fun
    def limits(a):return [opt(a),-opt(-a.astype(float))]
    perf=read('performance').query('panel==@panel')
    pos=int(perf.iloc[0].TP+perf.iloc[0].FN);neg=int(perf.iloc[0].FP+perf.iloc[0].TN)
    out=[];oracles=[]
    def assess(name,x,base,tag):
        w=Y.astype(float)/(2*pos)-(~Y).astype(float)/(2*neg)
        bounds=limits(w*x)
        vals=[*limits(x&Y),*limits(x&~Y),.5+bounds[0],.5+bounds[1]]
        out.append([panel,tag,name,pos,neg,*vals,*limits(~x&base&~Y),*limits(~x&base&Y),*limits(x&~base&Y),*limits(x&~base&~Y)])
    ones=np.ones(len(Y),bool)
    for i,m in enumerate(models):
        for a,base in [('B1',ones),('B2',G[:,i])]:
            for name,c in [('C6',dc),('C7',rc)]:
                for op,x in [('AND',base&c),('OR',base|c)]:
                    assess(name+'-'+op,x,base,m+'/'+a)
    for a,mat in [('B1',np.ones_like(G)),('B2',G)]:
        for threshold in (2,3):
            assess('C8-'+str(threshold),mat.sum(1)>=threshold,mat[:,0],'ALL/'+a)
    # Selector chooses an available correct label with hindsight. B1 can always supply a positive gate.
    for name,v in [('B2_exact',hit.any(1)),('B2_grade',Y&hit.any(1)),('B2_NE',~Y&hit.any(1)),('B2_detect',(G==Y[:,None]).any(1)),('six_detect',Y|~G.all(1)),('six_plus_controls_detect',Y|~G.all(1)|~dc|~rc)]:
        oracles.append([panel,name,*limits(v)])
    # Exact union of B1 correct positions by dimension and disjoint cohort.
    # For six outputs, Frechet over the intersection with B2 on the numeric stratum.
    lo=hi=incmin=incmax=0;b1total=0
    for p,k in it.product(panels,'MCLRU'):
        h=diff(shared,p).loc['V4-B1',k]
        a=int(h.comparable-h.all_wrong);b1total+=a
        t=diff(strata,p).loc['V4-B1',k,'B1']
        sel=(data.p.values==p)&(data.k.values==k)
        low,high=limits(sel&Y&hit.any(1))
        lo+=max(a,low);hi+=min(t.TP,a+high);incmin+=max(0,a-high);incmax+=min(a,t.TP-low)
    oracles.extend([[panel,'B1_exact',b1total,b1total],[panel,'six_grade_outer',lo,hi],[panel,'six_exact_outer',oracles[0][2]+incmin,oracles[0][3]+incmax]])
    return out,oracles
if __name__=='__main__':
    x=[];o=[]
    for p in ['CLEAN','DOMAIN','FULL']:
        a,b=solve(p);x.extend(a);o.extend(b)
    f=pd.DataFrame(x,columns='panel base rule pos neg TP_lo TP_hi FP_lo FP_hi BA_lo BA_hi FP_fixed_lo FP_fixed_hi TP_lost_lo TP_lost_hi FN_fixed_lo FN_fixed_hi TN_lost_lo TN_lost_hi'.split())
    save('limits',f)
    save('selectors',pd.DataFrame(o,columns=['panel','target','lower','upper']))
