"""Geometría del diseño M2-LQ. Sin estimación de parámetros ni pronósticos."""
from pathlib import Path
import sys,hashlib,zipfile,io
import numpy as np
import pandas as pd
from scipy.linalg import block_diag
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from operativo import motor
def checked(raw,sha):
    if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError('Huella distinta de la documentada')
    return io.BytesIO(raw)
def panel():
    checked(Path(motor.__file__).read_bytes(),'04000893dae47cc5d03814b7be09b0e28b8066b1e912d06c93fe085d3cca84fd')
    a=pd.read_csv(checked(Path('market.csv').read_bytes(),'29365e4453e209e1e217cf29136ecdc5eb1025066a7fe59f86d2bbeda4ceaec0')).query("symbol=='BTCUSDT' and complete").set_index('date').close
    b=pd.read_csv(checked(Path('cierres.csv').read_bytes().rstrip()+b'\n','6d1e93a4472a9d1dded7225198f32c9ca936112ddc14bc7d6439a96d999d6622'),index_col=0).BTCUSDT
    with zipfile.ZipFile('BTC_transicion_20260901_20261218.zip') as z:
        get=lambda f,h:checked(z.read('privado_transicion/'+f),h)
        c=pd.read_csv(get('control.csv','ba89da2364ca20f6552e4ebe0974ff7457afa30d0a5649f84380cb5660e2081f'),index_col=0)
        x=pd.read_csv(get('predictores.csv','4b14deaf5c26338aec972462e67826e24c804dd23501a4a6970b5ab3a3219a8b'),index_col=0,parse_dates=True,float_precision='round_trip')
    s=pd.concat([a,b,c.archivo]);s.index=pd.to_datetime(s.index,utc=True).tz_localize(None)
    assert s.index.is_unique and c.coincide.all() and x.index.equals(pd.date_range('2024-04-23','2026-12-18'))
    x['abs_lag']=(100*np.log(s.asfreq('D')).diff().shift(1)).abs()
    assert np.isfinite(x.values).all() and np.rint(np.expm1(x.logn)).sum()==11053
    return x
names=['abs_lag','logn','D','L','Q']
def unit(H):return H/np.linalg.norm(H,axis=0)
def residual(x,B):
    q=np.linalg.qr(B,mode='reduced')[0]
    return x-q@(q.T@x)
def stats(H):
    z=unit(residual(H[:,1:],H[:,:1]))
    R=z.T@z
    vif=np.diag(np.linalg.inv(R))
    q=residual(H[:,-1],H[:,:-1])
    l=residual(H[:,-2],H[:,:-2])
    r=residual(H[:,-1],H[:,:-2])
    partial=l@r/np.linalg.norm(l)/np.linalg.norm(r)
    np.testing.assert_allclose(q@q/(r@r),1-partial**2,atol=1e-10)
    np.testing.assert_allclose(1/vif[-1],q@q/np.sum(residual(H[:,-1],H[:,:1])**2),atol=1e-10)
    return dict(rango=np.linalg.matrix_rank(H),rango_L=np.linalg.matrix_rank(H[:,:-1]),
        kappa=np.linalg.cond(unit(H)),kappa_L=np.linalg.cond(unit(H[:,:-1])),kappa_centrada=np.linalg.cond(z),
        correlacion=R[-1,-2],parcial=partial,fraccion_Q=1/vif[-1],fraccion_tras_L=1-partial**2,
        max_peso_Q=max(q*q)/(q@q),**dict(zip(['VIF_'+n for n in names],vif)))
def save(f,rows):pd.DataFrame(rows).to_csv(out/(f+'.csv'),index=False,float_format='%.10g')
def run():
    assert __debug__
    x=panel();rows=[];periods=[];stability=[]
    X=x[names[1:]].values
    cuts=[(str(t),np.count_nonzero(x.index<t.start_time)) for t in pd.period_range('2025-01','2026-12',freq='M')]+[('panel',970)]
    for label,n in cuts:
        for rho in [0,.5,.8,.9,.95]:
            H,G,sc=motor.design(x.abs_lag.values[:n],X[:n],rho,n)
            assert G.shape==(34,12)
            # Punto interior estricto y con ambas pendientes Q no nulas.
            beta=np.array([-2,-1,0,0,0,-.1,-4,-2,0,0,0,-.2])
            assert max(G@beta)<0
            base,_,_=motor.design(x.abs_lag.values[:n],X[:n,:3],rho,n)
            np.testing.assert_allclose(base,H[:,:5],rtol=0,atol=1e-12)
            rows.append(dict(corte=label,n=n,rho=rho,rango_conjunto=np.linalg.matrix_rank(block_diag(H,H)),**stats(H)))
            if label=='panel':
                for month in x.index.to_period('M').unique():
                    # Suprimir filas del diseño filtrado, manteniendo la historia anterior.
                    stability.append(dict(mes_omitido=str(month),rho=rho,**stats(H[x.index.to_period('M')!=month])))
    for tag,d in [('calibracion',x.iloc[:253]),('2025',x.iloc[253:618]),('ene_ago_2026',x.iloc[618:861]),('transicion',x.iloc[861:]),('evaluacion',x.iloc[253:]),('panel',x)]:
        for sub,g in [('todo',d),('senal',d[(d.L!=0)|(d.Q!=0)])]:
            H=np.column_stack([np.ones(len(g)),g[names].values])
            periods.append(dict(tramo=tag,subgrupo=sub,dias=len(g),solo_L=((g.L!=0)&(g.Q==0)).sum(),
              solo_Q=((g.L==0)&(g.Q!=0)).sum(),ambas=((g.L!=0)&(g.Q!=0)).sum(),
              opuestos=(g.L*g.Q<0).sum(),**stats(H)))
    save('ventanas',rows);save('periodos',periods);save('sensibilidad',stability)
if __name__=='__main__':run()
