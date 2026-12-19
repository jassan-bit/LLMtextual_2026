import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
import pandas as pd
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'717LQ','font.family':'DejaVu Sans','text.color':'#163448','xtick.color':'#345369','ytick.color':'#17344c'})
out=Path(__file__).resolve().parent
t=pd.read_csv(out/'contrastes.csv').query("bloque==14 and base=='M2-L' and candidato=='M2-LQ'").set_index(['alfa','periodo'])
fig,axes=plt.subplots(1,2,figsize=(11,4.9),sharey=True)
fig.subplots_adjust(top=.73,bottom=.25,left=.21,right=.96,wspace=.13)
fig.text(.025,.9,'¿Cuánto cambia la pérdida del VaR de Bitcoin al añadir Qwen a TF-IDF?',fontsize=15,weight='bold')
fig.text(.025,.82,'Ganancia porcentual de M2-LQ frente a M2-L. Una cifra positiva favorece añadir Qwen.',fontsize=11)
for a,ax in zip([.05,.01],axes):
    ax.set_xlim(-1,1.65);ax.set_ylim(-.55,3.65)
    ax.axvspan(0,1.65,color='#eff8f6')
    ax.axvline(0,color='#577689',lw=1);ax.axvline(1,color='#937a22',ls='--',lw=1)
    ax.set_title('VaR '+str(round(100*(1-a)))+' %',weight='bold',loc='left')
    ax.set_yticks([3,2,1,0],['Total   ·   717 días','2025   ·   365','Ene–ago 2026   ·   243','Sep–18 dic 2026   ·   109'])
    ax.set_xticks([-1,-.5,0,.5,1,1.5],['−1','−0,5','0','0,5','1','1,5'])
    ax.tick_params(length=0,pad=7);ax.spines[:].set_visible(False)
    for k,y in zip(['total','anual2025','ene_ago26','transicion'],[3,2,1,0]):
        r=t.loc[a,k];c='#b24722' if y==3 else '#23617f'
        ax.hlines(y,r.inferior,r.superior,lw=3,color=c)
        ax.scatter(r.ganancia,y,c=c,s=58,zorder=4)
        ax.text(r.ganancia,y+.19,('%+.3f'%r.ganancia).replace('.',','),ha='center',color=c,weight='bold')
fig.text(.025,.105,'Intervalos del 95 % con 5.000 remuestreos de bloques de 14 días. La línea discontinua indica una ganancia del 1 %.',fontsize=10)
fig.text(.025,.048,'Evaluación histórica exploratoria. El total incluye los tres periodos mostrados.',fontsize=10)
fig.savefig(out/'comparacion.svg',metadata={'Date':None})
