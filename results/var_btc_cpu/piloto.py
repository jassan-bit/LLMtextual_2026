"""Auditoría BTC. Python 3, numpy, pandas y scipy. Entradas locales, solo salida agregada.
python piloto.py DIRECTORIO_CON_CSV [DIRECTORIO_CON_LOGITS]
Ver README para procedencia y restricciones. El segundo directorio es opcional.
"""
from pathlib import Path
import sys, re, hashlib, json
import numpy as np
import pandas as pd
from scipy.signal import lfilter
from scipy.optimize import minimize
from scipy.stats import t, chi2, binomtest, norm
from scipy.special import xlogy, expit

def read(root, name, digest, **kw):
    p=root/name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==digest, name
    return pd.read_csv(p, **kw)

def panel(root):
    a=read(root,'daily_2020_2025.csv','29365e4453e209e1e217cf29136ecdc5eb1025066a7fe59f86d2bbeda4ceaec0').query("symbol=='BTCUSDT'").copy()
    a.index=pd.to_datetime(a.date,utc=True).dt.tz_localize(None)
    assert a.index.equals(pd.date_range('2020-01-01','2025-12-31')) and (a.complete==a.close.notna()).all()
    b=read(root,'observations.csv','5a0b29ed6e9d80ae619edd51a66984f20d7e62b576685df73f4501eb17496f46',parse_dates=['target_date','feature_date']).set_index('feature_date')
    assert b.index.is_unique and (b.target_date==b.index+pd.Timedelta(days=1)).all()
    both=pd.concat([a.close,b.last_close],axis=1).dropna()
    assert (both.close==both.last_close).all() and (a.close.dropna()>0).all()
    assert (b.last_low<=b[['last_close','last_open']].min(axis=1)).all() and (b.last_high>=b[['last_close','last_open']].max(axis=1)).all() and (b.last_volume>=0).all()
    d=read(root,'cobertura_diaria_btc.csv','bcd0d9ecbb16c9ebfdf6c24b1a4d430fa963368e46e1ea18e943d5bb9a9998ae',parse_dates=['fecha_objetivo_utc']).set_index('fecha_objetivo_utc')
    assert d.index.equals(pd.date_range('2023-01-01','2026-08-31'))
    assert set(d.index[d.cohorte_DL!='fuera_de_cohorte'])==set(b.target_date)
    cols='id_noticia id_version fuente_id uso_texto idioma texto_entregado titular primera_disponibilidad_verificada_utc cuerpo_completo_verificado sha256_version_textual'.split()
    c=read(root,'corpus_btc_v1.csv','5a2e4200ac4548329693d65cdfa608e9d8ff57b22b17a21d013c5e77d6298b9b',usecols=cols,low_memory=False)
    assert c.id_version.is_unique
    v=c[c.uso_texto.eq('texto_academico')].dropna(subset=['primera_disponibilidad_verificada_utc']).copy()
    v['stamp']=pd.to_datetime(v.primera_disponibilidad_verificada_utc,utc=True,format='mixed')
    v=v.sort_values(['stamp','id_version']).drop_duplicates('id_noticia')
    v['day']=v.stamp.dt.tz_localize(None).dt.floor('D')+pd.Timedelta(days=1)
    v=v[v.day.isin(d.index)]
    d['N']=v.groupby('day').size().reindex(d.index,fill_value=0)
    assert (d.N==d.historias_nuevas_con_traza_y_permiso_al_corte).all()
    print('market',len(a),a.close.isna().sum(),len(both),'corpus',len(c),c.id_noticia.nunique(),c.sha256_version_textual.nunique())
    print(v.groupby([v.day.dt.year,'fuente_id','idioma']).size())
    print(d.groupby(d.index.year)[['N','A_historia_nueva','A_texto']].sum())
    print('first by weekday',v[v.day.dt.year<2025].day.dt.dayofweek.value_counts().to_dict())
    print('source concentration', v.fuente_id.value_counts(normalize=True).to_dict())
    print('monthly range',d.groupby(d.index.to_period('M')).N.sum().groupby(lambda m:m.year).agg(['min','max']))
    # Solo el tramo continuo de desarrollo. El 24 de marzo de 2023 carece de cierre completo.
    u=v[v.day.dt.year<2025].copy()
    assert u.fuente_id.eq('OP').all() and u.texto_entregado.notna().all()
    words=set(read(root,'risk_lexicon.csv','98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880').term)
    def density(s):
        tokens=re.findall('[a-z]+',s.lower())
        return 1000*sum(w in words for w in tokens)/max(1,len(tokens))
    d['D']=u.groupby('day').texto_entregado.apply(lambda x:x.map(density).mean())
    d.loc[d.N.eq(0),'D']=0
    # Todas las variables de mercado se desplazan un día salvo la respuesta y.
    close=a.close.combine_first(b.last_close).asfreq('D')
    r=np.log(close).diff()*100
    print('available pairs',r.reindex(d.index).notna().groupby(d.index.year).sum().to_dict())
    z=pd.DataFrame(dict(ret=r,negative=r.clip(upper=0),absolute=r.abs(),squared=r*r,
        skew=r.rolling(30).skew(),kurt=r.rolling(30).kurt(),downside=r.clip(upper=0).pow(2).rolling(30).mean().pow(.5)))
    for k in (7,14,30):
        z['vol'+str(k)]=r.rolling(k).std()
    z['range']=(b.last_high-b.last_low)/b.last_open
    z['relative_volume']=b.last_volume/b.last_volume.reindex(z.index).rolling(30).mean()
    out=d.join(z.shift()).assign(y=r,volume=np.log1p(d.N)).loc['2023-04-01':'2024-12-31'].copy()
    assert out[['ret','y','volume','D']].notna().all().all()
    return out,u

