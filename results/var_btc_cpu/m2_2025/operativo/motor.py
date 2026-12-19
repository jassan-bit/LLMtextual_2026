"""Adaptación de conjunto.fit. El diseño vacío de M0 usa dos columnas."""
import numpy as np
from scipy.signal import lfilter
from scipy.optimize import linprog
from scipy.sparse import eye,hstack,block_diag
from itertools import product
A=[.05,.01]
def loss(y,q,p):return (y-q)*(p-(y<q).astype(float))
def design(lag,X,rho,n):
    lag=np.asarray(lag,dtype=float)
    X=np.asarray(X,dtype=float)
    if (lag.ndim!=1 or X.ndim!=2 or not 0<n<=len(lag)==len(X)
        or rho not in [0,.5,.8,.9,.95] or not np.isfinite(lag).all() or not np.isfinite(X).all()):
        raise ValueError('Diseño o persistencia')
    m=X.shape[1]
    scale=np.max(abs(X[:n]),axis=0) if m else np.empty(0)
    if np.any(scale==0) or (m and (X[:,0]<0).any()):raise ValueError('Escala o volumen')
    Z=np.clip(X/scale,-1,1) if m else X
    H=lfilter([1],[1,-rho],np.column_stack([np.ones(len(X)),abs(lag),Z]),axis=0)
    if np.linalg.matrix_rank(H[:n])!=2+m:raise ValueError('Rango insuficiente')
    domains=[[0,1]]+[[-1,1]]*(m-1) if m else []
    corners=np.array([[1,0,*r] for r in product(*domains)]+[[0,1]+[0]*m])
    G=np.block([[corners,np.zeros_like(corners)],[-corners,corners]])
    return H,G,scale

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
