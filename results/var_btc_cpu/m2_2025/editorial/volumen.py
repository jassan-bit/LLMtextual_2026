"""Segundo momento de un titular uniforme por fecha y fuente, sin muestreo aleatorio."""
from estudio import read,save
import numpy as np,pandas as pd
dates,i,j,x=read()
p=pd.read_csv('base_pca.csv',float_precision='round_trip')
v=pd.DataFrame({'fecha':dates[i],'medio':j,'valor':(x-p['mean'].values)@p.pc1.values})
g=v.groupby(['fecha','medio']).valor
mean=g.mean().unstack()
sq=v.valor.pow(2).groupby([v.fecha,v.medio]).mean().unstack()
n=g.size().unstack()
rows=[]
for year in (2025,2026):
    t=mean.loc[mean.index.year==year,[1,2]].dropna()
    single=(sq.loc[t.index,[1,2]].mean()-t.mean()**2)**.5
    std=t.std(ddof=0)
    nn=n.loc[t.index,[1,2]].mean()
    rows.append([year,len(t),*nn,*std,*single,std[2]/std[1],single[2]/single[1]])
save('volumen',rows,'periodo dias n_NewsBTC n_Yahoo desv_NewsBTC desv_Yahoo un_titular_NewsBTC un_titular_Yahoo razon_media razon_uno')
