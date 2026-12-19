"""PCA fijo de 2024 y primera dirección de puntuación de VD. Sin estimación de VaR."""
from fpqr_formato.datos import arrays,methods,np,pd,Path,check,mix,summarize
from fpqr_incertidumbre.estudio import bootstrap,rotations,blocks,seed,grid,N,unit,dot
from fpqr_estabilidad.piloto import direction
from scipy.stats import spearmanr
out=Path('pca_fpqr')
ks=[2,5,10,20,50,100]
def save(name,data,cols):
    d=pd.DataFrame(data,columns=cols.split())
    d.to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
    return d
def datasets():
    z,d,dates,i,j,X,H,tr,T=arrays()
    Z=(H-H[T].mean(0))/H[T].std(0)
    for tag,p in methods.items():
        A=Z[:,:p]
        Y=X-A@np.linalg.lstsq(A[T],X[T]-X[T].mean(0),rcond=None)[0]
        day=mix(*summarize(dates,i,j,Y))[0]
        C=day[tr]-day[tr].mean(0)
        _,s,V=np.linalg.svd(C,full_matrices=False)
        V*=np.sign(V[np.arange(len(V)),abs(V).argmax(1)])[:,None]
        check(len(C)==250 and all(s[k-1]>s[k] for k in ks))
        yield tag,z,d,Y[~T],day[~tr],V[:100],np.cumsum(s*s)/sum(s*s)
def calc(a,y):
    w,_=direction(a,y)
    return w,np.linalg.svd(a-a.mean(0),full_matrices=False)[2][0]
def corr(a,b):return np.corrcoef(a,b)[0,1]
def comparison(A,B,x,y):
    ans=[]
    for j,(a,b) in enumerate(zip(A,B)):
        if j and a@b<0:b=-b
        ans.extend([a@b,corr(x@a,y@b)])
    return ans
def main():
    ep=[];src=[];annual=[];lex=[];bs=[];summary=[];rot={};pl=[];coef=[]
    for tag,z,d,x,X,V,var in datasets():
        y=z.hit05.values
        wf,_=direction(X,y)
        np.testing.assert_allclose(wf,pd.read_csv('fpqr_formato/'+tag+'_direccion.csv').direccion,atol=1e-10)
        rot[tag,1536]=rotations(X,z)
        m=z.index.year==2025
        hits=z.index[y==1]
        groups=np.split(hits,np.flatnonzero(np.diff(hits.values)>np.timedelta64(7,'D'))+1)
        check(len(groups)==18)
        proj=x@V.T;D=X@V.T
        other={}
        for s in sorted(d.media_name.unique()):
            K=d.media_name.ne(s).values
            mat=pd.DataFrame(proj[K]).groupby(d.target.values[K]).mean()
            other[s]=z.index.get_indexer(mat.index),mat.values
        for k in ks:
            t=[tag,k]
            R=D[:,:k]
            W=calc(R,y)
            f=(R-R.mean(0))@W[0]
            coef.extend([tag,k,l+1,a,b] for l,(a,b) in enumerate(zip(W[0],R.mean(0))))
            for l,g in enumerate(groups,1):
                for mode,omit in [('intervalo',(z.index>=g[0])&(z.index<=g[-1])),('solo_excepciones',z.index.isin(g))]:
                    B=R[~omit]
                    ep.append(t+[mode,l,*comparison(W,calc(B,y[~omit]),B,B)])
            for s,(ii,B) in other.items():
                G=B[:,:k]
                src.append(t+[s,len(G),y[ii].sum(),*comparison(W,calc(G,y[ii]),R[ii],G)])
            a=calc(R[m],y[m]);b=calc(R[~m],y[~m])
            annual.append(t+comparison(a,b,R,R))
            for lab,K in [('2025',m),('2026',~m),('total',np.ones(len(y),bool))]:
                lex.append(t+[lab,corr(f[K],z.D.values[K]),spearmanr(f[K],z.D.values[K]).statistic])
            bs.extend([tag,k,*r[1:]] for r in bootstrap(R,z,tag))
            rot[tag,k]=rotations(R,z)
            np.testing.assert_allclose(rot[tag,k][0,0],annual[-1][2],atol=1e-10)
            E=np.array([r[4:6] for r in ep[-36::2]])
            S=np.array([r[5:7] for r in src[-3:]])
            h=(E.min(1)>=.9).sum();v=(S.min(1)>=.8).sum()
            mx=np.max(np.abs([r[-2:] for r in lex[-3:]]))
            summary.append(t+[var[k-1],np.linalg.norm(V[:k]@wf),h,E.min(),v,S.min(),annual[-1][2],mx,bs[-3][-1],int(h==18 and v==3 and annual[-1][2]>=.8 and mx<.8)])
    cols=' cos_F corr_F cos_PC corr_PC'
    save('episodios',ep,'metodo k modo episodio'+cols)
    save('fuentes',src,'metodo k fuente dias excepciones'+cols)
    save('anual',annual,'metodo k'+cols)
    save('diccionario',lex,'metodo k periodo pearson spearman')
    save('coeficientes',coef,'metodo k eje peso centro')
    save('bootstrap',bs,'metodo k contraste p025 mediana p975 frecuencia_080')
    mx=np.maximum.reduce(list(rot.values()))
    for (tag,k),a in rot.items():
        pl.append([tag,k,a[0,0],(a>=a[0,0]).mean(),(mx>=a[0,0]).mean(),(a>=.8).mean()])
    save('placebo',pl,'metodo k observado cola cola_maximo21 frecuencia_080')
    save('resumen',summary,'metodo k varianza norma_retenida episodios min_episodio medios min_medio cos_anual max_D bootstrap080 avanzar')
if __name__=='__main__':main()
