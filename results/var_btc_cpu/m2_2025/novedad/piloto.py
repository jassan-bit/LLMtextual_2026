"""Desde M2. Solo series textuales. Los titulares y las puntuaciones permanecen en memoria."""
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.stats import spearmanr
from editorial.estudio import read,check,sources
from formato.analisis import features
out=Path('novedad')
def save(name,r,cols):
    a=pd.DataFrame(r,columns=cols.split())
    a.to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
def inputs():
    dates,i,j,X=read()
    d=pd.DataFrame(json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text()))
    day=(dates[i]-dates.min()).days.to_numpy()
    T=dates.year[i]==2024
    check((np.diff(day)>=0).all() and d.title.str.casefold().is_unique)
    check(hashlib.sha256(Path('privado_vd608.csv').read_bytes()).hexdigest()=='e73cc45016505552652405f5d3ada0dd8eaec26be03e4b4f89636b5638580f95')
    vd=pd.read_csv('privado_vd608.csv',usecols=['objetivo_utc','n','D'],parse_dates=['objetivo_utc']).set_index('objetivo_utc')
    check(vd.index.equals(pd.date_range('2025-01-01','2026-08-31')) and vd[vd.n>0].index.equals(dates[250:]))
    check(np.array_equal(np.bincount(i)[250:],vd.n[vd.n>0]))
    H=np.array([features(t)[:3] for t in d.title])
    Z=(H-H[T].mean(0))/H[T].std(0)
    Q={}
    for name,p in [('iniciales',1),('original',0),('tres',3)]:
        B=np.linalg.lstsq(Z[T,:p],X[T]-X[T].mean(0),rcond=None)[0]
        Y=X-Z[:,:p]@B
        Y-=np.average(Y[T],axis=0,weights=1/np.bincount(i)[i[T]])
        norm=np.linalg.norm(Y,axis=1)
        check(norm.min()>1e-10)
        Q[name]=Y/norm[:,None]
    v=TfidfVectorizer(token_pattern=r'(?u)\b\w+\b').fit(d.title[T])
    L=v.transform(d.title)
    check(L.shape==(9908,3283) and (L.getnnz(1)>0).all())
    return d,day,j,T,Q,L,vd
def compute(data):
    d,day,j,T,Q,L,vd=data
    rng=np.random.default_rng(181226)
    date0=pd.Timestamp('2024-04-23')
    frames=[]
    for t in np.unique(day[~T]):
        start,end=np.searchsorted(day,[t,t+1])
        low=day.searchsorted(t-90)
        check(day[low]>=t-90 and day[start-1]<t and day[start]==t)
        sl=slice(start,end);h=slice(low,start)
        S={key:mat[sl]@mat[h].T for key,mat in Q.items()}
        S['tfidf']=(L[sl]@L[h].T).toarray()
        date=date0+pd.Timedelta(days=int(t))
        for W in [7,30,90]:
            l=day.searchsorted(t-W)
            check(l<start and t>=W)
            r={'fecha':date,'ventana':W,'fuente':j[sl],'archivo':start-l,'D':vd.loc[date,'D']}
            same=j[sl,None]==j[None,l:start]
            draw=np.stack([rng.choice(start-l,30,replace=False) for _ in range(20)]) if start-l>=30 else None
            for key,M in S.items():
                A=M[:,l-low:]
                r[key]=1-A.max(1)
                if key not in ['iniciales','tfidf']:continue
                r[key+'_propio']=np.where(same.any(1),1-np.where(same,A,-np.inf).max(1),np.nan)
                best=np.isclose(A,A.max(1,keepdims=True),atol=1e-12,rtol=0)
                r[key+'_coincide']=(best&same).sum(1)/best.sum(1)
                r[key+'_base']=same.mean(1)
                r[key+'_fijo']=1-A[:,draw].max(2).mean(1) if draw is not None else np.nan
                for s in range(3):
                    keep=j[l:start]!=s
                    r[key+'_sin'+str(s)]=np.where(j[sl]!=s,1-A[:,keep].max(1),np.nan) if keep.any() else np.nan
            frames.append(pd.DataFrame(r))
    f=pd.concat(frames,ignore_index=True)
    check(len(f)==7831*3)
    f['repite']=f.tfidf<=.10000000001
    for key in ['iniciales','tfidf']:
        for W in [7,30]:
            check((f[f.ventana==W][key].values+1e-10>=f[f.ventana=={7:30,30:90}[W]][key].values).all())
    return f
def aggregate(g):
    a=g.groupby('fecha').mean(numeric_only=True)
    a['n']=g.groupby('fecha').size()
    share=pd.crosstab(g.fecha,g.fuente,normalize='index')
    a['N']=share[1];a['B']=share[0]
    for key in ['iniciales','tfidf']:
        a[key+'_balance']=g.groupby(['fecha','fuente'])[key].mean().groupby(level=0).mean()
        a[key+'_limpio']=g[~g.repite].groupby('fecha')[key].mean()
    return a
