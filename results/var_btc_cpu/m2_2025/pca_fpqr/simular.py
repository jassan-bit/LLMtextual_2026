from .estudio import *
def run():
    thresholds=[]
    for tag,z,d,x,X,V,var in datasets():
        y=z.hit05.values;M=blocks(z);h=M@y
        G=-(M*y)@(X-X.mean(0))
        E=G-h[:,None]*G.sum(0)/sum(h)
        E/=np.linalg.norm(E)/np.sqrt(18)
        u=unit(np.random.default_rng(seed+1).normal(size=1536))
        rng=np.random.default_rng(seed+2)
        rows=[]
        for n in grid:
            counts=rng.multinomial(n,np.ones(36)/36,2*N)
            delta=counts[:,:18]-counts[:,18:]
            mass=(counts[:,:18]+counts[:,18:])@h/h.mean()
            noise=delta@(E@V.T)
            for kind,truth in [('pc2024',V[0]),('aleatoria',u)]:
                q=V@truth
                for s in [0,.1,.25,.5,1]:
                    R=noise+s*mass[:,None]*q
                    lengths=np.sqrt(np.cumsum(R**2,axis=1))
                    t=np.cumsum(R*q,axis=1)
                    r=np.cumsum(R[:N]*R[N:],axis=1)
                    for k in ks:
                        size=lengths[:,k-1]
                        zero=size<1e-12
                        check(s==0 or not zero.any())
                        L=np.where(zero,1,size)
                        a=t[:N,k-1]/L[:N];b=r[:,k-1]/(L[:N]*L[N:])
                        a[zero[:N]]=0;b[zero[:N]|zero[N:]]=0
                        bound=np.linalg.norm(q[:k])
                        check(a.max()<=bound+1e-10)
                        rows.append([k,kind,s,n,bound,(a>=.8).mean(),(b>=.8).mean(),zero.sum()])
        df=save('sim_'+tag,rows,'k direccion intensidad episodios techo p_verdad p_replicas nulos')
        for key,g in df.groupby(['k','direccion','intensidad']):
            thresholds.append([tag,*key,*[g.loc[g[p]>=.8,'episodios'].min() for p in ['p_verdad','p_replicas']]])
    save('umbrales',thresholds,'metodo k direccion intensidad verdad replicas_por_bloque')
if __name__=='__main__':run()
