"""Solo optimiza problemas auxiliares en 2025. Los cuantiles base permanecen fijos."""
import numpy as np,pandas as pd,hashlib
from pathlib import Path
from scipy.optimize import linprog
from scipy.sparse import hstack,eye
from itertools import product
from collections import defaultdict
out=Path(__file__).resolve().parent
assert __debug__
def archive(path,sha):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha
    return np.load(path,allow_pickle=False)
def data():
    z=np.load('pool_reservado.npz',allow_pickle=False)
    assert pd.DatetimeIndex(z['fechas']).equals(pd.date_range('2025-01-01','2026-12-18'))
    ar=archive('BTC_ASX_717.npz','e24a170c32c8cdcf26d2e161455b8823b0ceca6a061004028f29b694b0d43a41')
    np.testing.assert_array_equal(ar['AS_M2-L'],z['q'])
    np.testing.assert_array_equal(z['q'][365:],z['Base'])
    assert (z['q'][:,1]<z['q'][:,0]).all() and z['q'].max()<0 and abs(z['s']).max()<=1
    return z
tables=defaultdict(list)
def row(name,cols,*vals):
    assert len(cols.split())==len(vals)
    tables[name].append(dict(zip(cols.split(),vals)))
def save():
    for name,rows in tables.items():pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.13g')
G=np.array(list(product([-1.,1.],repeat=3)))
alpha=np.array([.05,.01])
def loss(e):return np.maximum(e*alpha,e*(alpha-1)).mean(0)
def solve(y,q,H,cap,ix):
    n=len(y)
    B=(q[:,ix,None]*H[:,None,:]).reshape(-1,3)
    e=(y[:,None]-q[:,ix]).ravel();a=np.tile(alpha[ix],n);N=len(e)
    kw={} if cap is None else dict(A_ub=np.c_[G,np.zeros((8,2*N))],b_ub=np.full(8,cap))
    lp=linprog(np.r_[np.zeros(3),a,1-a],A_eq=hstack([B,eye(N),-eye(N)]),b_eq=e,bounds=[(None,None)]*3+[(0,None)]*(2*N),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9},**kw)
    assert lp.success
    b=lp.x[:3];v=lp.eqlin.marginals;u=B.T@v
    lam=max(abs(u))/n
    assert (v<=a+1e-7).all() and (v>=a-1-1e-7).all()
    assert abs(lp.fun/n-(e@v/n-(cap or 0)*lam))<1e-8
    if cap is not None:
        assert abs(b).sum()<=cap+1e-8 and abs(lam+lp.ineqlin.marginals.sum()/n)<1e-8
    else:assert lam<1e-8
    L=loss(y[:,None]-q*(1+H@b)[:,None])
    assert abs(L[ix].sum()-lp.fun/n)<1e-8
    return b,L,lam
def main():
    z=data();n=365;y=z['y'][:n];q=z['q'][:n];s=z['s'][:n]
    cal=pd.read_csv(out.parent/'residual_pool/calibracion.csv')
    for r in cal.itertuples():
        name=r.modelo;u=z['u_'+name][:n];scale=abs(u).max()
        assert np.isclose(scale,r.escala)
        v=u/scale;H=np.c_[s,v,s*v]
        results={}
        for cap in (0,.05,.09,.09999,.10,.10001,.11,.15,.20,.30,.50,None):
            b,L,lambda0=solve(y,q,H,cap,[0,1])
            results[cap]=(b,L,lambda0)
            row('perfil','modelo limite norma a b c QL95 QL99 suma precio min_factor',name,'libre' if cap is None else cap,abs(b).sum(),*b,*L,L.sum(),lambda0,min(1+H@b))
        b,L,lam=results[.1]
        np.testing.assert_allclose([*b,L.sum()],[r.a,r.b,r.c,r.QL_suma_2025],atol=1e-8)
        g=lambda cap:results[cap][1].sum()
        left=(g(.09999)-g(.1))/1e-5;right=(g(.1)-g(.10001))/1e-5
        assert left>=lam-1e-7 and lam>=right-1e-7
        row('limite','modelo norma precio derivada_izq_ahorro derivada_der_ahorro mejora_011_pct mejora_020_pct norma_libre mejora_libre_pct',name,abs(b).sum(),lam,left,right,100*(1-g(.11)/g(.1)),100*(1-g(.2)/g(.1)),abs(results[None][0]).sum(),100*(1-g(None)/g(.1)))
        sep=[]
        for j in [0,1]:
            bj,Lj,_=solve(y,q,H,.1,[j]);sep.append(bj)
            row('individual','modelo nivel a b c norma QL_optima QL_compartida',name,1-alpha[j],*bj,abs(bj).sum(),Lj[j],L[j])
        P=q*(1+H@np.array(sep).T)
        U=loss(y[:,None]-P)
        assert (P[:,1]<=P[:,0]).all() and (U<=L+1e-9).all()
        grads=H.T@(((y[:,None]<q)-alpha)*q)/n
        cos=grads[:,0]@grads[:,1]/np.linalg.norm(grads[:,0])/np.linalg.norm(grads[:,1])
        row('dependencia','modelo cos_grad_origen distancia_L1 mejora_95_pct mejora_99_pct mejora_suma_pct efecto_95_vs_base_pct efecto_99_vs_base_pct cruces',name,cos,abs(sep[0]-sep[1]).sum(),*(100*(1-U/L)),100*(1-U.sum()/L.sum()),*(100*(1-L/results[0][1])),sum(P[:,1]>P[:,0]))
    save()
if __name__=='__main__':main()
