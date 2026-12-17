"""Independent artificial families only. No transformer or document inputs."""
from time import perf_counter
import numpy as np,pandas as pd
from scipy.special import expit
from sklearn.metrics import cohen_kappa_score,f1_score
from src.feasibility.stress import stable_fit,ordinal,predict_heads,temperature,calibrated
from pathlib import Path
OUT=Path('results/oev2')
def sample(seed,n,mode='base',e=1):
    r=np.random.default_rng(seed)
    x=(.65**.5*r.normal(size=(n,1,4))+.35**.5*r.normal(size=(n,e,4))).reshape(-1,4)
    if mode=='shift':x[:,0]+=1.2
    z=x[:,1]+.65*x[:,2]+.45*np.sin(2*x[:,0])+r.logistic(size=len(x))
    cut={'shift':[.1,1.2,2.5],'rare':[-1,1.5,4],'balanced':[-1.3,0,1.3]}.get(mode,[-.9,.25,1.25])
    offset={'high_NE':-2,'low_NE':2,'balanced':1.7}.get(mode,.2)
    y=np.where(r.random(len(x))<expit(x[:,0]-.4*x[:,3]+offset),np.digitize(z,cut),-1)
    miss=np.zeros(n,bool)
    if mode=='contradiction':y[r.random(len(y))<.25]=-1
    if mode=='extraction':
        miss=r.random(n)<.15;idx=r.random(len(y))<.15;x[idx]=r.normal(size=x[idx].shape)
    return x,y.reshape(n,e).max(1),miss
def distribution(q):
    if q.ndim!=2 or q.shape[1]!=4 or not np.isfinite(q).all() or np.any((q<0)|(q>1)) or (np.diff(q,axis=1)>1e-12).any():raise ValueError('tails')
    return -np.diff(np.column_stack([np.ones(len(q)),q,np.zeros(len(q))]))
def rule(q,policy):
    p=distribution(q)
    if policy=='V2':
        g=p.argmax(1)
        return g-1,p.max(1)
    return (q>=.5).sum(1)-1,abs(q-.5).min(1)
def verify(tails,ids,valid,threshold,reason=''):
    if not 0<=threshold<=1 or len(ids)!=len(tails) or len(set(ids))!=len(ids) or len(valid)!=len(ids) or not all(valid) or not len(ids):return 'invalid',None
    distribution(tails)
    Q=tails.max(0,keepdims=True);g,c=rule(Q,'V2')
    if c[0]<threshold:return 'review',None
    if g[0]<0:return ('NE',reason) if reason.strip() else ('review',None)
    return int(g[0]),ids[int(tails[:,g[0]].argmax())]
def tune(q,y):
    g,c=rule(q,'V2')
    def cost(t):return np.where(c>=t,g!=y,.50).mean()
    return min((t for t in np.arange(0,.81,.02) if (c>=t).mean()>=.8),key=cost)
