"""Segunda comprobación por recursión explícita y descomposición singular."""
from auditar import panel,names,np,pd,out,save,checked,Path
from unittest.mock import patch
from operativo import motor
def verify():
    x=panel()
    a=pd.read_csv(checked(Path('ajustes.csv').read_bytes(),'7439324cb0b46a7ca8230cd6aad904204da37e921c6c9a07aea830bad726ce7d'))
    w=pd.read_csv(out/'ventanas.csv')
    assert len(w)==125 and w.rango.eq(6).all() and w.rango_L.eq(5).all() and w.rango_conjunto.eq(12).all()
    old=a[a.modelo.isin(['M2-L','M2-Q'])].merge(w,left_on=['mes','n','rho'],right_on=['corte','n','rho'],validate='many_to_one')
    assert len(old)==48
    old[['mes','modelo','rho','fraccion_Q','VIF_Q']].to_csv(out/'persistencias_previas.csv',index=False)
    gap=0
    for row in w.itertuples():
        h=np.column_stack([np.ones(row.n),x[names].iloc[:row.n].values])
        h[:,2:]/=np.max(abs(h[:,2:]),axis=0)
        for j in range(1,len(h)):h[j]+=row.rho*h[j-1]
        def err(k):
            U,s,_=np.linalg.svd(h[:,:k],full_matrices=False)
            assert s.min()>s.max()*1e-10
            return np.linalg.norm(h[:,-1]-U@(U.T@h[:,-1]))**2
        gap=max(gap,abs(err(1)/err(5)-row.VIF_Q),abs(err(5)/err(4)-row.fraccion_tras_L))
    assert gap<1e-7
    s=pd.read_csv(out/'sensibilidad.csv')
    assert len(s)==165 and s.rango.eq(6).all()
    X=x[names[1:]].to_numpy(copy=True)
    X[:,-1]=X[:,-2]
    for rho in w.rho.unique():
        try:motor.design(x.abs_lag.values,X,rho,len(x))
        except ValueError as e:assert 'Rango' in str(e)
        else:raise AssertionError('No se detectó la duplicación')
    print('125 diseños validados. Diferencia máxima',gap)
if __name__=='__main__':
    assert __debug__
    with patch.object(motor,'fit',side_effect=AssertionError),patch.object(motor,'linprog',side_effect=AssertionError):verify()
