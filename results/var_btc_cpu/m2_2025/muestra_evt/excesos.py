"""Excesos sobre el VaR histórico al 95 %. No ajusta una Pareto generalizada."""
from monte import inputs,np,pd,save,B
from scipy.stats import rankdata
def perm(v,t,rng):
    x=rankdata(v);x-=x.mean()
    w=rankdata(t);w-=w.mean()
    den=np.linalg.norm(x)*np.linalg.norm(w)
    stat=x@w/den
    vals=rng.permuted(np.tile(x,(B,1)),axis=1)@w/den
    return stat,(1+sum(abs(vals)>=abs(stat)-1e-12))/(B+1)
def serial(v,rng):
    x=rankdata(v);x-=x.mean()
    def corr(a):return (a[...,1:]*a[...,:-1]).sum(axis=-1)/(x@x)
    stat=corr(x)
    vals=corr(rng.permuted(np.tile(x,(B,1)),axis=1))
    return stat,(1+sum(abs(vals)>=abs(stat)-1e-12))/(B+1)
def main():
    y,models=inputs()
    rows=[];checks=[];influence=[];quarter=[]
    for i,(name,Q) in enumerate(models.items()):
        rng=np.random.default_rng(63000+i)
        L=-y[:365];U=-Q[:365,0]
        ix=np.flatnonzero(L>U)
        raw=L[ix]-U[ix];v=raw/U[ix];m=len(v)
        assert (v>0).all() and np.allclose(v,L[ix]/U[ix]-1)
        p=np.sort(v)[::-1]/sum(v)
        rows.append(dict(modelo=name,n=m,media_absoluta_pp=raw.mean(),media_rel=v.mean(),mediana_rel=np.median(v),p90_rel=np.quantile(v,.90),cv_rel=v.std(ddof=1)/v.mean(),peso_mayor=p[0],peso_tres=p[:3].sum(),peso_cinco=p[:5].sum(),eventos_equivalentes=1/(p@p),brecha_mediana=np.median(np.diff(ix)),brecha_minima=np.diff(ix).min()))
        for k,(a,b) in {'orden_excesos':serial(v,rng),'magnitud_vs_umbral':perm(v,U[ix],rng),'magnitud_vs_tiempo':perm(v,ix,rng),'magnitud_vs_espera':perm(v[1:],np.diff(ix),rng)}.items():
            checks.append(dict(modelo=name,contraste=k,n=m-int(k=='magnitud_vs_espera'),estadistico=a,p_perm=b))
        for gap in [0,1,4,7]:
            group=np.cumsum(np.r_[False,np.diff(ix)>gap])
            sums=np.bincount(group,weights=v)
            reduced=[v[group!=k] for k in range(len(sums))]
            means=np.array([u.mean() for u in reduced])
            medians=np.array([np.median(u) for u in reduced])
            deviations=np.array([u.std(ddof=1) for u in reduced])
            influence.append(dict(modelo=name,separacion=gap,grupos=len(sums),mayor_grupo=max(np.bincount(group)),peso_max_grupo=max(sums)/v.sum(),media_min_sin_grupo=min(means),media_max_sin_grupo=max(means),variacion_min_pct=100*(min(means)/v.mean()-1),variacion_max_pct=100*(max(means)/v.mean()-1),mediana_min=min(medians),mediana_max=max(medians),sd_min=min(deviations),sd_max=max(deviations)))
        q=pd.date_range('2025-01-01',periods=365).quarter.to_numpy()[ix]
        for k in range(1,5):
            a=v[q==k]
            quarter.append(dict(modelo=name,trimestre=k,n=len(a),peso=a.sum()/v.sum(),media=a.mean() if len(a) else None))
    save('excesos',rows);save('permutaciones',checks);save('influencia',influence);save('trimestres',quarter)
if __name__=='__main__':main()
