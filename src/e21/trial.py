"""Pure simulation, independent train/calibration/validation/test per seed."""
from pathlib import Path
from time import perf_counter as clock
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd
from scipy.special import expit,ndtri,softmax
from scipy.stats import ttest_1samp
from sklearn.linear_model import LogisticRegression
from src.oev2.experiment import ordinal,stable_fit,predict_heads,temperature,calibrated,distribution,rule,tune
OUT=Path('results/e21')
def data(seed,n,p=.4,mode='base'):
    r=np.random.default_rng(seed)
    u=r.normal(size=(n,1,2))
    if mode=='time':
        for i in range(1,n):u[i]=.9*u[i-1]+np.sqrt(.19)*u[i]
    z=(.7*u+np.sqrt(.51)*r.normal(size=(n,5,2))).reshape(-1,2)
    y=np.where(z[:,0]<ndtri(p),-1,np.digitize(z[:,1],[-.675,0,.675] if mode!='rare' else [1,1.7,2.4]))
    if mode=='noise':
        m=r.random(len(y))<.2;y[m]=r.integers(-1,4,m.sum())
    x=z+r.normal(size=z.shape)*(.97 if mode=='error' else .53)
    if mode=='shift':x=x*[.5,-.5]+[.8,.3]
    # Two candidate evidence spans with shared reliability and observed contradiction flags
    a=r.normal(size=(len(y),1))+r.normal(size=(len(y),2))
    b=r.random(a.shape)<(.65 if mode=='conflict' else .18)
    if mode=='missing':a[r.random(a.shape)<.65]=-8
    ok=r.random(a.shape)<expit(.7+a-2.8*b)
    return x,y,a,b,ok
def validity(a,b,ok,full):
    def design(a,b):return np.c_[a.ravel(),b.ravel()*full]
    fit=LogisticRegression().fit(design(a,b),ok.ravel())
    return lambda a,b:fit.predict_proba(design(a,b))[:,1].reshape(a.shape)
