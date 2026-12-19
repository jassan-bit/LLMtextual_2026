"""Verificación directa y control posterior de volumen dentro de cada medio y fecha."""
from .estudio import *
def run():
    dates,i,j,X=read();d,t,c=inputs()
    groups,cats=audit(d,t)
    z=pd.read_csv(out/'sustitucion.csv')
    e=pd.read_csv(out/'descomposicion.csv')
    prev=pd.read_csv('formato/eventos.csv')
    H=np.array([features(s) for s in d.title])
    rows=[]
    for name,p in [('original',0),('iniciales',1),('tres',3)]:
        T=i<250
        design=np.column_stack((np.ones(len(H)),H[:,:p]))
        Y=X-design@np.linalg.lstsq(design[T],X[T],rcond=None)[0]
        means=np.stack([Y[i==a].mean(0) for a in range(250)])
        _,_,v=np.linalg.svd(means-means.mean(0),full_matrices=False)
        f=(Y-means.mean(0))@v[0]
        vals=[]
        for k,r in t[t.ok].iterrows():
            idx=np.where(i==i[r.p])[0]
            def sub(a,b):
                x=f[idx].copy();x[idx==a]=f[b]
                return abs(x.mean()-f[idx].mean())
            vals.append([sub(r.p,r.q),np.mean([sub(a,b) for a,b,_ in c[k]]),np.mean([abs(f[idx].mean()-f[idx[j[idx]!=j[b]]].mean()) for b in [r.p,r.q]])])
        r=z[(z.grupo=='revisado')&(z.bloque=='total')&(z.metodo==name)].iloc[0]
        np.testing.assert_allclose(np.mean(vals,0),[r.sustitucion,r.control_sust,r.retirar_medio],rtol=0,atol=1e-9)
        old=prev[(prev.grupo=='revisado')&(prev.bloque=='total')&(prev.metodo==('sin_numericas' if p==3 else name))].iloc[0]
        np.testing.assert_allclose([r.cos,r.lin],[old.coseno,old.lin],atol=1e-9,rtol=0)
        rng=np.random.default_rng(181226)
        actual=[];random=[]
        for g in groups:
            idx=g.index.values
            for a in np.unique(j[idx]):
                x=idx[j[idx]==a]
                b=f[idx[j[idx]!=a]].mean()
                amp=(f[x]-b)/len(idx)
                draws=amp[rng.random((5000,len(x))).argsort(axis=1)]
                indicators=np.eye(3)[cats[x]]
                actual.append(abs(amp@indicators));random.append(abs(draws@indicators))
        r=np.sum(random,axis=0);r/=r.sum(1,keepdims=True)
        q=np.sum(actual,axis=0);q/=q.sum()
        for k,key in enumerate(['compartido','exclusivo_aparente','incierto']):
            saved=e[(e.metodo==name)&(e.medio=='total')&(e.clase==key)].iloc[0]
            np.testing.assert_allclose(q[k],saved.fraccion_bruta,atol=1e-9,rtol=0)
            rows.append([name,key,q[k],r[:,k].mean(),*np.quantile(r[:,k],[.025,.975])])
    save('permutaciones',rows,'metodo clase observado media_azar p025 p975')
    print('Verificados 240 reemplazos, controles, exclusiones y aportes por categoría.')
if __name__=='__main__':run()
