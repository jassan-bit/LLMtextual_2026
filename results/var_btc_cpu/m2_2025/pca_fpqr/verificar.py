"""Contraste de medias, PCA por Gram y comprobaciones de proyección."""
from .estudio import *
from scipy.linalg import eigh
from formato.analisis import r2
def eq(a,b):np.testing.assert_allclose(a,b,atol=1e-8,rtol=0)
def run():
    z,d,dates,i,j,X,H,tr,T=arrays()
    y=z.hit05.values
    ep=pd.read_csv(out/'episodios.csv')
    src=pd.read_csv(out/'fuentes.csv')
    ro=pd.read_csv(out/'placebo.csv')
    bs=pd.read_csv(out/'bootstrap.csv')
    rows=[];rot={}
    dates0=z.index[y==1]
    gr=[]
    for date in dates0:
        if not gr or (date-gr[-1][-1]).days>7:gr.append([])
        gr[-1].append(date)
    for tag,p in methods.items():
        A=np.column_stack([np.ones(len(T)),H[:,:p]])
        Y=X-A@np.linalg.lstsq(A[T],X[T],rcond=None)[0]
        mean=pd.DataFrame(Y).groupby(i).mean().values
        C=mean[tr]-mean[tr].mean(0)
        ev,u=eigh(C@C.T,subset_by_index=[150,249])
        V=C.T@u[:,::-1]/np.sqrt(ev[::-1])
        R=mean[~tr]@V
        titles=Y[~T]@V
        share=pd.crosstab(d.target,d.media_name,normalize='index').loc[z.index].values
        def axis(a,h):return unit(a[h==0].mean(0)-a[h==1].mean(0))
        dirs=[]
        for year in [2025,2026]:
            mask=z.index.year==year
            cols=np.where(y[mask])[0]
            B=mean[~tr][mask]
            dirs.append(np.stack([B.mean(0)-B[(cols+k)%len(B)].mean(0) for k in range(len(B))]))
        for k in [1536]+ks:
            a,b=[unit(v if k==1536 else v@V[:,:k]) for v in dirs]
            rot[tag,k]=a@b.T
            if k==1536:continue
            D=R[:,:k];w=axis(D,y)
            F=titles[:,:k]@w
            rows.append([tag,k,r2(F,H[~T]),corr(F,H[~T,0]),r2(D@w,share[:,:2]),abs(corr(D@w,D[:,0]))])
            for r in ep[(ep.metodo==tag)&(ep.k==k)].itertuples():
                g=gr[r.episodio-1]
                keep=~z.index.isin(g if r.modo=='solo_excepciones' else pd.date_range(g[0],g[-1]))
                v=axis(D[keep],y[keep])
                eq([v@w,corr(D[keep]@v,D[keep]@w)],[r.cos_F,r.corr_F])
            for r in src[(src.metodo==tag)&(src.k==k)].itertuples():
                keep=d.media_name.values!=r.fuente
                a=pd.DataFrame(titles[keep,:k]).groupby(d.target.values[keep]).mean()
                idx=z.index.get_indexer(a.index)
                v=axis(a.values,y[idx])
                eq([w@v,corr(D[idx]@w,a.values@v)],[r.cos_F,r.corr_F])
            rng=np.random.default_rng(seed)
            M=blocks(z)
            def replicate():
                W=np.hstack([rng.multinomial(m,[1/m]*m,N) for m in [12,6]])@M
                a=W*y;b=W-a
                return unit((b@D)/b.sum(1)[:,None]-(a@D)/a.sum(1)[:,None])
            sim=dot(replicate(),replicate())
            r=bs[(bs.metodo==tag)&(bs.k==k)&(bs.contraste=='replicas')].iloc[0]
            eq([np.median(sim),(sim>=.8).mean()],[r.mediana,r.frecuencia_080])
    mx=np.maximum.reduce(list(rot.values()))
    for r in ro.itertuples():
        v=rot[r.metodo,r.k];o=v[0,0]
        eq([o,(v>=o).mean(),(mx>=o).mean()],[r.observado,r.cola,r.cola_maximo21])
    save('formato',rows,'metodo k R2_formato_titular corr_iniciales R2_cuotas_diarias corr_abs_PC1')
    print('OK',len(ep),len(src),len(ro))
if __name__=='__main__':run()
