"""Comprobación con intercepto explícito, SVD directa y pesos por titular."""
from .analisis import features,inputs,read,out,sources,np,pd,check
from scipy.spatial.distance import cosine
from scipy.sparse import csr_matrix
from scipy.linalg import lstsq
def same(a,b):np.testing.assert_allclose(a,b,rtol=0,atol=1e-8)
def run():
    dates,i,j,X=read();d,t,c=inputs()
    T=dates.year[i]==2024
    H=np.array(list(map(features,d.title)))
    E=pd.read_csv(out/'exclusiones.csv')
    V=pd.read_csv(out/'eventos.csv')
    old=pd.read_csv('editorial/exclusiones.csv')
    old=old[(old.metodo=='simple')&(old.grupo=='afectados')&(old.periodo!='total')]
    for row in old.itertuples():
        r=E[(E.metodo=='original')&(E.periodo==int(row.periodo))&(E.fuente==row.fuente)].iloc[0]
        same([r.vector,r.pearson,r.lin],[row.similitud_vector,row.pearson,row.concordancia])
    cnt=0
    for name,p in zip(['original','iniciales','sin_numericas','completo','completo_balance'],[0,1,3,7,7]):
        design=np.column_stack([np.ones(len(H)),H[:,:p]])
        b=lstsq(design[T],X[T],lapack_driver='gelsy')[0]
        Y=X-design@b+X[T].mean(0)
        def daily(skip=-1):
            weights=(j!=skip).astype(float)
            if name.endswith('balance'):weights/=np.bincount(i*3+j)[i*3+j]
            totals=np.bincount(i,weights)
            weights/=np.where(totals[i]>0,totals[i],1.)
            return csr_matrix((weights,(i,np.arange(len(i)))),shape=(len(dates),len(i)))@Y
        D=daily()
        mu=D[:250].mean(0)
        _,s,vt=np.linalg.svd(D[:250]-mu,full_matrices=False)
        w=vt[0]
        same((s[0]**2)/(s@s),pd.read_csv(out/'ejes.csv').set_index('metodo').loc[name,'varianza_PC1'])
        for r in E[E.metodo==name].itertuples():
            a=sources.index(r.fuente)
            K=(dates.year==r.periodo)&(np.bincount(i[j==a],minlength=len(dates))>0)&(np.bincount(i[j!=a],minlength=len(dates))>0)
            A=D[K]-mu;B=daily(a)[K]-mu
            x=A@w;y=B@w
            lin=2*np.cov(x,y,ddof=0)[0,1]/(x.var()+y.var()+(x.mean()-y.mean())**2)
            same([len(x),1-cosine(A.ravel(),B.ravel()),np.corrcoef(x,y)[0,1],lin],[r.dias,r.vector,r.pearson,r.lin])
            cnt+=1
        Z=Y-mu
        vals=[]
        for k,row in t[t.ok].iterrows():
            def metrics(a,b):return [1-cosine(Z[a],Z[b]),abs((Z[a]-Z[b])@w)]
            vals.append([*metrics(row.p,row.q),*np.mean([metrics(a,b) for a,b,_ in c[k]],axis=0)])
        r=V[(V.metodo==name)&(V.grupo=='revisado')&(V.bloque=='total')].iloc[0]
        same(np.mean(vals,axis=0),[r.coseno,r.distancia_PC1,r.control,r.distancia_control])
    check(cnt==25)
    print('Comprobadas 25 exclusiones, 5 PCA y 5 contrastes de 80 pares y controles.')
if __name__=='__main__':run()
