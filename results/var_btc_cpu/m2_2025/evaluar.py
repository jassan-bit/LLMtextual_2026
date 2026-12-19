"""Evaluación retrospectiva emparejada de VaR sobre las mismas fechas."""
from fijo import verify,Path,json
from m0_m1_mc import panel,gain,ci,loss,backtest
import sys,numpy as np,pandas as pd
from scipy.stats import binomtest
verify()
design=json.loads(Path('diseno.json').read_text())
z=panel(sys.argv[1]).loc['2025']
y=z.y.to_numpy()
assert len(y)==365 and z.index.is_unique
def read(tag):
    f=pd.read_csv('pred_'+tag+'.csv',index_col=0,parse_dates=True,float_precision='round_trip')
    assert z.index.equals(f.index) and np.isfinite(f.values).all()
    return f
a=read('base')
if len(sys.argv)>2:
    design={k:v for k,v in design.items() if 'Q' not in v}
else:
    a=a.join(read('qwen'))
    fits=pd.concat([pd.read_csv('fit_'+k+'.csv') for k in ['base','qwen']],ignore_index=True)
    assert len(fits)==216 and fits.inicios_validos.min()>=1
    fits.to_csv('ajustes.csv',index=False)
assert a.shape==(365,2*len(design))
original=pd.read_csv('lexico_2025/metricas.csv')
pairs=[('M0','M1'),('M1','M1-D'),('M0','M2'),('M1','M2'),('M1-D','M2'),('M1-D','M1-D+Q'),('M1+S','M2+S'),('M1-D+S','M1-D+S+Q')]
metrics=[];intervals=[];windows=[];ordered=[];losses={}
for p in [.05,.01]:
    L={};R={}
    for name in design:
        low=a[name+'_0.01'].values
        high=a[name+'_0.05'].values
        q=a[name+'_'+str(p)].values
        h=y<q
        L[name]=loss(y,q,p)
        np.testing.assert_allclose(L[name],np.where(h,(1-p)*(q-y),p*(y-q)),atol=1e-13,rtol=0)
        losses[name+'_'+str(p)]=L[name]
        r=(np.minimum if p==.01 else np.maximum)(low,high)
        R[name]=loss(y,r,p)
        k,uc,ind,cc,dq,ex=backtest(y,q,p)
        exact=binomtest(int(k),len(y),p).pvalue
        cross=int((low>high).sum())
        metrics.append([name,p,len(y),L[name].mean(),k,1-k/len(y),uc,ind,cc,dq,exact,ex,cross])
        ordered.append([name,p,R[name].mean(),*backtest(y,r,p)])
        if name in ('M0','M1','M1-D'):
            ref=original[(original.modelo==name)&(original.alfa==p)].iloc[0]
            np.testing.assert_allclose([L[name].mean(),k,uc,ind,cc,dq,ex,cross],
              ref[['QL','excepciones','p_UC','p_ind','p_CC','p_DQ','exceso_medio','cruces']].values.astype(float),atol=1e-8,rtol=0)
    for b,m in pairs:
        if m not in design:continue
        for block in [14,7,28]:
            intervals.append([p,b,m,block,(L[b]-L[m]).mean(),gain(L[b],L[m]),*ci(L[b],L[m],block),gain(R[b],R[m])])
        for period,mask in [('T'+str(t),z.index.quarter==t) for t in range(1,5)]+[('con_noticias',z.n.to_numpy()>0)]:
            windows.append([p,b,m,period,int(mask.sum()),gain(L[b][mask],L[m][mask])])
print('Controles replicados',flush=True)
if len(sys.argv)>2:sys.exit()
for path,rows,names in [
 ('metricas',metrics,'modelo alfa n QL excepciones cobertura p_UC p_ind p_CC p_DQ p_binomial exceso_medio cruces'),
 ('comparaciones',intervals,'alfa base ampliado bloque diferencia_QL ganancia_pct inferior superior ganancia_ordenada_pct'),
 ('periodos',windows,'alfa base ampliado periodo n ganancia_pct'),
 ('ordenadas',ordered,'modelo alfa QL excepciones p_UC p_ind p_CC p_DQ exceso_medio')]:
    pd.DataFrame(rows,columns=names.split()).to_csv(path+'.csv',index=False,float_format='%.12g')
a.to_csv('pronosticos.csv',index_label='target_utc',float_format='%.17g')
pd.DataFrame(losses,index=z.index).to_csv('perdidas.csv',index_label='target_utc',float_format='%.17g')
