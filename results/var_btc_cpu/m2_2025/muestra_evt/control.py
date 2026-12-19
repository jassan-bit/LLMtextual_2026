"""Comprobaciones, leyes ilustrativas de DQ y diagnósticos de señales archivadas."""
from monte import *
from math import comb
def holm(p):
    v=np.argsort(p);q=np.empty(len(p))
    q[v]=np.minimum(1,np.maximum.accumulate(np.array(p)[v]*np.arange(len(p),0,-1)))
    return q
def full(h,a,q):
    # q se define para las fechas 5,...,n. Instrumentos generados de modo predecible.
    n=h.shape[1]
    X=np.stack([np.ones_like(q),q]+[h[:,4-j:n-j] for j in range(1,5)],1)
    T=X@X.transpose(0,2,1)
    b=(X@(h[:,4:,None]-a))[:,:,0]
    inv=np.linalg.pinv(T,hermitian=True,rcond=1e-12)
    return np.einsum('bi,bij,bj->b',b,inv,b)/(a*(1-a))
def run():
    z=data();n=352;a=.01;rng=np.random.default_rng(202601)
    p=pd.read_csv(out/'pruebas.csv')
    p['p_Holm_12_DQ4']=holm(p.p_MC_DQ4)
    p['p_Holm_2_AS']=np.nan
    mask=(p.periodo==2026)&(p.modelo=='AS_M2-L')
    p.loc[mask,'p_Holm_2_AS']=holm(p.loc[mask,'p_MC_DQ4'])
    p[['modelo','periodo','nivel','p_MC_DQ4','p_Holm_12_DQ4','p_Holm_2_AS']].to_csv(out/'multiplicidad.csv',index=False,float_format='%.12g')
    accum=[]
    for turn in range(B//1000):
        h=rng.random((1000,n))<a
        qtime=np.broadcast_to(-1.0-np.arange(n-4)/(n-4),(len(h),n-4))
        qlag=-1.-np.column_stack([np.zeros(len(h)),h[:,:-5]])
        lag=batch(h,a)[:,0]
        t=full(h,a,qtime);u=full(h,a,qlag)
        assert np.minimum(t-lag,u-lag).min()>-1e-7
        if turn==0:
            for j in range(100):
                np.testing.assert_allclose([lag[j],t[j],u[j]],[observed(h[j],a),observed(h[j],a,np.r_[np.zeros(4),qtime[j]]),observed(h[j],a,np.r_[np.zeros(4),qlag[j]])],atol=1e-7)
        accum.append(np.column_stack([lag,t,u]))
    S=np.vstack(accum)
    Q=z['q'][365:,1];Y=z['y'][365:]
    dq=observed(Y<Q,a,Q)
    assert np.isclose(mc(S[:,0],dq)[0],p.loc[mask&(p.nivel==.99),'cota_p_completo_MC'].item())
    obs=[]
    for col,label in zip(S.T,['solo_rezagos','reloj_sintetico','rezago5_sintetico']):
        obs.append(dict(referencia=label,B=B,q95=np.quantile(col,.95,method='higher'),q99=np.quantile(col,.99,method='higher'),fraccion_sobre_critico_6=np.mean(col>chi2.ppf(.95,6)),cola_en_DQ_archivado=mc(col,dq)[0]))
    save('ilustracion',obs)
    hist=pd.read_csv(out.parent/'residual_pool/metricas.csv').query('alfa==0.01')
    results=[]
    for r in hist.itertuples():
        q=z[r.modelo][:,1];h=Y<q
        d=observed(h,a);f=observed(h,a,q)
        np.testing.assert_allclose([sum(h),chi2.sf(f,6)],[r.excepciones,r.p_DQ],atol=1e-9)
        results.append(dict(modelo=r.modelo,excepciones=sum(h),DQ4=d,p_MC_DQ4=mc(S[:,0],d)[0],DQ_completo=f,cota_p_completo_MC=mc(S[:,0],f)[0]))
    save('archivados',results)
    e=pd.read_csv(out/'excesos.csv')
    y,models=inputs()
    for row in e.itertuples():
        q=models[row.modelo][:365,0]
        v=(y[:365]/q-1);v=v[v>0]
        np.testing.assert_allclose([len(v),v.mean(),np.sort(v)[-3:].sum()/sum(v)],[row.n,row.media_rel,row.peso_tres])
    k=6;exact=1-(comb(n-4*(k-1),k)+(k-1)*sum(comb(n-j-4*(k-2),k-1) for j in range(1,5)))/comb(n,k)
    assert abs(exact-p.loc[mask&(p.nivel==.99),'p_pares_condicional'].item())<.003
    e=pd.read_csv(out/'envolvente.csv')
    np.testing.assert_allclose(e.DQ4,pd.read_csv(out.parent/'auditoria_limite/envolvente.csv').cota_inferior_DQ)
    print('Controles correctos')
if __name__=='__main__':run()
