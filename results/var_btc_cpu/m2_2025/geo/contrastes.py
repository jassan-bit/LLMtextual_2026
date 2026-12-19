"""Incertidumbre descriptiva por fecha y atenuación exacta."""
import audit as a
from audit import np,pd,put
a.init()
for a.name,key in [('Llama','M2-LL'),('Gemma','M2-LG')]:
    a.prepare(key)
    r=a.ref
    for grupo,sub in [('total','DBUA'),('prospectivo','BA'),('realizado','DU'),('sin_anclas','DBUA')]:
        h=r[r.isin(list(sub))]
        if grupo=='sin_anclas':h=h[a.d.seed_free[h.index]]
        days,ix=np.unique(a.d.date[h.index],return_inverse=True)
        b=h.isin(['D','B']).values
        rng=np.random.default_rng(602)
        wt=rng.multinomial(len(days),np.ones(len(days))/len(days),size=5000)[:,ix].astype(float)
        denom=wt[:,b].sum(1)*wt[:,~b].sum(1)
        valid=denom>0
        vals=[]
        for method,x in [('eje',a.z),('filtro',a.g)]:
            v=x[h.index]; A=(1+np.sign(v[b,None]-v[~b]))/2
            draws=((wt[valid][:,b]@A)*wt[valid][:,~b]).sum(1)/denom[valid]
            vals.append((A.mean(),draws))
        for k,(val,draws) in zip(['eje','filtro','filtro_menos_eje'],vals+[(vals[1][0]-vals[0][0],vals[1][1]-vals[0][1])]):
            put('incertidumbre','modelo grupo medida n dias replicas estimacion p025 p975',a.name,grupo,k,len(h),len(days),valid.sum(),val,*np.quantile(draws,[.025,.975]))
    for year,h in a.d.groupby('year'):
        rows=[]
        for _,g in h.groupby('date'):
            x=a.g[g.index];m=np.count_nonzero(x)
            if not m:continue
            share=m/len(x);spread=abs(x).sum()/(m*abs(x).max());cancel=abs(x.sum())/abs(x).sum()
            assert abs(share*spread*cancel-abs(x.mean())/abs(x).max())<1e-12
            rows.append([share,spread,cancel,share*spread*cancel])
        put('atenuacion','modelo periodo dias proporcion_activa dispersion cancelacion razon',a.name,year,len(rows),*np.exp(np.log(rows).mean(0)))
a.save()
