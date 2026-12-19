"""Inventario UTC y sensibilidad de la cola de 2025. No recalcula CAViaR."""
from pathlib import Path
import sys,numpy as np,pandas as pd,hashlib
out=Path(__file__).resolve().parent
root=out.parent
sys.path.insert(0,str(root))
from auditoria_limite.auditar import data,archive,row,tables
assert __debug__
def save():
    for k,v in tables.items():
        pd.DataFrame(v).to_csv(out/(k+'.csv'),index=False,float_format='%.11g')
def load(p,h):
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
    return pd.read_csv(p)
def calendar():
    a=load('market.csv','29365e4453e209e1e217cf29136ecdc5eb1025066a7fe59f86d2bbeda4ceaec0').query("symbol=='BTCUSDT'").copy()
    a.index=pd.to_datetime(a.date,utc=True).dt.tz_localize(None)
    assert a.index.equals(pd.date_range('2020-01-01','2025-12-31'))
    valid=a.complete & a.minutes.eq(1440)&a.invalid_close_times.eq(0)&a.close.gt(0)&np.isfinite(a.close)
    assert valid.equals(a.complete)
    price=a.close.where(valid)
    r=100*np.log(price).diff();lag=r.shift()
    usable=r.notna()&lag.notna()
    assert (usable==valid.rolling(3).sum().eq(3)).all()
    for year,h in a.groupby(a.index.year):
        ix=h.index
        row('calendario','anio dias cierres_validos incompletos retornos pares_retorno_rezago',year,len(ix),valid[ix].sum(),(~valid[ix]).sum(),r[ix].count(),usable[ix].sum())
    intervals=[]
    for _,v in price.dropna().groupby((~valid).cumsum()[valid]):
        lo,hi=v.index.min(),v.index.max()
        row('tramos','inicio fin cierres pares_contiguos',lo.date(),hi.date(),len(v),max(len(v)-2,0))
        intervals.append((lo,hi))
    delta=pd.Timedelta(days=1)
    for mode,periods in [('continuo',[intervals[-1]]),('reinicio',intervals),('reparacion_hipotetica',[(a.index[0],a.index[-1])])]:
        for minimum in [253,365,730,1000]:
            batches=[]
            for start,end in periods:
                train=start+2*delta
                first=pd.offsets.MonthBegin().rollforward(train+minimum*delta)
                for origin in pd.date_range(first,end,freq='MS'):
                    stop=min(end,origin+pd.offsets.MonthEnd(0))
                    num=(origin-train).days;days=(stop-origin).days+1
                    assert num>=minimum and origin>train
                    if mode!='reparacion_hipotetica':
                        assert usable.loc[train:stop].all()
                        X=np.column_stack([np.ones(num),lag.loc[train:origin-delta].abs()])
                        assert len(X)==num and np.linalg.matrix_rank(X)==2
                    batches.append((origin,days))
                    if minimum==253:
                        row('origenes','escenario primer_par corte primer_objetivo ultimo_objetivo pares_previos n_objetivos',mode,train.date(),(origin-delta).date(),origin.date(),stop.date(),num,days)
            size=sum(n for _,n in batches)
            before=sum(n for t,n in batches if t.year<2025)
            row('ventanas','escenario minimo_pares primer_objetivo meses dias_hasta_2025 antes_2025 en_2025 esperadas_5 esperadas_1',mode,minimum,str(batches[0][0].date()) if batches else 'ninguno',len(batches),size,before,size-before,size*.05,size*.01)
    return r
def auditlog():
    logs=load(root/'exploratorio/ajustes.csv','7439324cb0b46a7ca8230cd6aad904204da37e921c6c9a07aea830bad726ce7d').query("modelo=='M0'")
    p=load(root/'exploratorio/perfil.csv','835c6bf0f7df3d7ac410641ac865a0f5eed98b3c54fadff04e0fed771920ac94').query("modelo=='M0'")
    assert len(logs)==24 and len(p)==120
    assert list(logs.mes)==list(pd.period_range('2025-01','2026-12',freq='M').astype(str))
    for h in logs.itertuples():
        k=pd.Timestamp(h.mes+'-01')
        g=p[p.mes==h.mes].sort_values(['objetivo','rho'])
        assert set(g.rho)=={0,.5,.8,.9,.95}
        assert (k-pd.Timestamp('2024-04-23')).days==h.n and h.rho==g.rho.iloc[0]
        assert np.isclose(g.objetivo.iloc[0],h.objetivo) and h.dias==min(k.days_in_month,(pd.Timestamp('2026-12-18')-k).days+1)
    assert logs.dias.sum()==717
def params(x):
    x=np.sort(x);u=x.mean()
    l2=x@np.linspace(-1,1,len(x))/len(x)
    assert np.isclose(l2,abs(x[:,None]-x).sum()/(2*len(x)*(len(x)-1)))
    shape=2-u/l2;scale=u*(1-shape)
    assert shape<1 and scale>0
    m=1+scale*(np.expm1(shape*np.log(5))/shape if abs(shape)>1e-10 else np.log(5))
    return shape,scale,m
def tail(r):
    z=data()
    np.testing.assert_allclose(z['y'][:365],r.loc['2025'].values,atol=1e-11,rtol=0)
    prev=archive('CAViaR_BTC_exploratorio_717.npz','9c16485c8ab816d91d1a11e65a1a09540dd513b00f9a3596ce6fc55a8c0a2ddc')
    for model,q in [('M0',prev['M0']),('M2-L',prev['M2-L']),('AS_M2-L',z['q'])]:
        Q=q[:365]
        assert (Q[:,1]<Q[:,0]).all() and Q.max()<0
        ix=np.flatnonzero(z['y'][:365]<Q[:,0])
        x=z['y'][ix]/Q[ix,0]-1
        xi,b,m=params(x)
        row('gpd','modelo excesos_95 excepciones_99 xi escala multiplicador soporte_valido',model,len(ix),sum(z['y'][:365]<Q[:,1]),xi,b,m,int(min(1+xi*x/b)>0))
        for gap in [0,1,4,7]:
            groups=np.cumsum(np.r_[False,np.diff(ix)>gap])
            allp=[];bad=0;outside=0
            for k in np.unique(groups):
                w=groups!=k;v=x[w]
                t,s,g=params(v)
                bad+=int(min(1+t*v/s)<=0)
                outside+=int(min(1+t*x[~w]/s)<=0)
                allp.append([t,s,g])
            res=np.array(allp)
            row('sensibilidad','modelo distancia grupos xi_min xi_max escala_min escala_max mult_min mult_max cambios_signo fallos_soporte_ajuste fuera_soporte_omitido xi_sin_grupo_del_maximo',model,gap,len(res),*np.column_stack([res.min(0),res.max(0)]).ravel(),sum(xi*res[:,0]<0),bad,outside,res[groups[x.argmax()],0])
if __name__=='__main__':
    auditlog();tail(calendar());save()
