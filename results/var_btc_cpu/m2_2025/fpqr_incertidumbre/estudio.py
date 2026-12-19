"""CPU. Las matrices intermedias nunca se publican."""
from fpqr_formato.datos import np,pd,Path,series,check
out=Path('fpqr_incertidumbre')
seed=181226
N=10000
grid=[6,12,18,24,36,48,72,96,144,192,288,384,576,768,1152]
def unit(x):
    n=np.linalg.norm(x,axis=-1,keepdims=True)
    check(np.min(n)>1e-12)
    return x/n
def dot(x,y):return (x*y).sum(-1)
def stats(a):return [*np.quantile(a,[.025,.5,.975]),np.mean(a>=.8)]
def save(name,r,cols):
    pd.DataFrame(r,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.11g')
def blocks(z):
    y=z.hit05.values;days=z.index
    hits=days[y==1]
    gs=np.split(hits,np.flatnonzero(np.diff(hits.values)>np.timedelta64(7,'D'))+1)
    distances=np.stack([abs((days.values[:,None]-g.values)/np.timedelta64(1,'D')).min(1) for g in gs],1)
    distances[days.year.values[:,None]!=np.array([g[0].year for g in gs])]=np.inf
    M=np.eye(18)[distances.argmin(1)].T
    check((M@y==[len(g) for g in gs]).all() and M[:12].sum()==364 and M[12:].sum()==242)
    return M
def bootstrap(X,z,tag):
    rng=np.random.default_rng(seed)
    M=blocks(z);y=z.hit05.values
    n=M.sum(1);h=M@y
    C=X-X.mean(0)
    # QR conserva los productos internos de las 36 sumas suficientes.
    B=np.vstack([M@C,-(M*y)@C])
    R=np.linalg.qr(B.T,mode='r').T
    A,G=R[:18],R[18:]
    def weights():
        return np.column_stack([rng.multinomial(k,np.ones(k)/k,N) for k in [12,6]])
    def calc(W):
        return unit(W@G+((W@h)/(W@n))[:,None]*(W@A))
    L=weights();P=weights()
    full=unit(G.sum(0))
    a=calc(L);b=calc(P)
    left=L.copy();left[:,12:]=0
    right=L-left
    for k in range(5):
        w=L[k]@M
        direct=(w*((w@y)/w.sum()-y))@X
        np.testing.assert_allclose(a[k]@full,unit(direct)@unit(B[18:].sum(0)),atol=1e-10)
    rows=[]
    for name,v in [('referencia',a@full),('replicas',dot(a,b)),('anual',dot(calc(left),calc(right))),('centro_fijo',unit(L@G)@full)]:
        rows.append([tag,name,*stats(v)])
    return rows
def rotations(X,z):
    dirs=[]
    for yr in [2025,2026]:
        m=z.index.year==yr
        y=z.hit05.values[m]
        H=np.stack([np.roll(y,k) for k in range(len(y))])
        A=X[m]-X[m].mean(0)
        dirs.append(unit(-H@A))
    return dirs[0]@dirs[1].T
def simulate(X,z,pc,tag):
    y=z.hit05.values;M=blocks(z);h=M@y
    G=-(M*y)@(X-X.mean(0))
    E=G-h[:,None]*G.sum(0)/sum(h)
    scale=np.sqrt(np.mean(dot(E,E)))
    random=unit(np.random.default_rng(seed+1).normal(size=X.shape[1]))
    R=np.linalg.qr(np.vstack([E/scale,pc,random]).T,mode='r').T
    noise=R[:18]
    rng=np.random.default_rng(seed+2)
    rows=[]
    for n in grid:
        counts=rng.multinomial(n,np.ones(36)/36,2*N)
        delta=counts[:,:18]-counts[:,18:]
        mass=(counts[:,:18]+counts[:,18:])@h/h.mean()
        V=delta@noise
        for kind,u in zip(['pc2024','aleatoria'],R[18:]):
            for s in [0,.1,.25,.5,1]:
                raw=V+s*mass[:,None]*u
                norms=np.linalg.norm(raw,axis=1)
                zero=norms<1e-12
                check(s==0 or not zero.any())
                raw[zero]=0
                est=raw/np.where(zero,1,norms)[:,None]
                a,b=est[:N],est[N:]
                if n==18:
                    truth=pc if kind=='pc2024' else random
                    orig=unit(delta[:4]@E/scale+s*mass[:4,None]*truth)
                    np.testing.assert_allclose(orig@truth,a[:4]@u,atol=1e-10)
                rows.append([tag,kind,s,n,*stats(a@u),*stats(dot(a,b)),zero.sum()])
    return rows,scale
def main():
    boots=[];rot={};sims=[];scales=[]
    old=pd.read_csv('fpqr_formato/resumen.csv').set_index('metodo')
    for tag,z,d,x,w in series():
        X=pd.DataFrame(x).groupby(d.target).mean().loc[z.index].values
        ref=pd.read_csv('fpqr_formato/'+tag+'_direccion.csv',float_precision='round_trip')
        np.testing.assert_allclose(unit((X-X.mean(0)).T@z.score05.values),ref.direccion,atol=1e-10)
        boots+=bootstrap(X,z,tag)
        rot[tag]=rotations(X,z)
        np.testing.assert_allclose(rot[tag][0,0],old.loc[tag,'cos_anual_F'],atol=1e-10)
        rows,sc=simulate(X,z,w,tag);sims+=rows;scales.append([tag,sc])
    save('bootstrap',boots,'metodo contraste p025 mediana p975 frecuencia_080')
    save('escala',scales,'metodo ruido_rms')
    mx=np.maximum.reduce(list(rot.values()))
    rows=[]
    for tag,v in rot.items():
        obs=v[0,0]
        rows.append([tag,obs,*stats(v),v.size,(v>=obs).sum(),(v>=obs).mean(),(mx>=obs).mean()])
    save('placebo',rows,'metodo observado p025 mediana p975 frecuencia_080 total iguales_o_mayores cola_superior cola_maximo')
    save('simulacion',sims,'metodo direccion intensidad episodios verdad025 verdad50 verdad975 p_verdad replicas025 replicas50 replicas975 p_replicas degeneradas_20000')
    df=pd.read_csv(out/'simulacion.csv')
    rows=[]
    for key,g in df.groupby(['metodo','direccion','intensidad']):
        rows.append([*key,*[g.loc[g[p]>=.8,'episodios'].min() for p in ['p_verdad','p_replicas']]])
    save('umbrales',rows,'metodo direccion intensidad verdad replicas_por_bloque')
if __name__=='__main__':main()
