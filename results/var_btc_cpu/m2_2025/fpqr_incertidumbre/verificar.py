"""Segundo cálculo en coordenadas originales y por matrices de Gram."""
from .estudio import series,out,np,pd,check,N,seed,stats,grid
def eq(a,b):np.testing.assert_allclose(a,b,atol=1e-9,rtol=0)
def norm(x):return x/np.linalg.norm(x,axis=1)[:,None]
def run():
    bs=pd.read_csv(out/'bootstrap.csv');pl=pd.read_csv(out/'placebo.csv').set_index('metodo')
    sm=pd.read_csv(out/'simulacion.csv')
    planes={}
    for tag,z,d,x,w in series():
        y=z.hit05.values
        X=np.zeros((606,1536))
        np.add.at(X,z.index.get_indexer(d.target),x)
        X/=z.n.values[:,None]
        yr=z.index.year
        group=-1;ids=np.zeros(len(z),int)
        for year in (2025,2026):
            a=np.flatnonzero((yr==year)&(y==1));last=None
            for k in a:
                if last is None or (z.index[k]-last).days>7:group+=1
                ids[k]=group;last=z.index[k]
            for k in np.flatnonzero(yr==year):
                ids[k]=ids[min(a,key=lambda b:abs(z.index[b]-z.index[k]))]
        check(group==17)
        rng=np.random.default_rng(seed)
        def draw():return np.hstack([rng.multinomial(k,[1/k]*k,N) for k in (12,6)])
        l=draw();r=draw()
        def project(C,mask):
            W=C[:,ids[mask]]
            a=W*y[mask];b=W-a
            return norm((b@X[mask])/b.sum(1)[:,None]-(a@X[mask])/a.sum(1)[:,None])
        full=X[y==0].mean(0)-X[y==1].mean(0);full/=np.linalg.norm(full)
        results=[]
        for ix in np.array_split(np.arange(N),20):
            A=project(l[ix],yr>0);B=project(r[ix],yr>0)
            F=norm((l[ix][:,ids]*y)@(X.mean(0)-X))
            results.append(np.column_stack([A@full,(A*B).sum(1),(project(l[ix],yr==2025)*project(l[ix],yr==2026)).sum(1),F@full]))
        eq([stats(a) for a in np.vstack(results).T],bs[bs.metodo==tag].iloc[:,2:].values)
        mats=[]
        for year in (2025,2026):
            v=X[yr==year];j=np.where(y[yr==year])[0]
            mats.append(norm(np.stack([v.mean(0)-v[(j+k)%len(v)].mean(0) for k in range(len(v))])))
        P=mats[0]@mats[1].T;planes[tag]=P
        eq((P>=P[0,0]).sum(),pl.loc[tag,'iguales_o_mayores'])
        h=np.bincount(ids[y==1])
        G=np.array([X.mean(0)*h[k]-X[(y==1)&(ids==k)].sum(0) for k in range(18)])
        E=G-h[:,None]*G.sum(0)/35
        E/=np.linalg.norm(E)/np.sqrt(18)
        rng=np.random.default_rng(seed+2)
        rnd=np.random.default_rng(seed+1).normal(size=1536);rnd/=np.linalg.norm(rnd)
        for n in grid:
            m=rng.multinomial(n,[1/36]*36,2*N)
            delta=m[:,:18]-m[:,18:]
            mass=(m[:,:18]+m[:,18:])@h/(35/18)
            R=delta@(E@E.T)
            diag=(R*delta).sum(1)
            off=(R[:N]*delta[N:]).sum(1)
            for row in sm[(sm.metodo==tag)&(sm.episodios==n)].itertuples():
                v=w if row.direccion=='pc2024' else rnd
                u=delta@(E@v);a=mass*row.intensidad
                lengths=np.sqrt(np.maximum(0,diag+2*a*u+a*a))
                lengths[lengths<1e-12]=1
                ct=(u+a)/lengths
                cr=(off+a[:N]*u[N:]+a[N:]*u[:N]+a[:N]*a[N:])/(lengths[:N]*lengths[N:])
                eq([np.mean(ct[:N]>=.8),np.mean(cr>=.8)],[row.p_verdad,row.p_replicas])
        print(tag,'OK',flush=True)
    mx=np.maximum.reduce(list(planes.values()))
    for tag,P in planes.items():eq(np.mean(mx>=P[0,0]),pl.loc[tag,'cola_maximo'])
if __name__=='__main__':run()
