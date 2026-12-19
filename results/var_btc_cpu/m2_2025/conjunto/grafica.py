from pathlib import Path
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#132e46','axes.labelcolor':'#1d394c',
 'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,
 'xtick.color':'#43576a','ytick.color':'#304d62','svg.hashsalt':'btcjoint','svg.fonttype':'none'})
out=Path('conjunto')
fig,(ax,b)=plt.subplots(1,2,figsize=(12.5,5.7),gridspec_kw={'width_ratios':[1,1.2]})
fig.subplots_adjust(left=.136,right=.97,top=.73,bottom=.22,wspace=.28)
fig.text(.035,.92,'VaR diario de Bitcoin    /    ¿Qué cambia al añadir el factor textual?',size=16,weight='bold')
fig.text(.035,.842,'Ganancia en pérdida cuantílica frente al modelo con volumen. Un valor positivo favorece a Qwen.',size=11)
for a in (ax,b):
    a.set_axisbelow(True)
    a.tick_params(length=0,pad=6)
ax.axvline(0,color='#556576',lw=1)
ax.grid(axis='x',color='#e3ebf0')
ax.set_title('Selección mensual con límite 0,95',loc='left',weight='bold',size=11,pad=14)
ax.set_ylim(3.65,-.7)
ax.set_yticks(range(4),['2025  ·  95 %','2025  ·  99 %','2026  ·  95 %','2026  ·  99 %'])
ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
b.set_title('Misma persistencia fija en los dos modelos',loc='left',weight='bold',size=11,pad=14)
b.axhline(0,color='#556576',lw=1)
b.grid(axis='y',color='#e3ebf0')
b.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
for i,yr in enumerate(['25','26']):
    color=['#456a85','#007565'][i]
    g=pd.read_csv(out/f'r{yr}_ganancias.csv').query('limite==0.95 and bloque==14')
    f=pd.read_csv(out/f'r{yr}_fija.csv')
    for j,p in enumerate([.05,.01]):
        r=g.loc[g.alfa==p].iloc[0]
        y=i*2+j
        ax.plot([r.inferior,r.superior],[y,y],lw=2.6,color=color)
        ax.scatter(r.ganancia,y,s=50,color=color,zorder=3)
        ax.text(r.ganancia,y-.21,f'{r.ganancia:+.2f} %'.replace('.',','),color=color,ha='center',size=10,weight='bold')
        sub=f[f.alfa==p]
        b.plot(range(7),sub.ganancia,linestyle=['-','--'][j],marker=['o','s'][j],markersize=4.5,label=f'20{yr}  ·  {1-p:.0%}',color=color)
b.set_xticks(range(7),['0','0,5','0,8','0,9','0,95','0,98','0,997'])
b.legend(loc='upper center',bbox_to_anchor=(.5,-.10),frameon=False,ncol=4,fontsize=8,columnspacing=.8,handlelength=2)
fig.text(.035,.054,'2026 incluye enero a agosto. Los segmentos de la izquierda muestran intervalos descriptivos del 95 % con bloques de 14 días.',size=10)
fig.savefig(out/'comparacion.svg',metadata={'Date':None})
fig.savefig('preview26.png',dpi=85)