def cor(x,y):return np.corrcoef(x,y)[0,1]
def residual(y,x):
    Z=np.column_stack([np.ones(len(y)),x])
    return y-Z@np.linalg.lstsq(Z,y,rcond=None)[0]
def r2(y,x):return 1-np.var(residual(y,x))/np.var(y)
def boot(a,b,dates):
    rng=np.random.default_rng(181226)
    grid=pd.date_range(dates.min(),dates.max())
    Y=pd.DataFrame({'a':a,'b':b},index=dates).reindex(grid).values
    idx=(rng.integers(len(grid),size=(3000,(len(grid)+29)//30,1))+np.arange(30))%len(grid)
    R=Y[idx.reshape(3000,-1)[:,:len(grid)]]
    R-=np.nanmean(R,1,keepdims=True)
    A,B=R[:,:,0],R[:,:,1]
    return np.quantile(np.nansum(A*B,1)/np.sqrt(np.nansum(A*A,1)*np.nansum(B*B,1)),[.025,.975])
def main():
    data=inputs();f=compute(data)
    tables={w:aggregate(g) for w,g in f.groupby('ventana')}
    stats=[];dep=[];sens=[];control=[];composition=[]
    for W,A in tables.items():
        for yr in ['total',2025,2026]:
            a=A if yr=='total' else A[A.index.year==yr]
            g=f[(f.ventana==W)&f.fecha.isin(a.index)]
            shares=a[['N','B']].values
            vol=np.log1p(a[['n','archivo']].values)
            H=np.column_stack([shares,vol,a.repite])
            q=a.iniciales.values;l=a.tfidf.values
            control.append([W,yr,len(a),cor(q,l),*boot(q,l,a.index),spearmanr(q,l).statistic,cor(q,a.D),cor(l,a.D),cor(residual(q,H),residual(l,H)),1-r2(q,np.column_stack([H,l,a.D]))])
            for key in ['iniciales','tfidf']:
                y=a[key]
                stats.append([W,yr,key,len(g),len(a),a.archivo.min(),a.archivo.median(),a.archivo.max(),y.mean(),y.std(),*y.quantile([.05,.5,.95]),g.repite.sum(),g[key+'_coincide'].mean(),g[key+'_base'].mean()])
                dep.append([W,yr,key,r2(y,shares),cor(y,vol[:,0]),cor(y,vol[:,1]),r2(y,vol),r2(y,H),cor(y,a.repite) if a.repite.std()>0 else None])
                for tag in ['balance','propio','limpio','fijo','sin0','sin1','sin2','rezago','original','tres']:
                    if tag in ['original','tres'] and key!='iniciales':continue
                    if tag=='rezago':x=A[key].shift(1,freq='D').reindex(a.index)
                    elif tag in ['original','tres']:x=a[tag]
                    else:x=a[key+'_'+tag]
                    mask=x.notna()
                    if tag.startswith('sin'):
                        present=g[g.fuente==int(tag[-1])].fecha.unique()
                        if not len(present):continue
                        mask &= a.index.isin(present)
                    if mask.sum()<3:continue
                    b=y[mask];c=x[mask]
                    sens.append([W,yr,key,tag,len(b),cor(b,c),b.mean(),c.mean(),abs(b-c).mean(),2*np.cov(b,c,ddof=0)[0,1]/(b.var(ddof=0)+c.var(ddof=0)+(b.mean()-c.mean())**2)])
            for s,t in g.groupby('fuente'):
                composition.append([W,yr,sources[s],len(t),t.fecha.nunique(),t.iniciales.mean(),t.tfidf.mean(),t.repite.sum(),t.iniciales_propio.count()])
    save('descriptivos',stats,'ventana periodo metodo titulares dias min_arch med_arch max_arch media desv p05 mediana p95 repetidos vecino_mismo cuota_base')
    save('dependencia',dep,'ventana periodo metodo R2_medios corr_log_n corr_log_archivo R2_volumen R2_conjunto corr_repite')
    save('contrastes',control,'ventana periodo dias pearson p025 p975 spearman corr_Q_D corr_T_D parcial_Q_T fraccion_residual_Q')
    save('sensibilidad',sens,'ventana periodo metodo cambio dias pearson media_base media_alterna cambio_abs lin')
    save('medios',composition,'ventana periodo medio titulares dias media_Q media_T repetidos con_historia_propia')
    save('ventanas',[[key,u,v,cor(tables[u][key],tables[v][key])] for key in ['iniciales','tfidf'] for u,v in [(7,30),(30,90),(7,90)]],'metodo a b pearson')
if __name__=='__main__':main()
