"""Solo CPU. Requiere las matrices previas de desarrollo y transición."""
import json,sys,hashlib,platform
from pathlib import Path
import pandas as pd,numpy as np,scipy
from operativo.motor import fit,A,loss
out=Path('exploratorio')
cfg=json.loads(Path('protocolo_2027/diseno.json').read_text())
def save(name,rows):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def panel(market):
    assert __debug__
    for f,h in [(market,'29365e4453e209e1e217cf29136ecdc5eb1025066a7fe59f86d2bbeda4ceaec0'),
                ('cierres.csv','6d1e93a4472a9d1dded7225198f32c9ca936112ddc14bc7d6439a96d999d6622'),
                ('privado_transicion/control.csv','ba89da2364ca20f6552e4ebe0974ff7457afa30d0a5649f84380cb5660e2081f'),
                ('privado_transicion/predictores.csv','4b14deaf5c26338aec972462e67826e24c804dd23501a4a6970b5ab3a3219a8b'),
                ('operativo/motor.py','04000893dae47cc5d03814b7be09b0e28b8066b1e912d06c93fe085d3cca84fd'),
                ('protocolo_2027/diseno.json','8b34fffe2f2d02565880e1f0ac942d0c883638273ccff895e099c942ad83f5ca')]:
        assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
    z=pd.read_csv('privado_transicion/predictores.csv',index_col=0,parse_dates=True,float_precision='round_trip')
    assert z.index.equals(pd.date_range('2024-04-23','2026-12-18'))
    a=pd.read_csv(market).query("symbol=='BTCUSDT' and complete").set_index('date').close
    b=pd.read_csv('cierres.csv',index_col=0).BTCUSDT
    c=pd.read_csv('privado_transicion/control.csv',index_col=0)
    assert c.coincide.all()
    s=pd.concat([a,b,c.archivo])
    s.index=pd.to_datetime(s.index,utc=True).tz_localize(None)
    r=100*np.log(s.asfreq('D')).diff()
    z['y']=r;z['lag']=r.shift(1);z['P']=z.Q.shift(7,fill_value=0)
    assert np.isfinite(z.values).all() and np.array_equal(z.y.values[:-1],z.lag.values[1:])
    assert np.rint(np.expm1(z.logn)).sum()==11053
    return z
def main(market):
    z=panel(market)
    specs=dict(cfg['modelos'],placebo7=['logn','D','P'])
    pred={key:np.full((len(z),2),np.nan) for key in specs}
    logs=[];err=0.;profiles=[]
    for month in pd.period_range('2025-01','2026-12',freq='M'):
        ids=np.flatnonzero(z.index.to_period('M')==month)
        n,end=ids[0],ids[-1]+1
        y=z.y.values[:n];lag=z.lag.values[:end]
        assert n>=253 and z.index[n-1]<z.index[n]
        for name,cols in specs.items():
            X=z[cols].values[:end]
            opts=[]
            for rho in cfg['rejilla']:
                val,q,b,scale=fit(y,lag,X,rho)
                profiles.append(dict(mes=str(month),modelo=name,rho=rho,objetivo=val))
                opts.append((val,rho,q,b,scale))
            val,rho,q,b,scale=min(opts,key=lambda a:a[:2])
            Z=np.clip(X/scale,-1,1) if cols else X
            state=np.quantile(y,A)
            for i in range(end):
                state=rho*state+b[0]+abs(lag[i])*b[1]+Z[i]@b[2:]
                err=max(err,float(np.max(abs(state-q[i]))))
            assert err<1e-8
            pred[name][ids]=q[ids]
            logs.append(dict(mes=str(month),modelo=name,n=n,dias=len(ids),rho=rho,objetivo=val,
                       recortes=int((abs(X[ids])>scale).any(axis=1).sum())))
        print(month,n,len(ids),err,flush=True)
    q={k:v[253:] for k,v in pred.items()}
    for v in q.values():assert v.shape==(717,2) and np.isfinite(v).all() and v.max()<=1e-8 and max(v[:,1]-v[:,0])<=1e-8
    save('ajustes',logs);save('perfil',profiles)
    np.savez('privado_transicion/pronosticos_exploratorios.npz',**q)
    (out/'ejecucion.json').write_text(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,ajustes=len(logs),soluciones=len(profiles),error_recursion=err),indent=2))
if __name__=='__main__':main(sys.argv[1])
