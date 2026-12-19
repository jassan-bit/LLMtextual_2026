"""Solo M2-LQ, con selección mensual y control de persistencia común."""
from pathlib import Path
import sys, json, hashlib
import numpy as np,pandas as pd,scipy
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from m2_lq.auditar import panel,checked
from regimen.diagnostico import inputs
from operativo.motor import fit,design,A,loss
def save(f,rows):pd.DataFrame(rows).to_csv(out/(f+'.csv'),index=False,float_format='%.12g')
def run():
    assert __debug__
    z=panel()
    hist,p,_,r=inputs()
    z['y']=r
    np.testing.assert_array_equal(z.abs_lag.values[1:],abs(z.y.values[:-1]))
    np.testing.assert_array_equal(z.index[253:],hist.index)
    adj=pd.read_csv(checked(Path('ajustes.csv').read_bytes(),'7439324cb0b46a7ca8230cd6aad904204da37e921c6c9a07aea830bad726ce7d')).query("modelo=='M2-L'").set_index('mes')
    old=pd.read_csv(checked(Path('perfil.csv').read_bytes(),'835c6bf0f7df3d7ac410641ac865a0f5eed98b3c54fadff04e0fed771920ac94')).set_index(['mes','modelo','rho'])
    cols=['logn','D','L','Q'];names=['M2-LQ','LQ_rho_L']
    pred={k:np.full((717,2),np.nan) for k in names}
    logs=[];profiles=[];errors=[]
    for t in pd.period_range('2025-01','2026-12',freq='M'):
        month=str(t);ids=np.flatnonzero(z.index.to_period('M')==t)
        n=ids[0];end=ids[-1]+1
        assert n==adj.loc[month,'n'] and z.index[n-1]<z.index[n]
        y=z.y.values[:n];X=z[cols].values[:end];lag=z.abs_lag.values[:end]
        opts={}
        for rho in [0.,.5,.8,.9,.95]:
            val,q,b,sc=fit(y,lag,X,rho)
            prev=[old.loc[(month,k,rho),'objetivo'] for k in ['M2-L','M2-Q']]
            assert val<=min(prev)+1e-8
            profiles.append(dict(mes=month,rho=rho,objetivo=val,objetivo_L=prev[0],objetivo_Q=prev[1]))
            opts[rho]=(val,q,b,sc)
        best=min(opts,key=lambda h:(opts[h][0],h))
        for name,rho in zip(names,[best,adj.loc[month,'rho']]):
            val,q,b,sc=opts[rho]
            H,G,_=design(lag,X,rho,n)
            slack=-G@b.T.ravel()
            assert slack.min()>=-1e-8
            state=np.quantile(y,A)
            Z=np.clip(X/sc,-1,1)
            for i in range(end):
                state=rho*state+b[0]+lag[i]*b[1]+Z[i]@b[2:]
                errors.append(np.max(abs(state-q[i])))
            pred[name][ids-253]=q[ids]
            logs.append(dict(mes=month,modelo=name,historia=n,dias=len(ids),rho=rho,objetivo=val,
              activas=(abs(slack)<=1e-8).sum(),recortes=(abs(X[ids])>sc).any(axis=1).sum(),
              **{f'{k}_{alpha}':b[i,j]/sc[i-2] for i,k in [(4,'L'),(5,'Q')] for j,alpha in enumerate(['05','01'])}))
    assert max(errors)<1e-8
    for v in pred.values():
        assert np.isfinite(v).all() and (v<=1e-8).all() and (v[:,1]<=v[:,0]+1e-8).all()
    path=Path('CAViaR_M2_LQ_717.npz')
    np.savez(path,**pred)
    save('ajustes_lq',logs);save('perfil_lq',profiles)
    (out/'ejecucion.json').write_text(json.dumps(dict(python=sys.version.split()[0],pandas=pd.__version__,scipy=scipy.__version__,numpy=np.__version__,
        soluciones=len(profiles),error_recursion=float(max(errors)),sha256=hashlib.sha256(path.read_bytes()).hexdigest()),indent=2))
if __name__=='__main__':run()
