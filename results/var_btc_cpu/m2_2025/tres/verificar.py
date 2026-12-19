"""Segunda implementación del contraste mediante índices, sin matrices de pesos."""
from comparar import here,data,np,pd,docs,check,MODELS,daily,direction
def verify():
    h,old=data()
    d=docs()
    met=pd.read_csv(here/'metricas.csv')
    comp=pd.read_csv(here/'contrastes.csv')
    check(len(met)==8 and len(comp)==30 and h.index.equals(pd.date_range('2025-01-01','2026-12-18')))
    q=dict(np.load('privado_tres.npz',allow_pickle=False))
    for k in ['M2-L','M2-LQ']:np.testing.assert_array_equal(q[k],old[k])
    for k,width in [('M2-LL',2048),('M2-LG',2304)]:
        x=np.load(k+'.npz',allow_pickle=False)['x']
        check(x.shape==(11053,width) and np.isfinite(x).all())
        np.testing.assert_allclose(np.linalg.norm(x,axis=1),1,atol=1e-5)
        series=pd.read_csv(k+'.csv',index_col=0,parse_dates=True).signal
        check(series.index.equals(pd.date_range('2024-04-23','2026-12-18')))
        series.index.freq='D'
        pd.testing.assert_series_equal(series,daily(d,direction(d,x)),check_names=False,atol=1e-10,rtol=0)
    for j,a in enumerate([.05,.01]):
        L={}
        for k,f in q.items():
            check(f.shape==(717,2) and np.isfinite(f).all() and np.all(f[:,1]<=f[:,0]+1e-8))
            e=h.y.to_numpy()-f[:,j]
            L[k]=np.maximum(e*a,e*(a-1))
            row=met[(met.modelo==k)&(met.alfa==a)].iloc[0]
            check(row.n==717 and row.excepciones==(e<0).sum())
            np.testing.assert_allclose(L[k].mean(),row.QL,atol=1e-12,rtol=0)
        for b in (7,14,28):
            r=np.random.default_rng(20261218)
            ix=(r.integers(717,size=(5000,(716+b)//b,1))+np.arange(b)).reshape(5000,-1)[:,:717]%717
            samples={k:v[ix].mean(axis=1) for k,v in L.items()}
            for t in comp[(comp.alfa==a)&(comp.bloque==b)].itertuples():
                s=100*(1-samples[t.candidato]/samples[t.base])
                g=100*(1-L[t.candidato].mean()/L[t.base].mean())
                np.testing.assert_allclose([g,*np.quantile(s,[.025,.975])],[t.ganancia,t.inferior,t.superior],atol=1e-10,rtol=0)
    print('Verificación correcta de 8 métricas de pérdida y 30 contrastes')
if __name__=='__main__':verify()
