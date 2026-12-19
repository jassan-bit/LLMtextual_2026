"""Diagnósticos de cobertura y dependencia con pronósticos fijos."""
from auditar import data,archive,out,row,save,alpha,np,pd
from scipy.stats import binomtest,chi2
from scipy.special import xlogy
from functools import lru_cache
def ll(k,n):
    if not n:return 0.
    return xlogy(k,k/n)+xlogy(n-k,1-k/n)
def stat(y,X):
    U,w,_=np.linalg.svd(X,full_matrices=False)
    rank=np.linalg.matrix_rank(X)
    return ((y@U[:,:rank])**2).sum(),rank
def closepairs(h):
    return sum(np.count_nonzero(h[k:]&h[:-k]) for k in range(1,5))
@lru_cache(None)
def null(n,k):
    # Condicional al recuento: k posiciones sin reemplazo, misma ley para todas las secuencias.
    rng=np.random.default_rng(73000+n*100+k)
    v=[]
    for _ in range(100):
        ix=np.sort(np.argpartition(rng.random((1000,n)),k-1,axis=1)[:,:k],axis=1)
        v.extend(sum(((ix[:,j:]-ix[:,:-j])<=4).sum(1) for j in range(1,min(k,5))))
    return np.array(v)
def run():
    z=data()
    old=archive('CAViaR_BTC_exploratorio_717.npz','9c16485c8ab816d91d1a11e65a1a09540dd513b00f9a3596ce6fc55a8c0a2ddc')
    ref=pd.read_csv(out.parent/'residual_pool/metricas.csv')
    for model,Q in [('M0',old['M0']),('M2-L',old['M2-L']),('AS_M2-L',z['q'])]:
        assert (Q[:,1]<Q[:,0]).all() and Q.max()<0
        for year,ix in [(2025,slice(365)),(2026,slice(365,None)),(0,slice(None))]:
            y=z['y'][ix];P=Q[ix];n=len(y)
            threshold=(P[:,1]-P[:,0])/(P[:,1]+P[:,0])
            row('orden','modelo periodo dias radio_seguro_min mediana dias_riesgo_010 dias_riesgo_015 dias_riesgo_020',model,year,n,min(threshold),np.median(threshold),*[sum(threshold<v) for v in [.1,.15,.20]])
            for j,a in enumerate(alpha):
                q=P[:,j];h=y<q;k=sum(h)
                ci=binomtest(k,n,a)
                i=ci.proportion_ci(.95)
                u,v,w,b=np.bincount(2*h[:-1]+h[1:],minlength=4)
                lr=2*(ll(v,u+v)+ll(b,w+b)-ll(v+b,n-1))
                uc=2*(ll(k,n)-xlogy(k,a)-xlogy(n-k,1-a))
                e=(h[4:]-a)/np.sqrt(a*(1-a))
                H=np.c_[np.ones(n-4),q[4:],np.stack([h[4-t:n-t]-a for t in range(1,5)],1)]
                dq,r=stat(e,H);p=chi2.sf(dq,r)
                intercept=stat(e,H[:,:1])[0];two=stat(e,H[:,:2])[0]
                c=closepairs(h);rep=null(n,int(k))
                pairp=(1+sum(rep>=c))/(len(rep)+1)
                if model=='AS_M2-L' and year==2026:
                    t=ref[(ref.modelo=='Base')&(ref.alfa==a)].iloc[0]
                    np.testing.assert_allclose([k,p,chi2.sf(lr,1),chi2.sf(lr+uc,2)],[t.excepciones,t.p_DQ,t.p_IND,t.p_CC],atol=1e-10)
                row('base','modelo periodo nivel dias esperadas excepciones tasa ic_inf ic_sup p_binomial p_UC p_IND p_CC DQ p_DQ DQ_constante DQ_extra_q DQ_extra_rezagos pares1 pares2 pares3 pares4 p_pares_MC',model,year,1-a,n,n*a,k,k/n,i.low,i.high,ci.pvalue,chi2.sf(uc,1),chi2.sf(lr,1),chi2.sf(lr+uc,2),dq,p,intercept,two-intercept,dq-two,*[sum(h[t:]&h[:-t]) for t in range(1,5)],pairp)
                if model!='AS_M2-L':continue
                # Cota por fecha del cambio factible: |x'b| <= radio * ||x|| infinito.
                for name in ['universal']+[m for m in ref.modelo.unique() if m!='Base']:
                    if name=='universal':reach=np.ones(n)
                    else:
                        U=z['u_'+name];x=np.clip(U[ix]/abs(U[:365]).max(),-1,1)
                        reach=np.maximum(abs(x),abs(z['s'][ix]))
                    fixed=y<q*(1+.1*reach)
                    possible=y<q*(1-.1*reach)
                    assert (fixed<=h).all() and (h<=possible).all()
                    if year==2026 and name!='universal':
                        actual=y<z[name][:,j]
                        assert (actual>=fixed).all() and (actual<=possible).all()
                    row('alcance','corrector periodo nivel excepciones_base inevitables removibles nuevas_posibles pares_fijos_4',name,year,1-a,k,sum(fixed),sum(h&~fixed),sum(possible&~h),closepairs(fixed))
    save()
if __name__=='__main__':run()
