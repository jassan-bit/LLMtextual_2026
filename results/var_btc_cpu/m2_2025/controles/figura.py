from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd,numpy as np
out=Path('controles')
d=pd.read_csv(out/'retardos.csv').query("modelo=='VR' and alfa==0.01")
g=pd.read_csv(out/'comparaciones.csv').query("alfa==0.01 and bloque==14")
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#17384b','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':'#375367','ytick.color':'#375367','svg.fonttype':'none','svg.hashsalt':'ctrlBTC'})
fig,(ax,b)=plt.subplots(1,2,figsize=(13,5.8),gridspec_kw={'width_ratios':[1,1.28]})
fig.subplots_adjust(left=.18,right=.97,wspace=.29,top=.73,bottom=.22)
fig.text(.03,.91,'VaR de Bitcoin al 99 %   /   ¿Importa la fecha del texto?',size=17,weight='bold')
fig.text(.03,.833,'Enero–agosto de 2026    ·    243 días    ·    Una ganancia positiva indica menor pérdida cuantílica.',size=11)
for a in [ax,b]:
    a.set_axisbelow(True)
    a.tick_params(length=0,pad=6)
ax.axvline(0,c='#576d81',lw=1)
ax.set_title('Ganancia frente al control indicado',size=11,weight='bold',loc='left',pad=13)
ax.set_yticks(range(4),['Qwen sobre volumen','Diccionario sobre volumen','Qwen sobre diccionario¹','Qwen sin Bitcoin.com²'])
ax.set_ylim(3.65,-.7)
ax.set_xlim(-13,14)
ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0))
ax.grid(axis='x',color='#e3ebf0')
for i,k in enumerate([0,1,3,4]):
    r=g.iloc[k]
    c='#0b706d' if r.ganancia>0 else '#b64524'
    ax.plot([r.inferior,r.superior],[i,i],color=c,lw=2)
    ax.scatter(r.ganancia,i,s=45,color=c,zorder=3)
    ax.text(r.ganancia,i-.18,f'{r.ganancia:+.2f} %'.replace('.',','),color=c,ha='center',weight='bold')
b.set_title('Qwen sobre volumen al retrasar el factor',size=11,weight='bold',loc='left',pad=13)
b.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
b.grid(axis='y',color='#e3ebf0')
b.scatter(d.dias,d.ganancia,color='#39658b',s=16)
b.axhline(g.iloc[0].ganancia,color='#b64524',lw=1.7,label='Sin retraso  +2,67 %')
b.axhline(d.ganancia.median(),color='#0b706d',lw=1.7,ls='--',label='Mediana  +3,74 %')
b.set_ylim(0,6.8)
b.set_xlim(0,91)
b.set_xticks([1,15,30,45,60,75,90])
b.legend(frameon=False,ncol=2,fontsize=9,loc='upper left')
b.set_xlabel('Días de retraso adicional')
fig.text(.03,.082,'¹ Se conservan volumen y diccionario.   ² La fuente se retira de ambos modelos en 2026.   Las líneas de la izquierda indican intervalos del 95 %.',size=9)
fig.text(.03,.035,'Los 90 retrasos mantienen los parámetros y el estado inicial de cada mes. Comparten fechas y no son ensayos independientes.',size=9)
fig.savefig(out/'figura.svg',metadata={'Date':None})
fig.savefig('preview_ctrl.png',dpi=83)
