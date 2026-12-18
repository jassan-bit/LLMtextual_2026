"""Desde results/var_btc_cpu: python m0_m1_mc.py /ruta/daily_2020_2025.csv"""
from pathlib import Path
import hashlib, sys
import pandas as pd
import numpy as np
from piloto import loss,fit_cav,backtest,cav

def checked(path,sha):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha
    return pd.read_csv(path)

def panel(market):
    a=checked(market,'29365e4453e209e1e217cf29136ecdc5eb1025066a7fe59f86d2bbeda4ceaec0').query("symbol=='BTCUSDT'").copy()
    a.index=pd.to_datetime(a.date,utc=True).dt.tz_localize(None)
    assert a.index.is_unique and a.index.is_monotonic_increasing
    r=100*np.log(a.close.where(a.complete)).asfreq('D').diff()
    d=checked('gdelt/mc_calendario_mc.csv','405db1dcba81bf6ecece3cbc6d8206705929abd8a09a2a1797689cbc87ec961c')
    d.index=pd.to_datetime(d.dia_editorial)
    assert d.index.equals(pd.date_range('2023-01-01','2025-12-31'))
    counts=d.mc_unicos_30.loc['2024-04-22':'2025-12-30']
    z=pd.DataFrame({'n':counts,'weekend':(counts.index.dayofweek>=5).astype(float)})
    z.index+=pd.Timedelta(days=1)
    z['lag']=r.shift(1)
    z['y']=r
    z['logn']=np.log1p(z.n)
    z['fill']=np.log1p(z.n.astype(float).where(z.n.gt(0),z.n.where(z.n.gt(0)).expanding().median().shift()))
    assert len(z)==618 and z.notna().all().all()
    assert z.loc['2025-10-31','n']==0 and z.loc['2025-01-01','n']==2
    assert np.array_equal(z.y.values[:-1],z.lag.values[1:])
    return z

def gain(l0,l1):
    return 100*(1-l1.mean()/l0.mean())

def ci(l0,l1,size):
    rng=np.random.default_rng(20261218)
    n=len(l0)
    idx=((rng.integers(n,size=(5000,(n+size-1)//size,1))+np.arange(size))%n).reshape(5000,-1)[:,:n]
    return np.percentile(100*(1-l1[idx].mean(1)/l0[idx].mean(1)),[2.5,97.5])

def run(z):
    out=Path('mc_2025')
    out.mkdir(exist_ok=True)
    design={'M0':[],'M1':['logn'],'M1_mediana':['fill'],'M0_fds':['weekend'],'M1_fds':['weekend','logn']}
    alphas=[.05,.01]
    pred={}
    diag=[]
    test=(z.index.year==2025)
    assert test.sum()==365
    for month in range(1,13):
        ids=np.flatnonzero(test & (z.index.month==month))
        n=ids[0]
        assert z.index[n-1]<z.index[n] and n>=253
        # Los retornos futuros se excluyen incluso del vector entregado al optimizador.
        for name,cols in design.items():
            for p in alphas:
                q,ok,spread=fit_cav(z.y.to_numpy()[:n],z.lag.to_numpy()[:ids[-1]+1],z[cols].to_numpy()[:ids[-1]+1],n,p)
                diag.append([month,n,name,p,ok,spread])
                pred.setdefault((name,p),np.full(len(z),np.nan))[ids]=q[ids]
        print(month,flush=True)
    pd.DataFrame(diag,columns=['mes','entrenamiento','modelo','alfa','inicios_validos','rango_objetivo']).to_csv(out/'ajustes.csv',index=False)
    y=z.y.to_numpy()[test]
    q={k:v[test] for k,v in pred.items()}
    assert all(np.isfinite(v).all() for v in q.values())
    metrics=[];pairs=[];blocks=[];periods=[]
    for p in alphas:
        L={}
        for name in design:
            point=q[name,p]
            L[name]=loss(y,point,p)
            sorted_q=(np.minimum if p==.01 else np.maximum)(q[name,.01],q[name,.05])
            L[name+'_orden']=loss(y,sorted_q,p)
            metrics.append([name,p,len(y),L[name].mean(),*backtest(y,point,p),sum(q[name,.01]>q[name,.05])])
        for a,b in [('M0','M1'),('M0','M1_mediana'),('M0_fds','M1_fds'),('M0_orden','M1_orden')]:
            l0,l1=L[a],L[b]
            pairs.append([a,b,p,gain(l0,l1),*ci(l0,l1,14)])
        for size in [7,14,28]:
            blocks.append([p,size,*ci(L['M0'],L['M1'],size)])
        for label,indices in [('T'+str(i),z.index[test].quarter==i) for i in range(1,5)]+[('N positivo',z.n.to_numpy()[test]>0)]:
            a,b=L['M0'][indices],L['M1'][indices]
            periods.append([p,label,len(a),a.mean(),b.mean(),gain(a,b)])
    for file,rows,cols in [
        ('metricas',metrics,'modelo alfa n QL excepciones p_UC p_ind p_CC p_DQ exceso_medio cruces'),
        ('ganancias',pairs,'base ampliado alfa ganancia_pct inferior superior'),
        ('bloques',blocks,'alfa bloque inferior superior'),
        ('periodos',periods,'alfa periodo n QL_M0 QL_M1 ganancia_pct')]:
        frame=pd.DataFrame(rows,columns=cols.split())
        frame.to_csv(out/(file+'.csv'),index=False,float_format='%.10g')
        print(frame.to_string(index=False))
if __name__=='__main__':
    assert np.allclose(loss(np.array([-1.,1.]),np.zeros(2),.05),[.95,.05])
    assert np.allclose(cav(np.array([-1.,.5,-.2]),np.array([-1.,2.]),np.empty((2,0)),-2),[-2.2,-2.5])
    run(panel(sys.argv[1]))
