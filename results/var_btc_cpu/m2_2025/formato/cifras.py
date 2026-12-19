"""Sensibilidad descriptiva posterior. Se conserva el eje de cada variante."""
from .analisis import *
def run():
    dates,i,j,X=read()
    d,t,c=inputs()
    H=np.array([features(x) for x in d.title])
    tr=dates.year==2024;T=tr[i]
    Z=(H-H[T].mean(0))/H[T].std(0)
    g=t[t.ok]
    rows=[]
    for name,p in [('original',0),('iniciales',1),('sin_numericas',3),('completo',7)]:
        A=Z[:,:p]
        Y=X-A@np.linalg.lstsq(A[T],X[T]-X[T].mean(0),rcond=None)[0]
        mu,w,_=pc(mix(*summarize(dates,i,j,Y))[0][tr])
        f=(Y-mu)@w
        B=np.linalg.lstsq(Z[T],f[T]-f[T].mean(),rcond=None)[0]
        adj=f-Z[:,3:]@B[3:]
        rows.append([name,r2(f[~T],Z[~T])-r2(f[~T],Z[~T,:3]),score(f[g.p],f[g.q])[1],score(adj[g.p],adj[g.q])[1]])
    save('cifras',rows,'metodo incremento_R2_numericas_lin_aplicacion lin_original_pares lin_sin_aporte_numerico_eje_fijo')
if __name__=='__main__':run()
