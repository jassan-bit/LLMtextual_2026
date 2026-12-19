from evaluar_as import *
from scipy.stats import chi2
def run():
    assert __debug__
    x,y,p=data()
    m=pd.read_csv(out/'metricas.csv')
    c=pd.read_csv(out/'contrastes.csv')
    d=pd.read_csv(out/'interaccion.csv')
    old=pd.read_csv(out.parent/'tres'/'metricas.csv')
    assert len(c)==84 and len(d)==18 and len(m)==32
    def close(s,t):np.testing.assert_allclose(s,t,atol=1e-9,rtol=0)
    for j,a in enumerate([.05,.01]):
        ls={}
        for k,v in p.items():
            e=y-v[:,j]
            ls[k]=np.maximum(e*a,e*(a-1))
            r=m[(m.alfa==a)&(m.modelo==k)].iloc[0]
            assert r.excepciones==(e<0).sum() and r.cruces==0
            z=(e<0)-a
            X=np.column_stack([np.ones(713),v[4:,j]]+[z[4-i:717-i] for i in range(1,5)])
            U=np.linalg.qr(X,mode='reduced')[0]
            assert np.linalg.matrix_rank(X)==6
            dq=chi2.sf(np.linalg.norm(U.T@z[4:])**2/(a*(1-a)),6)
            close([dq,ls[k].mean()],[r.p_DQ,r.QL])
            if k.startswith('SIM_'):
                f=old[(old.alfa==a)&(old.modelo==k[4:])].iloc[0]
                close([r.QL,r.p_DQ,r.p_UC,r.p_IND,r.p_CC],[f.QL,f.p_DQ,f.p_UC,f.p_IND,f.p_CC])
        for b in [7,14,28]:
            ix=(np.random.default_rng(20261218).integers(717,size=(5000,(716+b)//b,1))+np.arange(b)).reshape(5000,-1)[:,:717]%717
            S={k:l[ix].mean(1) for k,l in ls.items()}
            for t in c[(c.alfa==a)&(c.bloque==b)].itertuples():
                base=t.base;k=t.candidato
                samples=100*(S[base]-S[k])/S[base]
                close([t.ganancia,t.inferior,t.superior],[100*(ls[base]-ls[k]).mean()/ls[base].mean(),*np.quantile(samples,[.025,.975])])
            for t in d[(d.alfa==a)&(d.bloque==b)].itertuples():
                k=t.modelo
                v=ls['SIM_'+k]-ls['AS_'+k]+ls['AS_M2-L']-ls['SIM_M2-L']
                close([t.cambio_aporte_QL,t.inferior,t.superior],[v.mean(),*np.quantile(v[ix].mean(1),[.025,.975])])
    print('Verificados 32 resultados, 84 contrastes y 18 interacciones')
if __name__=='__main__':run()
