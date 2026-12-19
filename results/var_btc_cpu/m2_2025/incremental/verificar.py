from evaluar import data,A,np,pd,out,save
def run():
    assert __debug__
    h,p=data()
    a=pd.read_csv(out/'ajustes_lq.csv').query("modelo=='M2-LQ'").set_index('mes')
    l=pd.read_csv('ajustes.csv').query("modelo=='M2-L'").set_index('mes')
    profiles=pd.read_csv(out/'perfil_lq.csv')
    assert len(profiles)==120 and (profiles.groupby('mes').size()==5).all()
    assert a.index.equals(l.index) and (a.rho==l.rho).all()
    np.testing.assert_array_equal(p['M2-LQ'],p['LQ_rho_L'])
    for m,row in a.iterrows():
        assert abs(row.objetivo-profiles[profiles.mes==m].objetivo.min())<1e-10
    R=pd.read_csv(out/'contrastes.csv').query("periodo=='total' and base=='M2-L' and candidato=='M2-LQ'")
    y=h.y.values;rows=[]
    for j,alpha in enumerate(A):
        u,v=[p[k][:,j] for k in ['M2-L','M2-LQ']]
        def qloss(q):return np.maximum(alpha*(y-q),(alpha-1)*(y-q))
        base,cand=qloss(u),qloss(v)
        for b in [7,14,28]:
            n=len(y);starts=np.random.default_rng(20261218).integers(n,size=(5000,(n+b-1)//b))
            idx=((starts[:,:,None]+np.arange(b))%n).reshape(5000,-1)[:,:n]
            z=100*(1-cand[idx].sum(1)/base[idx].sum(1))
            row=R[(R.bloque==b)&(R.alfa==alpha)].iloc[0]
            np.testing.assert_allclose([100*(1-cand.mean()/base.mean()),*np.percentile(z,[2.5,97.5])],[row.ganancia,row.inferior,row.superior],rtol=0,atol=1e-9)
        coeff=a['Q_'+['05','01'][j]]
        rows.append(dict(alfa=alpha,meses_pendiente_Q_nula=(abs(coeff)<=1e-8).sum(),
              dias_iguales=(abs(u-v)<=1e-8).sum(),excepciones_comunes=((y<u)&(y<v)).sum(),
              solo_L=((y<u)&(y>=v)).sum(),solo_LQ=((y>=u)&(y<v)).sum(),
              meses_misma_rho=(a.rho==l.rho).sum()))
    save('control',rows)
if __name__=='__main__':run()
