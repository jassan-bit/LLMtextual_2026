"""Panel descriptivo del factor, sin retornos ni registros por titular."""
import json
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#142C45','axes.labelcolor':'#213C57',
                     'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,
                     'xtick.color':'#43576a','ytick.color':'#43576a','svg.hashsalt':'BTC1701','svg.fonttype':'none'})
d=pd.read_csv('factor_diario.csv',parse_dates=['day_utc'])
a=json.loads(Path('pca.json').read_text())
fig,(ax,b)=plt.subplots(1,2,figsize=(12,4.5),gridspec_kw={'width_ratios':[2.5,1]})
fig.subplots_adjust(left=.06,right=.975,top=.76,bottom=.21,wspace=.23)
fig.text(.06,.91,'Bitcoin   /   Factor diario de titulares',size=17,weight='bold')
fig.text(.06,.835,'Qwen2.5-1.5B-Instruct    ·    Entrenamiento    ·    22 abr – 30 dic 2024 (UTC)',color='#45637d')
for p in [ax,b]:
    p.grid(axis='y',color='#e4ebf0',lw=.8)
    p.set_axisbelow(True)
    p.tick_params(length=0,pad=6)
ax.axhline(0,lw=.8,color='#8FA6B0')
ax.plot(d.day_utc,d.Q_std.where(d.n>0),color='#166886',lw=1.2)
ax.scatter(d.loc[d.n==0,'day_utc'],np.zeros(3),s=35,facecolor='#d66d29',zorder=5)
ax.set_xticks(pd.date_range('2024-05-01','2024-12-01',freq='MS'),['May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'])
ax.set_xlim(d.day_utc.min()-pd.Timedelta('2d'),d.day_utc.max())
ax.set_ylabel('Q estandarizado')
b.bar(range(5),a['variance'],color=['#087768']+['#8cbbbc']*4,width=.68)
b.set_xticks(range(5),['PC1','PC2','PC3','PC4','PC5'])
b.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
b.set_title('Varianza explicada',size=11,loc='left',weight='bold',pad=10)
b.set_ylim(0,max(a['variance'])*1.25)
for j,y in enumerate(a['variance']):b.text(j,y+.025*a['variance'][0],f'{y:.1%}'.replace('.',','),ha='center',fontsize=9)
fig.text(.06,.055,'Los puntos naranjas indican días sin titulares. El signo de Q es convencional y no señala por sí solo mayor o menor riesgo.',size=9)
fig.savefig('factor.svg',metadata={'Date':None})
fig.savefig('vista.png',dpi=85)
