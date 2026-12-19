"""Pruebas sin reestimar modelos. Los resultados sujetos a Monte Carlo llevan su error."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from scipy.stats import chi2,binomtest
from scipy.special import xlogy
from itertools import product
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent/'auditoria_limite'))
from auditar import data,archive
assert __debug__
B=100000
def inputs():
    z=data()
    old=archive('CAViaR_BTC_exploratorio_717.npz','9c16485c8ab816d91d1a11e65a1a09540dd513b00f9a3596ce6fc55a8c0a2ddc')
    return z['y'],{'AS_M2-L':z['q'],'M0':old['M0'],'M2-L':old['M2-L']}
def save(title,rows):
    pd.DataFrame(rows).to_csv(out/(title+'.csv'),index=False,float_format='%.12g')
def observed(h,a,q=None):
    X=np.column_stack([np.ones(len(h)-4)]+[h[4-i:len(h)-i] for i in range(1,5)])
    if q is not None:X=np.column_stack([X,q[4:]])
    u=h[4:]-a
    return u@X@np.linalg.lstsq(X,u,rcond=None)[0]/(a*(1-a))
def ll(k,n):
    p=k/np.maximum(n,1)
    return xlogy(k,p)+xlogy(n-k,1-p)
def batch(h,a):
    r,n=h.shape
    v=np.stack([h[:,4-i:n-i] for i in range(5)],1).astype(float)
    g=v@v.transpose(0,2,1)
    G=np.zeros((r,5,5));G[:,0,0]=n-4
    G[:,1:,1:]=g[:,1:,1:]
    G[:,0,1:]=G[:,1:,0]=np.diagonal(g,axis1=1,axis2=2)[:,1:]
    u=g[:,0].copy()-a*G[:,0]
    inv=np.linalg.pinv(G,hermitian=True,rcond=1e-12)
    dq=np.einsum('bi,bij,bj->b',u,inv,u)/(a*(1-a))
    rank=np.rint(np.einsum('bij,bji->b',G,inv)).astype(int)
    b=h[:,:-1].sum(1);d=h[:,1:].sum(1);adj=(h[:,1:]&h[:,:-1]).sum(1)
    LR=2*(ll(adj,b)+ll(d-adj,n-1-b)-ll(d,n-1))
    pairs=sum((h[:,i:]&h[:,:-i]).sum(1) for i in range(1,5))
    return np.column_stack([dq,rank,LR,pairs])
def mc(x,t):
    k=int(sum(x>=t-1e-8))
    p=(k+1)/(len(x)+1)
    ci=binomtest(k,len(x)).proportion_ci(.95)
    return p,ci.low,ci.high
def run():
    y,models=inputs()
    ref=pd.read_csv(out.parent/'auditoria_limite/base.csv')
    rows=[];dist=[];env=[]
    for year,ix in [(2025,slice(365)),(2026,slice(365,None))]:
        n=len(y[ix])
        for j,a in enumerate([.05,.01]):
            seed=year*100+int(a*100)
            rng=np.random.default_rng(seed)
            sim=np.vstack([batch(rng.random((1000,n))<a,a) for _ in range(B//1000)])
            D,R,I,P=sim.T
            dist.append(dict(periodo=year,n=n,nivel=1-a,B=B,semilla=seed,p_rango_menor_5=np.mean(R<5),q95_DQ4=np.quantile(D,.95,method='higher'),q99_DQ4=np.quantile(D,.99,method='higher'),rechazo_chi5=np.mean(D>chi2.ppf(.95,5)),rechazo_chi6_min=np.mean(D>chi2.ppf(.95,6)),rechazo_ind_chi1=np.mean(I>chi2.ppf(.95,1))))
            cache={}
            for name,q in models.items():
                f=q[ix,j];h=y[ix]<f
                dq,rank,ind,pairs=batch(h[None,:],a)[0]
                full=observed(h,a,f)
                rec=ref[(ref.periodo==year)&(ref.nivel==1-a)&(ref.modelo==name)].iloc[0]
                np.testing.assert_allclose([dq,full,h.sum(),chi2.sf(ind,1)],[observed(h,a),rec.DQ,rec.excepciones,rec.p_IND],atol=1e-8)
                assert dq<=full+1e-9
                k=int(sum(h))
                if k not in cache:
                    cr=np.random.default_rng(880000+n*100+k)
                    seq=[]
                    for _ in range(B//1000):
                        pos=np.sort(np.argpartition(cr.random((1000,n)),k-1,axis=1)[:,:k],axis=1)
                        seq.append(sum(((pos[:,l:]-pos[:,:-l])<=4).sum(1) for l in range(1,min(k,5))))
                    cache[k]=np.concatenate(seq)
                p,lo,hi=mc(D,dq)
                lower,l0,h0=mc(D,full)
                rows.append(dict(modelo=name,periodo=year,nivel=1-a,excepciones=k,p_binomial=rec.p_binomial,DQ4=dq,p_chi5=chi2.sf(dq,5),p_MC_DQ4=p,MC_inf=lo,MC_sup=hi,LR_ind=ind,p_ind_MC=mc(I,ind)[0],pares_4=int(pairs),p_pares_condicional=mc(cache[k],pairs)[0],DQ_completo=full,p_asintotico_completo=rec.p_DQ,cota_p_completo_MC=lower,cota_MC_inf=l0,cota_MC_sup=h0))
                if name=='AS_M2-L' and year==2026 and j==1:
                    forced=y[ix]<1.1*f;possible=y[ix]<.9*f
                    assert sum(forced^possible)==3
                    for i,vals in enumerate(product([False,True],repeat=3)):
                        u=forced.copy();u[forced^possible]=vals
                        t=observed(u,a)
                        env.append(dict(escenario=i+1,excepciones=u.sum(),DQ4=t,p_MC_DQ4=mc(D,t)[0],cota_superior_p_chi6=chi2.sf(t,6)))
    save('nula',dist);save('pruebas',rows);save('envolvente',env)
if __name__=='__main__':run()
