"""Contraste independiente con medias por índices, regresión con indicadores de fecha y SVD."""
from estudio import read,check,out,sources,modes,save
import numpy as np,pandas as pd
from scipy.linalg import svd
from scipy.stats import pearsonr
dates,i,j,X=read()
tr=dates.year==2024
n=np.bincount(3*i+j,minlength=len(tr)*3).reshape(-1,3)
means=np.array([X[i==k].mean(0) for k in range(len(tr))])
s=n/n.sum(axis=1)[:,None]
U=np.eye(3)[j]
# Estimar FE eliminando cada media de día con el operador de proyección.
H=np.eye(sum(tr))[i[tr[i]]]
B=U[tr[i],:2]
P=np.eye(len(H))-H@np.diag(1/H.sum(0))@H.T
fe=np.vstack([np.linalg.solve(B.T@P@B,B.T@P@X[tr[i]]),np.zeros(X.shape[1])])
center=np.linalg.lstsq(U[tr[i]],X[tr[i]],rcond=None)[0]
offsets={'raw':np.zeros_like(fe),'fecha':fe,'centro':center}
for tag,cols in [('pre_N',[1]),('pre_NB',[1,0])]:
    Z=np.column_stack([np.ones(sum(tr)),s[tr][:,cols]])
    offsets[tag]=np.zeros_like(fe)
    offsets[tag][cols]=np.linalg.solve(Z.T@Z,Z.T@means[tr])[1:]
ref=pd.read_csv(out/'exclusiones.csv')
rows=[];checks=0;u=[]
for method,(adj,bal,reg) in modes.items():
    Y=X-offsets[adj][j]
    def pool(omit):
        use=(j!=omit)
        ids=i[use]
        counts=np.bincount(ids,minlength=len(tr))
        w=1/n[ids,j[use]] if bal else np.ones(len(ids))
        v=np.zeros_like(means)
        np.add.at(v,ids,Y[use]*w[:,None])
        v/=np.maximum(1,np.bincount(ids,weights=w,minlength=len(tr)))[:,None]
        r=n.copy()
        if omit>=0:r[:,omit]=0
        return v,r/np.maximum(1,counts)[:,None],counts
    a,share,_=pool(-1)
    mu=a[tr].mean(0)
    w=svd(a[tr]-mu,full_matrices=False)[2][0]
    w*=np.sign(w[np.argmax(abs(w))])
    def design(S):return np.column_stack([np.ones(len(S)),S[:,reg]])
    beta=np.linalg.pinv(design(share)[tr])@((a[tr]-mu)@w) if reg else np.zeros(1)
    q=(a-mu)@w-design(share)@beta
    if method=='post_N':
        for year,file in [(2025,'factor_2025.csv'),(2026,'privado_panel26.csv')]:
            tab=pd.read_csv(file,usecols=['n','Q','S'])
            tab=tab[tab.n>0]
            np.testing.assert_allclose(q[dates.year==year],tab.Q-(-.13240964*tab.S+.09718851),atol=1e-8,rtol=0)
    for h,src in enumerate(sources):
        b,r,c=pool(h)
        qb=(b-mu)@w-design(r)@beta
        for yr in [2025,2026]:
            m=(dates.year==yr)&(c>0)&(n[:,h]>0)
            if not m.any():continue
            t=ref[(ref.metodo==method)&(ref.grupo=='afectados')&(ref.periodo==str(yr))&(ref.fuente==src)].iloc[0]
            x1=q[m];x2=qb[m]
            den=x1.var()+x2.var()+(x1.mean()-x2.mean())**2
            u1=(a[m]-mu).ravel();u2=(b[m]-mu).ravel()
            np.testing.assert_allclose([m.sum(),pearsonr(x1,x2).statistic,1-np.mean((x1-x2)**2)/den,u1@u2/(np.linalg.norm(u1)*np.linalg.norm(u2))],
                [t.n,t.pearson,t.concordancia,t.similitud_vector],rtol=0,atol=1e-9)
            checks+=1
    if method in ['simple','centrado','residual','balance','centro_bal','resid_bal']:
        scores=(Y-mu)@w
        for yr in [2025,2026]:
            pair=(dates.year==yr)&(n[:,1]>0)&(n[:,2]>0)
            news,yahoo=[np.array([scores[(i==t)&(j==v)].mean() for t in np.where(pair)[0]]) for v in (1,2)]
            rows.append([method,yr,pair.sum(),news.std(),yahoo.std(),yahoo.std()/news.std(),pearsonr(news,yahoo).statistic])
    u.append(q)
check(checks==50)
save('dispersion',rows,'metodo periodo n desv_NewsBTC desv_Yahoo razon_Yahoo_NewsBTC correlacion')
for a,b in [('pre_N','post_N'),('pre_NB','post_NB')]:
    x,y=[u[list(modes).index(k)][~tr] for k in [a,b]]
    print(a,b,pearsonr(x,y).statistic)
print(checks,'comparaciones reproducidas')
