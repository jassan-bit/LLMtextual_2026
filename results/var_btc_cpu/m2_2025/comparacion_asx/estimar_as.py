"""Comparación histórica. Núcleo fit adaptado de operativo/motor.py."""
import sys,json,hashlib
from pathlib import Path
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from asx.auditar import read,grid,constraints
from operativo import motor
from operativo.motor import A,loss,np,lfilter,linprog,block_diag,hstack,eye
import pandas as pd
import scipy
models={'M2-L':[],'M2-LQ':['Q'],'M2-LL':['M2-LL'],'M2-LG':['M2-LG']}
def save(name,rows):pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def design(lag,X,rho,n):
    scale=np.max(abs(X[:n]),axis=0)
    assert np.all(scale>0) and min(X[:,0])>=0 and rho in grid
    Z=np.clip(X/scale,-1,1)
    B=np.column_stack([np.ones(len(X)),np.maximum(lag,0),np.maximum(-lag,0),Z])
    H=lfilter([1],[1,-rho],B,axis=0)
    assert np.linalg.matrix_rank(H[:n])==H.shape[1]
    return H,constraints(X.shape[1]),scale
def fit(y,lag,X,rho):
    if not __debug__:raise RuntimeError('Se requieren verificaciones')
    n=len(y)
    H,G,scale=design(lag,X,rho,n)
    k=H.shape[1]
    init=np.quantile(y,A)
    assert init[1]<=init[0]<=0
    off=rho**np.arange(1,len(X)+1)[:,None]*init
    eq=block_diag([H[:n],H[:n]],format='csr')
    p=np.repeat(A,n)
    b=(y[:,None]-off[:n]).T.ravel()
    sol=linprog(np.r_[np.zeros(2*k),p,1-p],A_ub=np.hstack([G,np.zeros((len(G),4*n))]),b_ub=np.zeros(len(G)),
        A_eq=hstack([eq,eye(2*n),-eye(2*n)]),b_eq=b,bounds=[(None,None)]*(2*k)+[(0,None)]*(4*n),method='highs',
        options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if not sol.success:raise RuntimeError(sol.message)
    beta=sol.x[:2*k].reshape(2,k).T
    q=H@beta+off
    assert np.max(G@sol.x[:2*k])<1e-8 and np.max(q)<1e-8 and np.max(q[:,1]-q[:,0])<1e-8
    obj=sum(loss(y,q[:n,j],a).mean() for j,a in enumerate(A))
    assert abs(obj-sol.fun/n)<1e-8
    return obj,q,beta,scale

def run():
    assert __debug__
    x,old,test=read()
    y=np.r_[x.lag.values[1:],test[-1]]
    np.testing.assert_array_equal(y[253:],test)
    assert x.index[253:].equals(pd.date_range('2025-01-01','2026-12-18'))
    q={prefix+k:np.full((717,2),np.nan) for k in models for prefix in ('AS_','FIJO_','BASE_')}
    rows=[];profiles=[];errs=[];err0=[]
    for t in pd.period_range('2025-01','2026-12',freq='M'):
        ix=np.flatnonzero(x.index.to_period('M')==t)
        n=ix[0];end=ix[-1]+1
        assert x.index[n-1]<t.start_time and n>=253
        lag=x.lag.values[:end]
        for k,extra in models.items():
            X=x[['logn','D','L']+extra].values[:end]
            sym={};asym={}
            for rho in grid:
                sym[rho]=motor.fit(y[:n],lag,X,rho)
                asym[rho]=fit(y[:n],lag,X,rho)
                obj,f,b,sc=asym[rho]
                assert obj<=sym[rho][0]+1e-8
                # Comprobación recursiva independiente de la representación filtrada.
                prev=f[n-1]
                for i in ix:
                    prev=rho*prev+np.r_[1,max(lag[i],0),max(-lag[i],0),np.clip(X[i]/sc,-1,1)]@b
                    errs.append(max(abs(prev-f[i])))
                profiles.append(dict(mes=str(t),modelo=k,rho=rho,n=n,objetivo_sim=sym[rho][0],objetivo_as=obj))
            s=min(grid,key=lambda r:(sym[r][0],r))
            a=min(grid,key=lambda r:(asym[r][0],r))
            err0.append(abs(sym[s][1][ix]-old[k][ix-253]).max())
            if k=='M2-L':base=a
            for tag,r in [('AS_',a),('FIJO_',s),('BASE_',base)]:
                q[tag+k][ix-253]=asym[r][1][ix]
            b=asym[a][2]
            rows.append(dict(mes=str(t),modelo=k,n=n,rho_sim=s,rho_as=a,rho_control=base,
                    subida05=b[1,0],caida05=b[2,0],subida01=b[1,1],caida01=b[2,1]))
        print(t,max(err0),max(errs),flush=True)
    assert max(err0)<1e-8 and max(errs)<1e-8
    for v in q.values():assert np.isfinite(v).all() and v.max()<1e-8 and (v[:,1]-v[:,0]).max()<1e-8
    file=Path('BTC_ASX_717.npz')
    np.savez(file,**q)
    save('ajustes',rows);save('perfil',profiles)
    (out/'ejecucion.json').write_text(json.dumps(dict(numpy=np.__version__,scipy=scipy.__version__,pandas=pd.__version__,
        sha256=hashlib.sha256(file.read_bytes()).hexdigest(),error_sim=float(max(err0)),error_recursion=float(max(errs)),
        soluciones_as=len(profiles),controles_sim=len(profiles),semilla=20261218,replicas=5000),indent=2)+'\n')
if __name__=='__main__':run()
