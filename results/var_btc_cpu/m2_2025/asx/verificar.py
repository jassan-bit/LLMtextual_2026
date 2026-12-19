"""Segunda comprobación por recurrencia directa y eliminación explícita de filas."""
from auditar import read,out,constraints,save,np,pd
def variation(u,B):
    U=np.linalg.qr(B,mode='reduced')[0]
    return np.linalg.norm(u-U@(U.T@u))**2

def main():
    assert __debug__
    x,pr,y=read()
    rows=pd.read_csv(out/'ventanas.csv')
    assert len(rows)==480 and not rows.duplicated(['modelo','mes','rho']).any()
    groups=x.index.strftime('%Y-%m').values
    signals={'M2-L':[],'M2-LL':['M2-LL'],'M2-LG':['M2-LG'],'M2-LQ':['Q']}
    stats=[];errors=[];deletions=0
    for t in rows.itertuples():
        n=t.n
        assert n==(groups<t.mes).sum()
        X=x.iloc[:n][['logn','D','L']+signals[t.modelo]].values
        r=x.lag.values[:n]
        H=np.column_stack([np.ones(n),(abs(r)+r)/2,(abs(r)-r)/2,X/abs(X).max(0)])
        for i in range(1,n):H[i]+=t.rho*H[i-1]
        for label in np.unique(groups[:n]):
            assert np.linalg.matrix_rank(H[groups[:n]!=label])==t.k
            deletions+=1
        S=np.column_stack([H[:,0],H[:,1]+H[:,2],H[:,3:]])
        for i,prev in [(1,t.vif_pos),(2,t.vif_neg)]:
            val=variation(H[:,i],H[:,[0]])/variation(H[:,i],np.delete(H,i,axis=1))
            errors.append(abs(val-prev))
        if t.modelo!='M2-L':
            v=[variation(A[:,-1],A[:,[0]])/variation(A[:,-1],A[:,:-1]) for A in [S,H]]
            errors.append(abs(v[1]-t.vif_llm))
            stats.append(dict(modelo=t.modelo,rho=t.rho,sim=v[0],asim=v[1],aumento=v[1]-v[0]))
        # Comprobar que cada rama prohíbe pendientes de signo o de orden incorrecto.
        G=constraints(X.shape[1])
        for i in (1,2):
            for wrong in ([.5,-1],[-1,-.5]):
                b=np.zeros((2,t.k));b[:,0]=[-1,-2];b[:,i]=wrong
                assert max(G@b.ravel())>0
    assert max(errors)<1e-8 and deletions==9840
    assert all(np.array_equal(y<pr['M2-L'][:,1],y<v[:,1]) for v in pr.values())
    v=pd.DataFrame(stats)
    assert v.aumento.min()>-1e-9
    save('colinealidad',v.groupby(['modelo','rho']).agg(vif_sim_mediana=('sim','median'),vif_as_mediana=('asim','median'),vif_as_max=('asim','max'),aumento_max=('aumento','max')).reset_index())
    print('Diseños',len(rows),'omisiones',deletions,'máxima discrepancia',max(errors))
if __name__=='__main__':main()
