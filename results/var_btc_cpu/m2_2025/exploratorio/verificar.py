"""Comprobación de controles anteriores, selección mensual y remuestreo independiente."""
from .estimar import json,pd,np,sys,out,panel,A
def main(market):
    z=panel(market).iloc[253:]
    old=pd.read_csv('privado_vd608.csv',float_precision='round_trip')
    p=np.load('privado_transicion/pronosticos_exploratorios.npz',allow_pickle=False)
    gap=abs(old[['q05','q01']].values-p['M1-D'][:608]).max()
    assert gap<1e-8
    prev=pd.read_csv('novedad_balance/metricas.csv').query("periodo=='total'").set_index(['modelo','alfa'])
    a=pd.read_csv(out/'metricas.csv').set_index(['periodo','modelo','alfa'])
    for model in ['M0','M1','M1-D']:
        for alpha in A:
            np.testing.assert_allclose(a.loc['desarrollo',model,alpha].QL,prev.loc[model,alpha].QL,atol=1e-10,rtol=0)
    r=pd.read_csv(out/'perfil.csv')
    t=pd.read_csv(out/'ajustes.csv')
    assert len(r)==840 and len(t)==168 and not t.duplicated(['mes','modelo']).any()
    assert (r.groupby(['mes','modelo']).size()==5).all()
    for row in t.itertuples():
        g=r[(r.mes==row.mes)&(r.modelo==row.modelo)]
        assert abs(g[g.rho==row.rho].objetivo.iloc[0]-g.objetivo.min())<1e-10
        assert row.n==(pd.Timestamp(row.mes+'-01')-pd.Timestamp('2024-04-23')).days
    tab=pd.read_csv(out/'contrastes.csv')
    y=z.y.values
    for j,alpha in enumerate(A):
        losses={}
        for k in p.files:
            q=p[k][:,j];h=y<q
            losses[k]=abs(y-q)*np.where(h,1-alpha,alpha)
            row=a.loc['total',k,alpha]
            assert row.excepciones==h.sum() and abs(losses[k].mean()-row.QL)<1e-10
        # Equivalencia con sumas de bloques circulares, incluido el último parcial.
        rng=np.random.default_rng(20261218)
        idx=rng.integers(717,size=(5000,52))
        def sums(x):
            v=np.r_[0,np.cumsum(np.r_[x,x[:14]])]
            return (v[idx[:,:51]+14]-v[idx[:,:51]]).sum(1)+v[idx[:,51]+3]-v[idx[:,51]]
        bounds=np.percentile(100*(1-sums(losses['M2-Q'])/sums(losses['M2-L'])),[2.5,97.5])
        s=tab.query("periodo=='total' and bloque==14 and base=='M2-L' and candidato=='M2-Q' and alfa==@alpha").iloc[0]
        np.testing.assert_allclose(bounds,[s.inferior,s.superior],atol=1e-8,rtol=0)
    assert a.cruces.sum()==0
    print('OK. Máximo error frente a 608 pares M1-D',gap)
if __name__=='__main__':main(sys.argv[1])