def prevalence(y):
    return ((y.reshape(-1,5)<0).sum(0)+.5)/(len(y)//5+1)
def utility(p,q,pi):
    pi=np.asarray(pi).reshape(-1)
    if not ((pi>0)&(pi<1)).all():raise ValueError('no overlap')
    return np.c_[p[:,0]/(2*pi),p[:,1:]*q[:,None]/(2*(1-pi[:,None]))]
def decide(p,v,pi,ids=('S001','S002'),cost=None):
    idx=v.argmax(1);u=utility(p,v.max(1),pi)
    g=u.argmax(1);best=u.max(1)
    # Secondary decision at fixed perfect-review value in unit accuracy, cost per referral
    review=np.zeros(len(g),bool) if cost is None else p[np.arange(len(g)),g]*np.where(g,v.max(1),1)<1-cost
    return g-1,best,np.where(g,np.asarray(ids)[idx],''),review
def pool(t,kind):
    if kind=='max':return t.max(1)
    if kind=='or':return 1-np.prod(1-t,axis=1)
    if kind=='attention':return (softmax(3*t[:,:,:1],axis=1)*t).sum(1)
    if kind=='mixture':return t.mean(1)
    raise ValueError(kind)
def ratio(a,b):return np.divide(a,b,out=np.full(np.shape(a),np.nan),where=np.asarray(b)>0)
def metrics(y,g,p,ok,keep,conf):
    n=len(y);k=np.arange(n);hit=(y==g);valid=hit&((g<0)|ok)
    h=np.bincount((y+1)*6+np.where(keep,g+1,5),minlength=30).reshape(5,6)
    d=np.diag(h);a=h.sum(1);b=h.sum(0)[:5]
    pr=ratio(d,b);rec=ratio(d,a)
    w=h[1:,1:5];dist=np.subtract.outer(np.arange(4),np.arange(4))**2
    ss=ratio((valid&keep&(y>=0)).reshape(-1,5).sum(0),(y>=0).reshape(-1,5).sum(0))
    ne=ratio((valid&keep&(y<0)).reshape(-1,5).sum(0),(y<0).reshape(-1,5).sum(0))
    c=p.max(1);bins=np.minimum((c*10).astype(int),9)
    risk=1-valid[(-conf).argsort(kind='stable')].cumsum()/(k+1)
    out=dict(Sproxy=((ss+ne)/2).mean(),penalized=d.sum()/n,BA=rec.mean(),macroF1=ratio(2*d,a+b).mean(),
      microF1=2*d.sum()/(n+b.sum()),numeric=ratio(d[1:].sum(),a[1:].sum()),joint=ss.mean(),
      MAE=ratio((w*np.sqrt(dist)).sum(),w.sum()),RMSE=np.sqrt(ratio((w*dist).sum(),w.sum())),
      QWK=1-ratio((w*dist).sum()*w.sum(),w.sum(1)@dist@w.sum(0)),
      Brier=((p-np.eye(5)[y+1])**2).sum(1).mean(),ECE=abs(np.bincount(bins,weights=c-(p.argmax(1)==y+1))).sum()/n,
      NLL=-np.log(p[k,y+1].clip(1e-15)).mean(),coverage=keep.mean(),review=1-keep.mean(),
      risk=1-ratio((valid&keep).sum(),keep.sum()),AURC=risk.mean(),fidelity=ratio((ok&keep&(g>=0)).sum(),(keep&(g>=0)).sum()),
      norm_error=abs(p.sum(1)-1).max())
    for j,name in enumerate(['NE','0','1','2','3']):out['P'+name]=pr[j];out['R'+name]=rec[j]
    return {k:float(v) for k,v in out.items()},risk
def run(seed):
    rows=[];plots=[]
    for group,n,rate,noise in [(str(i),160,i/100,'base') for i in (5,10,20,40,60,80,95)]+[('small',32,.4,'base'),('noise',160,.4,'noise')]:
        base=91000000+seed*10000+int(rate*100)*50+(n==32)*30+(noise=='noise')*20
        x,y,*rest=data(base,n,rate,noise)
        cal,t,*_=data(base+1,80,rate);val,u,*_=data(base+2,80,rate)
        models={}
        for key in ['CLM-logit','CLM-probit','CORAL']:
            start=clock();f=ordinal(x,y,key);models[key]=(f,clock()-start)
        start=clock();w=stable_fit(x,y,base)
        raw=lambda z:np.cumprod(predict_heads(z,w),1)
        models['CORN']=(raw,clock()-start)
        T=temperature(predict_heads(cal,w),t)
        fixed=lambda z:np.cumprod(calibrated(predict_heads(z,w),T),1)
        threshold=tune(fixed(val),u)
        models['V1']=models['V2']=(fixed,clock()-start)
        no=validity(*rest,False);yes=validity(*rest,True);models['V3']=(fixed,clock()-start)
        for m,mode in enumerate(['base']+('rare conflict error missing shift time hot prior multi'.split() if group=='40' else [])):
            z,b,a,r,ok=data(base+3+m,300,rate,mode)
            alt=z+np.random.default_rng(base+19).normal(0,.6,z.shape)
            pi=np.tile(prevalence(y),300)
            if mode=='prior':pi=(pi+.32).clip(.02,.98)
            masks=np.ones(len(b),bool);k=np.arange(len(b))
            scenario=group if not m else mode
            def record(key,setting,p,g,conf,mask,j,start,fit):
                elapsed=clock()-start
                vals,risk=metrics(b,g,p,ok[k,j],mask,conf)
                rows.append(dict(seed=seed,scenario=scenario,model=key,setting=setting,fit_s=fit,predict_ms=elapsed*1000,**vals))
                if scenario=='40' and setting=='native':
                    c=p.max(1)
                    for l in range(10):
                        keep=np.minimum((10*c).astype(int),9)==l
                        plots.append([seed,key,l+1,risk[(l+1)*150-1],keep.sum(),c[keep].sum(),(p.argmax(1)[keep]==b[keep]+1).sum()])
            for name,(f,fit) in models.items():
                start=clock();q=f(z)
                if mode=='multi':
                    joint=np.stack([q,f(alt)],1);q=pool(joint,'max')
                p=distribution(q)
                if mode=='hot':
                    p=softmax(3*np.log(p.clip(1e-12)),1);q=(1-p.cumsum(1)[:,:4]).clip(0,1)
                vv=yes(a,r);idx=vv.argmax(1)
                sg,sc,_,_=decide(p,vv,pi)
                elapsed=clock()-start
                g,c=rule(q,'V2' if name=='V2' else 'V1')
                j=k*0;mask=c>=dict(V1=.1,V2=threshold).get(name,0)
                if name=='V3':g,c,j,mask=sg,sc,idx,masks
                for setting,gg,cc,keep,jj in [('native',g,c,mask,j),('mode',p.argmax(1)-1,p.max(1),masks,k*0),
                    ('70',g,c,(-c).argsort().argsort()<1050,j),('utility',sg,sc,masks,idx)]:
                    record(name,setting,p,gg,cc,keep,jj,clock()-elapsed,fit)
                if mode=='multi':
                    for how in ['or','attention','mixture','max']:
                        start=clock();pp=distribution(pool(joint,how));gg,cc,_,_=decide(pp,vv,pi)
                        record(name,how,pp,gg,cc,masks,idx,start,fit)
            if scenario=='40':
                for code in ['A0','A1','A2','A3','A4','A5','A6','A7','noCal','flat','first','noValid','noBoth']:
                    start=clock()
                    pp=distribution((raw if code in ('A0','A1','A2','noCal') else fixed)(z))
                    if code=='A0':
                        pp[:,0]=0;pp/=pp.sum(1,keepdims=True)
                    vv=np.ones_like(a) if code in ('A0','A1','noValid','noBoth') else (no if code in ('A2','A3','A4') else yes)(a,r)
                    if code not in ('A7','noCal','flat','noValid','noBoth') or code=='first':vv=vv[:,:1]
                    prior=.5 if code in ('A0','A1','A2','A3','flat','noBoth') else pi
                    gg,cc,_,rev=decide(pp,vv,prior,cost=.55 if code in ('A6','A7') else None)
                    record(code,'ablation',pp,gg,cc,~rev,vv.argmax(1),start,models['V3'][1])
    return rows,plots
def summary(df):
    from scipy.stats import binomtest
    t=df.query("setting=='ablation'").pivot(index='seed',columns='model',values='Sproxy')
    t['full']=df.query("scenario=='40' and model=='V3' and setting=='native'").sort_values('seed').Sproxy.values
    r=np.random.default_rng(708);out=[]
    pairs=[('A%d'%i,'A%d'%(i-1)) for i in range(1,8)]+[('full',s) for s in ('noCal','flat','first','noValid','A7')]
    for a,b in pairs+[('interaction','prior*validity')]:
        d=(t[a]-t[b] if a!='interaction' else t.full-t.flat-t.noValid+t.noBoth).values
        lo,hi=np.quantile(r.choice(d,(10000,len(d))).mean(1),[.025,.975])
        p=binomtest(int((d>0).sum()),int((d!=0).sum())).pvalue if d.any() else 1
        out.append([a,b,d.mean(),d.std(ddof=1),lo,hi,p])
    o=pd.DataFrame(out,columns='new old mean sd low high sign'.split()).sort_values('sign')
    o['Holm']=(o.sign*np.arange(len(o),0,-1)).cummax().clip(upper=1)
    o.to_csv(OUT/'effects.csv',index=False)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as ex:res=list(ex.map(run,range(20)))
    df=pd.DataFrame(sum([a for a,b in res],[]))
    df.to_csv(OUT/'runs.csv.gz',index=False,float_format='%.7g',compression={'method':'gzip','mtime':0})
    grp=df.groupby(['scenario','model','setting'])
    grp.mean(numeric_only=True).drop(columns='seed').assign(undefined=20-grp.Sproxy.count()).to_csv(OUT/'means.csv',float_format='%.6g')
    pd.DataFrame(sum([b for a,b in res],[]),columns='seed model decile risk n conf hits'.split()).groupby(['model','decile']).agg(dict(risk='mean',n='sum',conf='sum',hits='sum')).to_csv(OUT/'curves.csv')
    summary(df)