def evaluate(y,q,missing,policy,threshold,curves,bins,tag):
    p=distribution(q);g,c=rule(q,policy);ok=~missing
    order=np.flatnonzero(ok)[np.argsort(-c[ok],kind='stable')]
    risks=(g[order]!=y[order]).cumsum()/np.arange(1,len(order)+1)
    for f in range(1,11):
        k=round(len(order)*f/10);curves.append([*tag,f/10,risks[k-1]])
    prob=p.max(1);hit=(p.argmax(1)==y+1)
    err=0
    for j in range(10):
        idx=ok&(np.minimum((10*prob).astype(int),9)==j)
        if idx.any():
            err+=abs((prob[idx]-hit[idx]).sum())
            bins.append([*tag,j,idx.sum(),prob[idx].sum(),hit[idx].sum()])
    out=[]
    for setting in ('native','matched','full','common_mode'):
        if setting=='common_mode':
            g,c=rule(q,'V2')
            order=np.flatnonzero(ok)[np.argsort(-c[ok],kind='stable')]
            risks=(g[order]!=y[order]).cumsum()/np.arange(1,len(order)+1)
        keep=ok&(c>=threshold) if setting=='native' else np.zeros(len(y),bool)
        if setting!='native':keep[order[:round(.7*len(y)) if setting in ('matched','common_mode') else len(order)]]=True
        pred=np.where(keep,g,-9)
        num=keep&(y>=0)&(g>=0)
        kappa=cohen_kappa_score(y[num],g[num],labels=range(4),weights='quadratic') if len(np.unique(y[num]))>1 else np.nan
        neg=y==-1
        out.append(dict(ne_hit=(pred[neg]==-1).mean(),grade_hit=(pred[~neg]==y[~neg]).mean(),proxy=.5*((pred[neg]==-1).mean()+(pred[~neg]==y[~neg]).mean()),setting=setting,NE=(y==-1).mean(),coverage=keep.mean(),invalid=missing.mean(),accuracy=(g[keep]==y[keep]).mean(),penalized=(pred==y).mean(),
           macroF1=f1_score(y,pred,labels=range(-1,4),average='macro',zero_division=0),
           balanced=np.mean([(pred[y==v]==v).mean() for v in np.unique(y)]),mae=abs(g[num]-y[num]).mean() if num.any() else np.nan,ordinal_n=num.sum(),qwk=kappa,
           brier=((p[ok]-np.eye(5)[y[ok]+1])**2).sum(1).mean(),ece=err/ok.sum(),risk=(g[keep]!=y[keep]).mean(),aurc=risks.mean(),threshold=threshold,monotone=True))
    return out
def run():
    rows=[];curves=[];bins=[];fail=[]
    for n in (60,200,800):
      for seed in range(10):
        base=600000+n*100+seed*10000
        x,y,_=sample(base,n);cal,t,_=sample(base+1,200);v,a,_=sample(base+2,200)
        for noisy in (False,True):
            train=y.copy()
            if noisy:
                rng=np.random.default_rng(base+3);m=rng.random(n)<.15;train[m]=rng.integers(-1,4,m.sum())
            if len(set(train))<5:
                fail.append([n,seed,noisy,'missing grade']);continue
            models={};time={}
            for name in ('CLM-logit','CLM-probit','CORAL'):
                start=perf_counter();models[name]=ordinal(x,train,name);time[name]=perf_counter()-start
            start=perf_counter();w=stable_fit(x,train,base)
            time['CORN']=perf_counter()-start;models['CORN']=lambda z:np.cumprod(predict_heads(z,w),1)
            T=temperature(predict_heads(cal,w),t)
            models['V1']=models['V2']=lambda z:np.cumprod(calibrated(predict_heads(z,w),T),1)
            time['V1']=perf_counter()-start
            threshold=tune(models['V2'](v),a);time['V2']=perf_counter()-start
            for i,mode in enumerate(['noise'] if noisy else ['base','balanced','high_NE','low_NE','rare','contradiction','extraction','shift','multi']):
                z,b,miss=sample(base+10+i,1000,mode,3 if mode=='multi' else 1)
                for name,f in models.items():
                    start=perf_counter();q=f(z).reshape(1000,-1,4).max(1);rule(q,name);ms=1000*(perf_counter()-start)
                    for row in evaluate(b,q,miss,name,{'V1':.10,'V2':threshold}.get(name,0),curves,bins,[n,seed,mode,name]):
                        rows.append(dict(n=n,seed=seed,mode=mode,model=name,train_s=time[name],ms1000=ms,**row))
    d=pd.DataFrame(rows);d.to_csv(OUT/'synthetic.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    d.groupby(['n','mode','model','setting']).mean(numeric_only=True).drop(columns='seed').to_csv(OUT/'metrics.csv',float_format='%.6f')
    keys=['n','seed','mode','model']
    pd.DataFrame(curves,columns=keys+['fraction','risk']).query("n==800 and mode=='base'").groupby(['model','fraction']).risk.mean().to_csv(OUT/'curves.csv')
    pd.DataFrame(bins,columns=keys+['bin','nobs','confidence','correct']).query("n==800 and mode=='base'").groupby(['model','bin'])[['nobs','confidence','correct']].sum().to_csv(OUT/'bins.csv')
    pd.DataFrame(fail,columns=['n','seed','noise','reason']).to_csv(OUT/'failures.csv',index=False)
if __name__=='__main__':run()
