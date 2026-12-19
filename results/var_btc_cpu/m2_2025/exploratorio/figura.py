"""Intervalos pareados por fecha de la comparación principal."""
from pathlib import Path
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as pt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'BTC717','font.family':'DejaVu Sans','text.color':'#17344c','axes.labelcolor':'#17344c','xtick.color':'#345369','ytick.color':'#17344c'})
out=Path('exploratorio')
d=pd.read_csv(out/'contrastes.csv').query("bloque==14 and base=='M2-L' and candidato=='M2-Q'").set_index(['alfa','periodo'])
fig,axes=pt.subplots(1,2,figsize=(12,5),sharey=True)
fig.subplots_adjust(left=.19,right=.97,top=.74,bottom=.25,wspace=.15)
fig.text(.03,.91,'Bitcoin   /   Cambio en la pérdida cuantílica al sustituir TF-IDF por Qwen',fontsize=16,weight='bold')
fig.text(.03,.845,'Ganancia porcentual de M2-Q frente a M2-L. Valores positivos favorecen a Qwen.',fontsize=11)
for ax,a,col in zip(axes,[.05,.01],['#00776d','#5255a5']):
    ax.set_title('VaR '+str(round(100*(1-a)))+' %',weight='bold',loc='left')
    ax.set_xlim(-4,4);ax.set_ylim(-.55,4.55)
    ax.axvspan(0,4,color='#f0f8f7');ax.axvline(0,c='#456075',lw=1)
    ax.axvline(1,c='#927425',ls='--',lw=1)
    ax.set_xticks([-4,-2,0,1,2,4])
    ax.set_yticks(range(5),['Sep–18 dic 2026  ·  109','Ene–ago 2026  ·  243','2025  ·  365','Desarrollo  ·  608','Total  ·  717'])
    for y,k in enumerate(['transicion','enero_agosto_2026','anual2025','desarrollo','total']):
        r=d.loc[a,k]
        ax.hlines(y,r.inferior,r.superior,color=col,lw=2.5)
        ax.scatter(r.ganancia,y,s=65 if y==4 else 35,c=col,zorder=5)
        ax.text(r.ganancia,y+.19,('%+.2f'%r.ganancia).replace('.',','),ha='center',fontsize=9,weight='bold')
    ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=7)
fig.text(.03,.105,'Intervalos del 95 % con 5.000 remuestreos de bloques de 14 días. La línea discontinua señala el umbral del 1 %.',fontsize=10)
fig.text(.03,.045,'El total reúne desarrollo y transición. Los dos primeros tramos de calendario forman el desarrollo. Evaluación histórica exploratoria.',fontsize=9)
fig.savefig(out/'ganancias.svg',metadata={'Date':None})