def loss(y,q,p):
    return (y-q)*(p-(y<q).astype(float))

def cav(b,lag,X,q0):
    return lfilter([1],[1,-b[1]],b[0]+b[2]*np.abs(lag)+X@b[3:],zi=[b[1]*q0])[0]

def fit_cav(y,lag,X,n,p):
    q0=np.quantile(y[:n],p)
    scale=np.maximum(X[:n].std(0),1e-8)
    X=X/scale
    def obj(b):
        return loss(y[:n],cav(b,lag[:n],X[:n],q0),p).mean()
    bounds=[(-20,20),(0,.997),(-5,5)]+[(-5,5)]*X.shape[1]
    opts=[minimize(obj,[q0*(1-h),h,-.1]+[0]*X.shape[1],method='Powell',
            bounds=bounds,options=dict(xtol=1e-6,ftol=1e-8,maxiter=400)) for h in (.25,.8,.96)]
    ok=[o for o in opts if o.success and np.isfinite(o.fun)]
    if not ok: raise RuntimeError('CAViaR')
    best=min(ok,key=lambda x:x.fun)
    return cav(best.x,lag,X,q0),len(ok),max(o.fun for o in ok)-best.fun

def garch(y,n):
    def variance(b,s):
        mu,w,h,k,df=b
        return lfilter([1],[1,-k],np.r_[y[:n].var(),w+h*(s[:-1]-mu)**2])
    def nll(b):
        v=variance(b,y[:n])*(b[4]-2)/b[4]
        return -t.logpdf(y[:n],b[4],loc=b[0],scale=np.sqrt(v)).mean()
    fits=[minimize(nll,[0,.2,h,k,6],bounds=[(-5,5),(.00001,50),(0,.998),(0,.998),(2.05,150)],
            constraints={'type':'ineq','fun':lambda b:.999-b[2]-b[3]},method='SLSQP',
            options=dict(maxiter=500,ftol=1e-9)) for h,k in [(.08,.88),(.2,.6)]]
    b=min((f for f in fits if f.success and f.x[2]+f.x[3]<1),key=lambda f:f.fun).x
    return b[0],np.sqrt(variance(b,y)*(b[4]-2)/b[4]),b[4]


def backtest(y,q,p):
    h=(y<q).astype(int)
    def ll(a,b):
        return xlogy(a,a/(a+b))+xlogy(b,b/(a+b)) if a+b else 0
    k=h.sum()
    uc=2*(ll(k,len(h)-k)-k*np.log(p)-(len(h)-k)*np.log1p(-p))
    n00,n01,n10,n11=np.bincount(2*h[:-1]+h[1:],minlength=4)
    ind=2*(ll(n00,n01)+ll(n10,n11)-ll(n00+n10,n01+n11))
    X=np.column_stack([np.ones(len(h)-4),q[4:]]+[h[4-i:-i]-p for i in range(1,5)])
    e=h[4:]-p
    dq=e@X@np.linalg.lstsq(X,e,rcond=None)[0]/(p*(1-p))
    return [k,chi2.sf(uc,1),chi2.sf(ind,1),chi2.sf(ind+uc,2),chi2.sf(dq,np.linalg.matrix_rank(X)),np.maximum(q-y,0).sum()/max(1,k) if k else np.nan]

