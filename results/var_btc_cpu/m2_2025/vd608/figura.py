from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
d=Path('vd608')
t=pd.read_csv(d/'mensual.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':'#12314a','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':'#344f68','ytick.color':'#385470','svg.fonttype':'none','svg.hashsalt':'vd608'})
fig,(a,b)=plt.subplots(2,1,figsize=(12,5.5),sharex=True,gridspec_kw={'height_ratios':[1.6,1]})
fig.subplots_adjust(top=.75,bottom=.19,left=.065,right=.976,hspace=.36)
fig.text(.04,.915,'Bitcoin   /   Excepciones mensuales del control con diccionario',size=16,weight='bold')
fig.text(.04,.84,'CAViaR conjunto    ·    608 pronósticos a un día    ·    Enero de 2025 a agosto de 2026',size=11)
for ax,c,l,col in [(a,5,'95 %','#0d7077'),(b,1,'99 %','#994621')]:
    x=t.loc[t.cola==c,'excepciones'].to_numpy()
    ax.set_axisbelow(True)
    ax.axvspan(11.5,19.5,color='#eff4f8',zorder=0)
    ax.axvline(11.5,color='#a1b6c6',lw=1)
    ax.set_xlim(-.5,19.5)
    ax.set_ylim(0,x.max()+.85)
    ax.bar(range(20),x,width=.63,color=col)
    ax.set_yticks(range(0,x.max()+1))
    ax.grid(axis='y',color='#dce7ee')
    ax.tick_params(length=0,pad=6)
    ax.set_title(f'VaR {l}    ·    {x.sum()} excepciones',loc='left',size=11,weight='bold')
    for j,n in enumerate(x):
        ax.text(j,n+.1,str(n),ha='center',size=9,color=col if n else '#61778a')
b.set_xticks(range(20),('Ene 25,Feb,Mar,Abr,May,Jun,Jul,Ago,Sep,Oct,Nov,Dic,Ene 26,Feb,Mar,Abr,May,Jun,Jul,Ago').split(','))
fig.text(.04,.048,'Una excepción ocurre cuando el retorno diario cae por debajo del cuantil previsto. Las ocho del 99 % también están entre las 35 del 95 %.',size=9)
fig.savefig(d/'mensual.svg',metadata={'Date':None})
fig.savefig('vdpreview.png',dpi=82)
