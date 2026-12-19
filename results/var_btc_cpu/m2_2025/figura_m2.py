import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd,numpy as np
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#16324a','axes.labelcolor':'#16324a',
 'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,
 'xtick.color':'#475f70','ytick.color':'#304d62','svg.hashsalt':'BTCM2','svg.fonttype':'none'})
d=pd.read_csv('comparaciones.csv').query('bloque==14')
d=d[d.ampliado.isin(['M2','M1-D+Q','M2+S','M1-D+S+Q'])]
labels=['M2 frente a M0','M2 frente a M1','M2 frente a M1-D','Añadir Q a M1-D','Añadir Q a M1 + fuente','Añadir Q a M1-D + fuente']
fig,axes=plt.subplots(1,2,figsize=(12,5.5),sharex=True)
fig.subplots_adjust(left=.218,right=.97,top=.735,bottom=.215,wspace=.15)
fig.text(.025,.92,'Bitcoin   /   Cambio de pérdida cuantílica al incorporar Qwen',fontsize=17,weight='bold')
fig.text(.025,.846,'Evaluación retrospectiva de 2025    ·    365 pronósticos diarios    ·    Valores positivos favorecen al modelo con Qwen',fontsize=11)
l=min(d.inferior.min(),0);u=max(d.superior.max(),0)
w=u-l
for ax,p in zip(axes,[.05,.01]):
    t=d[d.alfa==p].reset_index(drop=True)
    assert list(t.base)==['M0','M1','M1-D','M1-D','M1+S','M1-D+S']
    ax.axvline(0,color='#475f70',lw=1)
    ax.set_xlim(l-.05*w,u+.05*w)
    ax.set_ylim(5.6,-.65)
    ax.set_title(f'VaR {1-p:.0%}',loc='left',weight='bold',pad=9)
    ax.set_yticks(range(6),labels if p==.05 else ['']*6)
    ax.tick_params(length=0,pad=8)
    ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    ax.grid(axis='x',color='#e2ebef')
    ax.set_axisbelow(True)
    for i,r in t.iterrows():
        c='#00766b' if r.ganancia_pct>0 else '#ad4e29'
        ax.plot([r.inferior,r.superior],[i,i],color=c,lw=2.4,alpha=.72)
        ax.scatter(r.ganancia_pct,i,color=c,s=45,zorder=3)
        ax.text(r.ganancia_pct,i-.19,f'{r.ganancia_pct:+.2f}%'.replace('.',','),color=c,ha='center',weight='bold',size=9)
fig.text(.025,.09,'Las líneas muestran intervalos descriptivos del 95 % por remuestreo emparejado en bloques circulares de 14 días.',size=10)
fig.text(.025,.046,'Q es el primer componente de las representaciones diarias. El control de fuente es la proporción de titulares de NewsBTC.',size=9)
fig.savefig('comparacion.svg',metadata={'Date':None})
fig.savefig('vista.png',dpi=85)
