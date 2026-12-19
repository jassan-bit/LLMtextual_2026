"""Primera dirección por puntuación condicional. Diagnóstico descriptivo, sin ajustar CAViaR."""
import numpy as np,pandas as pd,hashlib,json,re,sys
from scipy.linalg import eigh
from scipy.stats import spearmanr
from pathlib import Path
out=Path('fpqr_estabilidad')
def check(b):
    if not b:raise ValueError('Control de integridad o cálculo')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read():
    for p,h in [('privado.json','f299c4b0c9e04355f39d3abcf0c694cf9db6fbe62c3fb1016ea5bcfc90a3b6db'),
     ('titulos26.json','e080c898a5af5bfb66e221383abf14164cb358410f9f9b6f35e8cbca9e32e3b3'),
     ('privado_vd608.csv','e73cc45016505552652405f5d3ada0dd8eaec26be03e4b4f89636b5638580f95'),
     ('test.npz','379de7dee9175bcf87c2e10c7f536c8cf75ff40f7d20e97bf11cb20fe854fb4e'),
     ('test26.npz','91e4dbf64e9101a529a6679ae990186351fab098aac7efc2bae263932fef688c'),
     ('base_pca.csv','e2ce523b8fa66ba7c128841a654400e44c5cacb01888348f937083810475b331')]:
        check(digest(p)==h)
    z=pd.read_csv('privado_vd608.csv',index_col=0,parse_dates=True,float_precision='round_trip')
    check(z.index.equals(pd.date_range('2025-01-01','2026-08-31')))
    check(np.array_equal(z.hit05,z.y<z.q05) and np.allclose(z.score05,.05-z.hit05))
    docs=pd.DataFrame(json.loads(Path('privado.json').read_text())[2077:]+json.loads(Path('titulos26.json').read_text()))
    docs['target']=pd.to_datetime(docs.publish_date)+pd.Timedelta(days=1)
    x=np.vstack([np.load(p,allow_pickle=False)['x'] for p in ['test.npz','test26.npz']]).astype(float)
    check(len(docs)==7831 and x.shape==(7831,1536) and np.max(abs(np.linalg.norm(x,axis=1)-1))<1e-5)
    check(docs.target.value_counts().reindex(z.index,fill_value=0).eq(z.n).all())
    active=z[z.n>0].copy()
    check(len(active)==606 and active.hit05.sum()==35)
    return active,docs,x
def unit(w):
    n=np.linalg.norm(w)
    check(n>1e-12 and np.isfinite(n))
    return w/n
def direction(X,y):
    C=X-X.mean(0)
    g=C.T@(.05-y)
    np.testing.assert_allclose(g,-C[y==1].sum(0),atol=1e-11,rtol=0)
    return unit(g),np.linalg.norm(g)
def axes(X,y):
    w,n=direction(X,y)
    C=X-X.mean(0)
    e,u=eigh(C@C.T,subset_by_index=[len(C)-2,len(C)-1])
    check(e[-1]>e[-2])
    pc=unit(C.T@u[:,-1])
    return np.stack([w,pc]),n
def corr(x,y):return float(np.corrcoef(x,y)[0,1])
def angle(c):return np.degrees(np.arccos(np.clip(c,-1,1)))
def compare(W,V,X,Y):
    result=[]
    for j,(a,b) in enumerate(zip(W,V)):
        if j==1 and a@b<0:b=-b
        result.extend([a@b,angle(a@b),corr(X@a,X@b),corr(X@a,Y@b)])
    return result
