"""Modelo conjunto de dos cuantiles. Persistencia compartida y restricciones para todo predictor admisible."""
import numpy as np,pandas as pd,json,sys
from pathlib import Path
from itertools import product
from scipy.optimize import linprog
from scipy.sparse import eye,hstack,block_diag
from scipy.signal import lfilter
from m0_m1_mc import panel,loss,gain,ci,backtest
from fijo import verify,digest
out=Path('conjunto')
A=[.05,.01]
grid=[0.,.5,.8,.9,.95,.98,.997]
caps=[.9,.95,.98,.997]
def history(market):
    verify()
    assert digest('factor_2025.csv')=='8f1e75466c4c0ffaec4c808e9e3463ce519a2115350540f472dc7c77c768ad57'
    z=panel(market)
    raw=pd.concat([pd.read_csv(k+'.csv',index_col='target_utc',parse_dates=True,float_precision='round_trip') for k in ['factor_diario','factor_2025']])
    assert raw.index.equals(z.index) and np.array_equal(raw.n,z.n)
    news=pd.DataFrame(json.loads(Path('privado.json').read_text()))
    date=pd.to_datetime(news.publish_date)+pd.Timedelta('1d')
    z['S']=news.media_name.eq('newsbtc.com').groupby(date).mean()
    mask=(z.index.year==2024)&z.n.gt(0)
    coef=np.polyfit(z.S[mask],raw.Q[mask],1)
    assert z.S.isna().equals(z.n.eq(0))
    z['R']=(raw.Q-np.polyval(coef,z.S)).fillna(0.)
    return z[['y','lag','logn','R']],coef
def fit(y,lag,X,rho):
    n=len(y)
    assert n<=len(lag)==len(X) and np.isfinite(y).all() and np.isfinite(X).all()
    scale=np.max(abs(X[:n]),axis=0)
    assert (scale>0).all()
    Z=np.clip(X/scale,-1.,1.)
    assert (Z[:,0]>=0).all()
    k=2+Z.shape[1]
    H=lfilter([1],[1,-rho],np.column_stack([np.ones(len(X)),abs(lag),Z]),axis=0)
    init=np.quantile(y,A)
    assert init[1]<=init[0]<=0
    off=rho**np.arange(1,len(X)+1)[:,None]*init
    # Innovations of q05 and q01-q05 are nonpositive on all corners, with nonpositive slopes on absolute return.
    corners=np.array([[1,0,*row] for row in product([0,1],*([[-1,1]]*(k-3)))]+[[0,1]+[0]*(k-2)])
    G=np.block([[corners,np.zeros_like(corners)],[-corners,corners]])
    eq=block_diag([H[:n],H[:n]],format='csr')
    p=np.repeat(A,n)
    b=(y[:,None]-off[:n]).T.ravel()
    sol=linprog(np.r_[np.zeros(2*k),p,1-p],A_ub=np.hstack([G,np.zeros((len(G),4*n))]),b_ub=np.zeros(len(G)),
        A_eq=hstack([eq,eye(2*n),-eye(2*n)]),b_eq=b,bounds=[(None,None)]*(2*k)+[(0,None)]*(4*n),method='highs',
        options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if not sol.success:raise RuntimeError(sol.message)
    beta=sol.x[:2*k].reshape(2,k).T
    q=H@beta+off
    assert np.max(G@sol.x[:2*k])<1e-7 and np.max(q)<1e-7 and np.max(q[:,1]-q[:,0])<1e-7
    obj=sum(loss(y,q[:n,j],a).mean() for j,a in enumerate(A))
    assert abs(obj-sol.fun/n)<1e-7
    return obj,q,beta,scale
def run(z,year,prefix):
    test=z.index.year==year
    designs={'M1':['logn'],'M2R':['logn','R']}
    pred={};records=[];profiles=[]
    for month in sorted(set(z.index[test].month)):
        ids=np.flatnonzero(test&(z.index.month==month))
        n=ids[0];end=ids[-1]+1
        assert n>=253 and z.index[n-1]<z.index[n]
        old=None
        for key,cols in designs.items():
            solutions=[fit(z.y.values[:n],z.lag.values[:end],z[cols].values[:end],r) for r in grid]
            obj=np.array([s[0] for s in solutions])
            if old is not None:assert max(obj-old)<1e-7
            old=obj
            profiles.extend([[month,key,r,v] for r,v in zip(grid,obj)])
            for cap in caps:
                best=min(range(grid.index(cap)+1),key=lambda i:(obj[i],i))
                val,q,beta,scale=solutions[best]
                pred.setdefault((key,cap),np.full((len(z),2),np.nan))[ids]=q[ids]
                records.append([month,n,key,cap,grid[best],val,*beta[1],*(beta[3]/scale[1] if key=='M2R' else [0,0])])
        print(month,flush=True)
    def write(tag,rows,cols):
        pd.DataFrame(rows,columns=cols.split()).to_csv(out/(prefix+tag+'.csv'),index=False,float_format='%.12g')
    write('ajustes',records,'mes n modelo limite rho objetivo abs05 abs01 R05 R01')
    write('perfil',profiles,'mes modelo rho objetivo')
    y=z.y.values[test];metrics=[];pairs=[];periods=[]
    for cap in caps:
        d={}
        for key in designs:
            q=pred[key,cap][test]
            assert np.isfinite(q).all()
            for j,a in enumerate(A):
                L=loss(y,q[:,j],a)
                d[key,j]=L
                metrics.append([key,cap,a,len(y),L.mean(),*backtest(y,q[:,j],a),int((q[:,1]-q[:,0]>1e-8).sum()),int((q[:,1]>q[:,0]).sum()),float((q[:,0]-q[:,1]).min())])
        for j,a in enumerate(A):
            u,v=d['M1',j],d['M2R',j]
            for size in [7,14,28]:
                pairs.append([cap,a,size,gain(u,v),*ci(u,v,size)])
            for quarter in sorted(set(z.index[test].quarter)):
                take=z.index[test].quarter==quarter
                periods.append([cap,a,quarter,take.sum(),gain(u[take],v[take])])
    write('metricas',metrics,'modelo limite alfa n QL excepciones UC IND CC DQ exceso cruces cruces_brutos brecha_minima')
    write('ganancias',pairs,'limite alfa bloque ganancia inferior superior')
    write('trimestres',periods,'limite alfa trimestre dias ganancia')
    np.savez('privado_'+prefix+'pronosticos.npz',**{k+str(c):v[test] for (k,c),v in pred.items()})
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Usar Python sin -O')
    z,coef=history(sys.argv[1])
    print(coef)
    run(z,2025,'r25_')
