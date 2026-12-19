from diagnostico import inputs,save,pd,np,out
from statistics import stdev
def verify():
    x,p,share,r=inputs()
    idx=pd.date_range('2024-04-23','2026-12-18')
    vol=np.array([stdev(r.loc[t-pd.Timedelta(days=20):t-pd.Timedelta(days=1)]) for t in idx])
    s=np.array([np.mean(vol[:i]<vol[i])+.5*np.mean(vol[:i]==vol[i]) for i in range(253,len(idx))])
    np.testing.assert_allclose(s,x.S,atol=1e-12)
    table=pd.read_csv(out/'contrastes.csv').query("bloque==14 and base=='M2-L' and candidato=='M2-Q'").set_index(['alfa','medida'])
    w=np.random.default_rng(20261218).integers(717,size=(5000,52))
    ids=((w[:,:,None]+np.arange(14))%717).reshape(5000,-1)[:,:717]
    high=s>=.75;y=x.y.values
    rows=[]
    for j,a in enumerate([.05,.01]):
        def score(q):
            e=y-q
            return np.maximum(a*e,(a-1)*e)
        u,v=[score(p[k][:,j]) for k in ['M2-L','M2-Q']]
        for tag,m in [('estres',high),('resto',~high)]:
            du=np.where(m,u,0)[ids].sum(1);dv=np.where(m,v,0)[ids].sum(1)
            ci=np.percentile(100*(1-dv/du),[2.5,97.5])
            np.testing.assert_allclose(ci,table.loc[(a,'ganancia_'+tag),['inf','sup']].values,atol=1e-8,rtol=0)
            l=y<p['M2-L'][:,j];q=y<p['M2-Q'][:,j]
            for case,c in [('ambas',l&q),('solo_L',l&~q),('solo_Q',q&~l),('ninguna',~q&~l)]:
                z=m&c
                rows.append(dict(alfa=a,grupo=tag,excepcion=case,dias=z.sum(),aporte_d=(u-v)[z].sum()))
    save('atribucion',rows)
    print('717 rangos y cuatro intervalos verificados')
if __name__=='__main__':verify()