def save(name,rows,cols):
    pd.DataFrame(rows,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def residual(a,b):
    return a-b@np.linalg.lstsq(b,a,rcond=None)[0]
def main():
    z,docs,x=read()
    day=pd.DataFrame(x).groupby(docs.target).mean()
    check(day.index.equals(z.index))
    X=day.values;y=z.hit05.to_numpy()
    W,norm=axes(X,y)
    w,pc=W
    if w@pc<0:pc*=-1
    mu=X.mean(0)
    f=(X-mu)@w
    frozen=pd.read_csv('base_pca.csv',float_precision='round_trip').pc1.values
    ref=pd.DataFrame({'centro':mu,'direccion':w})
    ref.to_csv(out/'direccion.csv',index=False,float_format='%.17g')
    pd.DataFrame({'F':f},index=z.index).to_csv('privado_fpqr.csv',float_format='%.17g')
    hits=z.index[y==1]
    groups=np.split(hits,np.flatnonzero(np.diff(hits.values)>np.timedelta64(7,'D'))+1)
    check(len(groups)==18)
    columns='cos_F angulo_F corr_F_comun corr_F_final cos_PC angulo_PC corr_PC_comun corr_PC_final'
    rows=[]
    for i,g in enumerate(groups,1):
        for case,omit in [('intervalo',(z.index>=g[0])&(z.index<=g[-1])),('solo_excepciones',z.index.isin(g))]:
            keep=~omit
            V,n=axes(X[keep],y[keep])
            rows.append([case,i,str(g[0].to_period('M')),str(g[-1].to_period('M')),omit.sum(),len(g),n/norm,*compare(W,V,X[keep],X[keep])])
    save('episodios',rows,'modo episodio mes_inicial mes_final dias_activos excepciones razon_norma '+columns)
    src=[]
    for source in sorted(docs.media_name.unique()):
        use=docs.media_name.ne(source)
        other=pd.DataFrame(x[use]).groupby(docs.target[use].to_numpy()).mean()
        check(other.index.equals(pd.DatetimeIndex(sorted(docs.target[use].unique()))))
        check(int(docs.target[use].value_counts().sum())==int(use.sum()))
        idx=day.index.get_indexer(other.index)
        check(idx.min()>=0)
        V,n=axes(other.values,y[idx])
        H,_=axes(X[idx],y[idx])
        src.append([source,int((~use).sum()),len(idx),y[idx].sum(),float(w@H[0]),float(H[0]@V[0]),corr(X[idx]@w,other.values@w),*compare(W,V,X[idx],other.values)])
    save('fuentes',src,'fuente retirados dias excepciones cos_solo_fechas cos_composicion corr_pesos_fijos '+columns)
    mask=z.index.year==2025
    U,_=axes(X[mask],y[mask]);V,_=axes(X[~mask],y[~mask])
    temporal=[]
    for lab,I in [('2025',mask),('2026',~mask),('total',np.ones(len(z),bool))]:
        temporal.append([lab,I.sum(),*compare(U,V,X[I],X[I])])
    save('temporal',temporal,'muestra_proyeccion dias '+columns)
    shares=pd.crosstab(docs.target,docs.media_name,normalize='index').loc[z.index]
    lex=[]
    for lab,I in [('2025',mask),('2026',~mask),('total',np.ones(len(z),bool))]:
        D=z.D.values[I];F=f[I]
        B=np.column_stack([np.ones(I.sum()),z.logn.values[I],shares[['newsbtc.com','bitcoin.com']].values[I]])
        for tag,A in [('F',F),('PC1',X[I]@pc)]:
            lex.append([lab,tag,corr(A,D),spearmanr(A,D).statistic,1-corr(A,D)**2,
                np.var(residual(A,B))/np.var(A),np.var(residual(A,np.column_stack([B,D])))/np.var(A),
                corr(residual(A,B),residual(D,B)),corr(A,B[:,2])])
    save('redundancia',lex,'periodo factor pearson spearman fraccion_tras_D fraccion_tras_fuentes_volumen fraccion_tras_todos parcial_D correlacion_NewsBTC')
    summary=dict(n=606,docs=len(docs),hits=35,norm_g=norm,norm_w=np.linalg.norm(w),cos_PC1=abs(pc@w),
        abs_corr_PC1=abs(corr(f,X@pc)),cos_PC1_2024=abs(frozen@w),abs_corr_PC1_2024=abs(corr(f,X@frozen)),
        sha256=digest(out/'direccion.csv'),scores=digest('privado_fpqr.csv'))
    (out/'integridad.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
if __name__=='__main__':main()
