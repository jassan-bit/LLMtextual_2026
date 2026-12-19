"""Segundo cálculo con intercepto explícito, contraste de medias y SVD."""
from .datos import arrays,methods,np,pd,check,out,json,Path
from scipy.linalg import lstsq,svd
from scipy.stats import spearmanr
def eq(x,y):np.testing.assert_allclose(x,y,atol=1e-9,rtol=0)
def axis(a,h):
    v=a[h==0].mean(0)-a[h==1].mean(0)
    return v/np.linalg.norm(v),svd(a-a.mean(0),full_matrices=False)[2][0]
def correlation(a,b):return np.corrcoef(a,b)[0,1]
def run():
    z,d,dates,i,j,X,H,tr,T=arrays()
    y=z.hit05.to_numpy();idx=z.index.get_indexer(d.target)
    groups=[]
    for dt in z.index[y==1]:
        if not groups or (dt-groups[-1][-1]).days>7:groups.append([])
        groups[-1].append(dt)
    check(len(groups)==18 and min(idx)>=0)
    results=[]
    for tag,p in methods.items():
        def load(file):return pd.read_csv(out/(tag+'_'+file+'.csv'),float_precision='round_trip')
        design=np.column_stack([np.ones(len(H)),H[:,:p]])
        b=lstsq(design[T],X[T],lapack_driver='gelsy')[0]
        x=X[~T]-design[~T]@b+X[T].mean(0)
        def daily(mask):
            a=np.zeros((606,1536))
            np.add.at(a,idx[mask],x[mask])
            count=np.bincount(idx[mask],minlength=606)
            ok=count>0
            return a[ok]/count[ok,None],ok
        A,_=daily(np.ones(len(idx),bool))
        w,pc=axis(A,y)
        ref=load('direccion')
        eq(ref.direccion,w);eq(ref.centro,A.mean(0))
        def verify(r,B,K):
            v,u=axis(B,y[K])
            if pc@u<0:u=-u
            eq([r.cos_F,r.corr_F_final,r.cos_PC,r.corr_PC_final],
               [w@v,correlation(A[K]@w,B@v),pc@u,correlation(A[K]@pc,B@u)])
        e=load('episodios');s=load('fuentes');t=load('temporal').iloc[-1];lex=load('redundancia')
        if tag=='original':
            for name in ['direccion','episodios','fuentes','temporal','redundancia']:
                pd.testing.assert_frame_equal(load(name),pd.read_csv('fpqr_estabilidad/'+name+'.csv',float_precision='round_trip'),atol=1e-9,rtol=0,check_exact=False)
        check(len(e)==36 and len(s)==3)
        for r in e.itertuples():
            hits=groups[r.episodio-1]
            K=~z.index.isin(hits if r.modo=='solo_excepciones' else pd.date_range(hits[0],hits[-1]))
            check((~K).sum()==r.dias_activos and len(hits)==r.excepciones)
            verify(r,A[K],K)
        for r in s.itertuples():
            B,K=daily(d.media_name.values!=r.fuente)
            check(K.sum()==r.dias and y[K].sum()==r.excepciones)
            verify(r,B,K)
        h=z.index.year==2025
        u,r=axis(A[h],y[h]);v,bp=axis(A[~h],y[~h])
        eq([t.cos_F,t.cos_PC],[u@v,abs(r@bp)])
        l=lex[lex.factor=='F']
        for row,K in zip(l.itertuples(),[h,~h,np.ones(len(A),bool)],strict=True):
            f=A[K]@w;D=z.D.values[K]
            eq([row.pearson,row.spearman],[correlation(f,D),spearmanr(f,D).statistic])
        a=e[e.modo=='intervalo']
        n=int(((a.cos_F>=.9)&(a.corr_F_final>=.9)).sum())
        m=int(((s.cos_F>=.8)&(s.corr_F_final>=.8)).sum())
        mx=l[['pearson','spearman']].abs().values.max()
        results.append([tag,n,a.cos_F.min(),a.corr_F_final.min(),a.cos_PC.min(),m,s.cos_F.min(),s.corr_F_final.min(),t.cos_F,t.cos_PC,mx,bool(n==18 and m==3 and t.cos_F>=.8 and mx<.8)])
        print(tag,results[-1],flush=True)
    pd.DataFrame(results,columns='metodo episodios cos_min_F corr_min_F cos_min_PC medios cos_min_medios corr_min_medios cos_anual_F cos_anual_PC max_abs_D avanzar'.split()).to_csv(out/'resumen.csv',index=False)
if __name__=='__main__':run()
