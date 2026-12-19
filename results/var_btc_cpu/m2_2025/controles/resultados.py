from pathlib import Path
import numpy as np,pandas as pd
from m0_m1_mc import gain,loss,ci,backtest
out=Path('controles')
a=np.load('privado_controles.npz',allow_pickle=False)
y=a['y'];has=a['has'];active=a['active']
assert len(y)==243 and has.sum()==158 and active.sum()==240
models=['V','VR','VD','VDR','sinB_V','sinB_VR','sinB_VD','sinB_VDR','solo_factor']
pairs=[('V','VR'),('V','VD'),('VD','VR'),('VD','VDR'),('sinB_V','sinB_VR'),('sinB_VD','sinB_VDR'),('V','solo_factor'),('VR','solo_factor'),('VR','sinB_VR')]
metrics=[];comparisons=[];delays=[];refits=[];placebos=[];periods=[];checks=[]
def write(tag,rows,names):
    pd.DataFrame(rows,columns=names.split()).to_csv(out/(tag+'.csv'),index=False,float_format='%.12g')
for j,p in enumerate([.05,.01]):
    L={k:loss(y,a[k][:,j],p) for k in a.files if k not in ('y','has','active')}
    assert abs(gain(L['V'],L['VR'])-[.0593938740113,2.66535827713][j])<1e-7
    for k in models:
        q=a[k][:,j]
        np.testing.assert_allclose(L[k],np.maximum(p*(y-q),(p-1)*(y-q)),atol=1e-12,rtol=0)
        metrics.append([p,k,L[k].mean(),*backtest(y,q,p),int((a[k][:,1]>a[k][:,0]+1e-8).sum())])
    for base,m in pairs:
        u,v=L[base],L[m]
        for block in [7,14,28]:
            comparisons.append([p,base,m,block,gain(u,v),*ci(u,v,block),(u-v).sum()])
        for label,mask in [('con_B',has),('sin_B',~has),('comunes',active)]:
            periods.append([p,base,m,label,int(mask.sum()),gain(u[mask],v[mask]),(u[mask]-v[mask]).sum()])
    # Diferencia de ganancias en puntos porcentuales, mismos índices en ambos contrastes.
    rng=np.random.default_rng(20261218)
    ix=((rng.integers(243,size=(5000,18,1))+np.arange(14))%243).reshape(5000,-1)[:,:243]
    def boot(k,m):
        return 100*(1-L[m][ix].mean(1)/L[k][ix].mean(1))
    for k,m in [('V','VR'),('VD','VDR')]:
        delta=boot(k,m)-boot('sinB_'+k,'sinB_'+m)
        checks.append([p,k,gain(L[k],L[m])-gain(L['sinB_'+k],L['sinB_'+m]),*np.percentile(delta,[2.5,97.5])])
        aligned=gain(L[k],L[m])
        fake=[]
        for h in range(1,91):
            r=L[m+str(h)]
            g=gain(L[k],r)
            fake.append(g)
            delays.append([p,m,h,g,gain(r,L[m])])
        fake=np.array(fake)
        placebos.append([p,m,aligned,fake.min(),np.median(fake),fake.max(),int((fake>=aligned).sum()),int((fake>0).sum()),aligned-np.median(fake)])
    for h in [0,1,7,14,28,56]:
        m='lag'+str(h)
        refits.append([p,h,L[m].mean(),gain(L['lag_base'],L[m]),gain(L[m],L['lag0']),*ci(L[m],L['lag0'],14)])
write('metricas',metrics,'alfa modelo QL excepciones UC IND CC DQ exceso cruces')
write('comparaciones',comparisons,'alfa base ampliado bloque ganancia inferior superior ahorro_acumulado')
write('subgrupos',periods,'alfa base ampliado grupo n ganancia ahorro_acumulado')
write('dependencia',checks,'alfa base diferencia_pp inferior superior')
write('placebos',placebos,'alfa modelo alineado minimo mediana maximo igual_o_mejor positivos brecha_pp')
write('retardos',delays,'alfa modelo dias ganancia ventaja_alineada')
write('reestimacion',refits,'alfa dias QL ganancia_base ventaja_alineada inferior superior')
