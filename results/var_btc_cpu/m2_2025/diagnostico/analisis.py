import numpy as np,pandas as pd,sys,json
from pathlib import Path
from m0_m1_mc import panel,loss,ci,gain,backtest
assert __debug__
out=Path('diagnostico')
a=np.load('diagnostico_privado.npz',allow_pickle=False)
z=panel(sys.argv[1]).loc['2025']
y=z.y.to_numpy()
q=pd.read_csv('pronosticos.csv',index_col=0,parse_dates=True,float_precision='round_trip')
f=pd.read_csv('factor_2025.csv',index_col=0,parse_dates=True,float_precision='round_trip')
assert q.index.equals(z.index) and f.index.equals(z.index)
d=z.index.month
metrics=[];dates=[];cross=[];sens=[]
def save(name,rows,cols):
    pd.DataFrame(rows,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
for p in [.05,.01]:
    get=lambda key:a[key+str(p)]
    ref=q['M1_'+str(p)].values
    base=get('M2')
    b=loss(y,base,p)
    l=loss(y,ref,p)
    eff=get('contrib')
    np.testing.assert_allclose(eff.sum(axis=1),base,atol=1e-10)
    for name in ['M2','residual','PC1-3','PC1-5']:
        v=get(name)
        h=loss(y,v,p)
        ix=a[name+'0.01']>a[name+'0.05']
        metrics.append([name,p,h.mean(),gain(l,h),*ci(l,h,14),gain(b,h),*ci(b,h,14),*backtest(y,v,p),int(ix.sum()),gain(l[d>=10],h[d>=10])])
    for m in range(1,13):
        t=d==m
        dates.append([p,m,t.sum(),np.std(y[t]),np.mean(y[t]),np.min(y[t]),f.S[t].mean(),f.Q_std[t].mean(),ref[t].mean(),base[t].mean(),sum(y[t]<ref[t]),sum(y[t]<base[t]),l[t].sum(),b[t].sum(),(b[t]-l[t]).sum(),*eff[t].mean(axis=0)])
    for label,mask in [('T4',d>=10),('oct_nov',(d>=10)&(d<=11)),('nov',d==11),('dic',d==12)]:
        for name,v in [('M1',ref),('M2',base),('septiembre',get('fijo')),('sin_Q_sin_reajuste',base-eff[:,3])]:
            sens.append([label,p,name,int(mask.sum()),v[mask].mean(),int((y[mask]<v[mask]).sum()),loss(y[mask],v[mask],p).mean(),gain(l[mask],loss(y[mask],v[mask],p))])
delta=a['contrib0.01']-a['contrib0.05']
gap=a['M20.01']-a['M20.05']
np.testing.assert_allclose(delta.sum(1),gap,atol=1e-10)
c=gap>0
assert c.sum()==17
for m in list(range(1,13))+[0]:
    t=(d==m) if m else np.ones(len(d),bool)
    hit=t&c
    other=t&(gap-delta[:,3]>0)
    cross.append([m,t.sum(),int(hit.sum()),int(other.sum()),int((hit&~other).sum()),int((other&~c).sum()),gap[hit].mean() if hit.any() else None,gap[t].max(),*(delta[hit].mean(0) if hit.any() else [None]*4)])
save('variantes',metrics,'modelo alfa QL ganancia_M1 inferior_M1 superior_M1 ganancia_M2 inferior_M2 superior_M2 excepciones p_UC p_ind p_CC p_DQ exceso cruces ganancia_M1_T4')
save('mensual',dates,'alfa mes n desv_retorno media_retorno minimo_retorno S Q_std media_M1 media_M2 exc_M1 exc_M2 suma_M1 suma_M2 diferencia intercepto_inicial retorno volumen Q')
save('sensibilidad',sens,'periodo alfa modelo n q_medio excepciones QL ganancia_M1')
save('cruces',cross,'mes dias cruces sin_Q desaparecen aparecen amplitud_media max_diferencia intercepto_inicial retorno volumen Q')
