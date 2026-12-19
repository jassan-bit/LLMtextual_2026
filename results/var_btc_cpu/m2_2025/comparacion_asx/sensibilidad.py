"""Referencia nula para eventos raros. No simula retornos ni reestima el VaR."""
from evaluar_as import data,save,np,pd,out
from scipy.stats import chi2
a=.01
def simulate():
    x,y,P=data()
    names=[k for k in P if k.startswith('AS_')]
    q=np.column_stack([P[k][:,1] for k in names])
    h=(y[:,None]<q).astype(float)
    B=100000;batch=500;seed=20261219;rng=np.random.default_rng(seed)
    # Gram de constante y rezagos sin centrar. La constante mantiene el mismo espacio.
    Q=q[4:]-q[4:].mean(0)
    Q/=np.linalg.norm(Q,axis=0)
    def calc(H):
        Y=H[:,4:]-a
        X=np.stack([np.ones_like(Y)]+[H[:,4-i:717-i] for i in range(1,5)],axis=2)
        Xt=X.transpose(0,2,1)
        M=np.linalg.pinv(Xt@X,hermitian=True)
        b=(Xt@Y[:,:,None])
        v=M@b
        base=(b*v).sum((1,2))
        R=Xt@Q
        gap=1-(R*(M@R)).sum(1)
        assert gap.min()>1e-8
        inc=(Y@Q-(R*v).sum(1))**2/gap
        return np.column_stack([base,base[:,None]+inc])/(a*(1-a))
    obs=np.array([calc(h[:,i][None,:])[0,i+1] for i in range(4)])
    m=pd.read_csv(out/'metricas.csv').query('alfa==0.01').set_index('modelo')
    np.testing.assert_allclose(chi2.sf(obs,6),m.loc[names,'p_DQ'],atol=1e-10)
    count=np.zeros(4,int);reject=count.copy()
    lim=chi2.ppf(.95,[6]*4)
    for _ in range(B//batch):
        H=(rng.random((batch,717))<a).astype(float)
        vals=calc(H)[:,1:]
        count+=(vals>=obs-1e-9).sum(0)
        reject+=(vals>lim).sum(0)
    rows=[]
    for k,D,N,F in zip(names,obs,count,reject):
        p=(1+N)/(1+B)
        rows.append(dict(diseno=k,DQ=D,B=B,semilla=seed,superan_o_igualan=N,p_MC=p,error_MC=np.sqrt(p*(1-p)/B),rechazo_asintotico_nominal_05=F/B))
    save('sensibilidad_dq',rows)
if __name__=='__main__':simulate()
