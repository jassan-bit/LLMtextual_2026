from .datos import series,out,np,pd,check
from fpqr_estabilidad.piloto import axes,compare,corr,residual,digest
from scipy.stats import spearmanr
import json
def save(tag,name,rows,cols):
    pd.DataFrame(rows,columns=cols.split()).to_csv(out/(tag+'_'+name+'.csv'),index=False,float_format='%.12g')
def main(tag,z,docs,x,frozen):
    day=pd.DataFrame(x).groupby(docs.target).mean()
    check(day.index.equals(z.index))
    X=day.values;y=z.hit05.to_numpy()
    W,norm=axes(X,y)
    w,pc=W
    if w@pc<0:pc*=-1
    mu=X.mean(0)
    f=(X-mu)@w
    ref=pd.DataFrame({'centro':mu,'direccion':w})
    ref.to_csv(out/(tag+'_direccion.csv'),index=False,float_format='%.17g')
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
    save(tag,'episodios',rows,'modo episodio mes_inicial mes_final dias_activos excepciones razon_norma '+columns)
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
    save(tag,'fuentes',src,'fuente retirados dias excepciones cos_solo_fechas cos_composicion corr_pesos_fijos '+columns)
    mask=z.index.year==2025
    U,_=axes(X[mask],y[mask]);V,_=axes(X[~mask],y[~mask])
    temporal=[]
    for lab,I in [('2025',mask),('2026',~mask),('total',np.ones(len(z),bool))]:
        temporal.append([lab,I.sum(),*compare(U,V,X[I],X[I])])
    save(tag,'temporal',temporal,'muestra_proyeccion dias '+columns)
    shares=pd.crosstab(docs.target,docs.media_name,normalize='index').loc[z.index]
    lex=[]
    for lab,I in [('2025',mask),('2026',~mask),('total',np.ones(len(z),bool))]:
        D=z.D.values[I];F=f[I]
        B=np.column_stack([np.ones(I.sum()),z.logn.values[I],shares[['newsbtc.com','bitcoin.com']].values[I]])
        for factor,A in [('F',F),('PC1',X[I]@pc)]:
            lex.append([lab,factor,corr(A,D),spearmanr(A,D).statistic,1-corr(A,D)**2,
                np.var(residual(A,B))/np.var(A),np.var(residual(A,np.column_stack([B,D])))/np.var(A),
                corr(residual(A,B),residual(D,B)),corr(A,B[:,2])])
    save(tag,'redundancia',lex,'periodo factor pearson spearman fraccion_tras_D fraccion_tras_fuentes_volumen fraccion_tras_todos parcial_D correlacion_NewsBTC')
    summary=dict(n=606,docs=len(docs),hits=35,norm_g=norm,norm_w=np.linalg.norm(w),cos_PC1=abs(pc@w),
        abs_corr_PC1=abs(corr(f,X@pc)),cos_PC1_2024=abs(frozen@w),abs_corr_PC1_2024=abs(corr(f,X@frozen)),sha256=digest(out/(tag+'_direccion.csv')))
    (out/(tag+'_integridad.json')).write_text(json.dumps(summary,indent=2,allow_nan=False))
if __name__=='__main__':
    for tag,z,d,x,w in series():
        main(tag,z,d,x,w)
