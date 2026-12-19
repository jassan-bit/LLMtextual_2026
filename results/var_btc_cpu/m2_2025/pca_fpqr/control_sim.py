"""Contraste de tasas por productos de Gram para todos los tamaños."""
from .estudio import *
def main():
    for tag,z,d,x,X,V,var in datasets():
        df=pd.read_csv(out/('sim_'+tag+'.csv')).set_index(['episodios','k','direccion','intensidad'])
        y=z.hit05.values;M=blocks(z);h=M@y
        G=(M*y)@(X.mean(0)-X)
        E=G-np.outer(h/h.sum(),G.sum(0))
        E/=np.sqrt(np.mean(np.sum(E**2,axis=1)))
        rng=np.random.default_rng(seed+2)
        u=unit(np.random.default_rng(seed+1).normal(size=1536))
        for n in grid:
            m=rng.multinomial(n,[1/36]*36,2*N)
            delta=m[:,:18]-m[:,18:]
            mass=(m[:,:18]+m[:,18:])@h/h.mean()
            for k in ks:
                H=E@V[:k].T
                R=delta@(H@H.T)
                diag=dot(R,delta);off=dot(R[:N],delta[N:])
                for name,truth in [('pc2024',V[0]),('aleatoria',u)]:
                    a=V[:k]@truth
                    b=delta@(H@a);c=a@a
                    for s in [0,.1,.25,.5,1]:
                        t=s*mass
                        size=np.sqrt(np.maximum(0,diag+2*t*b+t*t*c))
                        size[size<1e-12]=1
                        rec=(b+t*c)/size
                        rep=(off+t[:N]*b[N:]+t[N:]*b[:N]+t[N:]*t[:N]*c)/(size[:N]*size[N:])
                        r=df.loc[n,k,name,s]
                        np.testing.assert_allclose([np.mean(rec[:N]>=.8),np.mean(rep>=.8)],[r.p_verdad,r.p_replicas],atol=1e-10)
        print(tag,len(df),'OK',flush=True)
if __name__=='__main__':main()
