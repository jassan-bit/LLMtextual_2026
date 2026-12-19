"""Verificación independiente y sensibilidad de persistencia fija igual en M1 y M2R."""
from evaluar26 import inputs
from conjunto import *
from scipy.stats import binomtest
from itertools import product
if not __debug__:raise RuntimeError('Usar Python sin -O')
def check(z,year,pref):
    sm=pd.read_csv(out/(pref+'metricas.csv'))
    fitlog=pd.read_csv(out/(pref+'ajustes.csv'))
    test=z.index.year==year
    y=z.y.values[test]
    raw=np.load('privado_'+pref+'pronosticos.npz',allow_pickle=False)
    fixed={};verification=[]
    for month in sorted(set(z.index[test].month)):
        ids=np.flatnonzero(test&(z.index.month==month))
        n=ids[0];end=ids[-1]+1
        hist=z.y.values[:n]
        for name,cols in [('M1',['logn']),('M2R',['logn','R'])]:
            X=z[cols].values[:end]
            for r in grid:
                obj,q,beta,scale=fit(hist,z.lag.values[:end],X,r)
                fixed.setdefault((name,r),np.full((len(z),2),np.nan))[ids]=q[ids]
                # Recursión escalar con información disponible en el origen
                last=np.quantile(hist,A)
                Z=np.clip(X/scale,-1,1)
                u=np.column_stack([np.ones(end),abs(z.lag.values[:end]),Z])
                for t in range(end):
                    last=last*r+u[t]@beta
                    if t>=n:np.testing.assert_allclose(last,q[t],atol=2e-8,rtol=0)
                assert beta[1,1]<=beta[1,0]+1e-7 and beta[1,0]<1e-7
            for c in caps:
                row=fitlog.query('mes==@month and modelo==@name and limite==@c').iloc[0]
                assert row.n==n and row.rho<=c
                np.testing.assert_allclose(fixed[name,row.rho][ids],raw[name+str(c)][ids-np.flatnonzero(test)[0]],atol=2e-8,rtol=0)
    for row in sm.itertuples():
        a=raw[row.modelo+str(row.limite)]
        q=a[:,A.index(row.alfa)]
        e=y-q
        val=np.maximum(e*row.alfa,e*(row.alfa-1))
        count=int((e<0).sum())
        assert abs(val.mean()-row.QL)<1e-10 and count==row.excepciones
        assert np.max(a)<1e-7 and np.max(a[:,1]-a[:,0])<1e-7
        verification.append([row.modelo,row.limite,row.alfa,1-count/len(y),binomtest(count,len(y),row.alfa).pvalue])
    pd.DataFrame(verification,columns=['modelo','limite','alfa','cobertura','p_binom']).to_csv(out/(pref+'cobertura.csv'),index=False)
    rows=[]
    for r in grid:
        for j,a in enumerate(A):
            m=fixed['M1',r][test,j]
            q=fixed['M2R',r][test,j]
            u,v=loss(y,m,a),loss(y,q,a)
            rows.append([r,a,u.mean(),v.mean(),gain(u,v),int(sum(y<m)),int(sum(y<q))])
    pd.DataFrame(rows,columns='rho alfa QL_M1 QL_M2R ganancia exc_M1 exc_M2R'.split()).to_csv(out/(pref+'fija.csv'),index=False)
    print(year,'verificado',len(y))
if __name__=='__main__':
    if sys.argv[2]=='2025':
        check(history(sys.argv[1])[0],2025,'r25_')
    else:
        check(inputs(sys.argv[1]),2026,'r26_')
