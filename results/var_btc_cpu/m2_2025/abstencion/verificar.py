"""Verificación independiente de las reglas de margen y los agregados."""
from horizonte.piloto import cohort,project,np,pd,Path
from unittest.mock import patch
from sklearn.metrics import confusion_matrix
def run():
    d,k,m=cohort()
    with patch('horizonte.piloto.write'):
        project(d)
    a=Path('abstencion')
    metrics=pd.read_csv(a/'metricas.csv')
    joint=pd.read_csv(a/'conjunta.csv')
    daily=pd.read_csv(a/'diario.csv')
    assert (metrics.n==metrics[['VP','FP','FN_decididos','VN','abs_futuro','abs_vigente']].sum(axis=1)).all()
    assert (daily.n==daily.futuro+daily.vigente+daily.abstenciones).all()
    h=d.loc[k].copy()
    h['c']=list(''.join(Path('lectura_temporal_btc.txt').read_text().split()))
    b=h[m & h.c.isin(list('ABDU'))]
    y=b.c.isin(list('AB')).astype(int)*2-1
    for pct in (10,25,40):
        cut=d.loc[d.year==2024,'Qh'].abs().quantile(pct/100)
        p=(b.Qh>cut).astype(int)-(b.Qh< -cut).astype(int)
        cm=confusion_matrix(y,p,labels=[-1,0,1])
        r=metrics.query("muestra=='principal' and grupo=='total'").set_index('regla').loc['Q'+str(pct)]
        np.testing.assert_array_equal(cm[[0,2]].ravel(),r[['VN','abs_vigente','FP','FN_decididos','abs_futuro','VP']].to_numpy(dtype=int))
        j=joint.query("muestra=='principal'").set_index('regla').loc['Q'+str(pct)]
        tn,fp,fn,tp=confusion_matrix(b.c=='B',(p==1)&(b.Q>0)).ravel()
        assert (tp,fp)==(j.VP,j.FP)
    print('Recuentos y alertas verificados')
if __name__=='__main__':run()