def paired(x,y):
    rng=np.random.default_rng(20261218)
    n=len(y)
    idx=((rng.integers(n,size=(5000,(n+13)//14,1))+np.arange(14))%n).reshape(5000,-1)[:,:n]
    gain=100*(1-y.mean()/x.mean())
    spread=100*(1-y[idx].mean(1)/x[idx].mean(1))
    return [gain,*np.percentile(spread,[2.5,97.5]),spread.std()*(norm.ppf(.95)+norm.ppf(.8))]

def experiment(z,u,folder=None):
    models={'M0':[],'M1':['volume'],'M1-D':['volume','D']}
    if folder:
        keys=list('MCLRU')
        raw=pd.read_csv(folder/'logits.csv')
        assert not raw.duplicated(['id_version','dimension']).any()
        score=raw.assign(value=expit(raw.z1-raw.z0)).pivot(index='id_version',columns='dimension',values='value')
        assert set(score.columns)==set(keys) and np.isfinite(raw[['z1','z0']]).all().all()
        selected=u[u.day.isin(z.index)]
        assert set(selected.id_version)==set(score.index) and score.notna().all().all()
        z=z.join(selected[['day','id_version']].join(score,on='id_version').groupby('day')[keys].mean())
        z.loc[z.N==0,keys]=0.
        assert z[keys].notna().all().all()
        models['M2']=['volume']+keys
    y=z.y.to_numpy()
    lag=z.ret.to_numpy()
    test=z.index.year==2024
    pred={}
    diagnostics=[]
    for month in range(1,13):
        ix=test & (z.index.month==month)
        n=np.flatnonzero(ix)[0]
        mu,s,df=garch(y,n)
        for p in [.05,.01]:
            def record(name,q):
                pred.setdefault((p,name),np.full(len(y),np.nan))[ix]=q[ix]
            record('GARCH-t',mu+s*t.ppf(p,df))
            for name,cols in models.items():
                q,ok,gap=fit_cav(y,lag,z[cols].to_numpy(),n,p)
                diagnostics.append((ok,gap))
                record(name,q)
    print('starts min / largest objective spread',np.min(diagnostics,0)[0],np.max(diagnostics,0)[1])
    print('test origins, days with new story',sum(test),sum(z.N[test]>0))
    for p in [.05,.01]:
        losses={}
        for name in ['GARCH-t',*models]:
            q=pred[p,name][test]
            assert np.isfinite(q).all()
            L=loss(y[test],q,p)
            losses[name]=L
            active=z.N[test].to_numpy()>0
            print(p,name,'QL all/active/inactive; hits uc ind cc dq excess',np.round([L.mean(),L[active].mean(),L[~active].mean(),*backtest(y[test],q,p)],6))
        for a,b in [('M0','M1'),('M1','M1-D'),('M1','M2'),('M1-D','M2'),('M0','M2')]:
            if b in losses:
                print(p,a,b,'gain, CI, approximate MDE',np.round(paired(losses[a],losses[b]),4))
    for p,op in [(.01,np.minimum),(.05,np.maximum)]:
        ordered=op(pred[.01,'M0'][test],pred[.05,'M0'][test])
        print('sensitivity ordered M0',p,paired(loss(y[test],ordered,p),loss(y[test],pred[p,'M1'][test],p)))
    for name in ['GARCH-t',*models]:
        print('crossings',name,sum(pred[.01,name][test]>pred[.05,name][test]))

if __name__=='__main__':
    assert np.allclose(loss(np.array([-1.,1.]),np.zeros(2),.05),[.95,.05])
    assert np.allclose(cav(np.array([-1.,.5,-.2]),np.array([-1.,2.]),np.empty((2,0)),-2),[-2.2,-2.5])
    experiment(*panel(Path(sys.argv[1])),Path(sys.argv[2]) if len(sys.argv)>2 else None)
