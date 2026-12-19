from pathlib import Path
import pandas as pd, numpy as np
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
c=pd.read_csv(p/'contrastes.csv').query('bloque==14')
fig,axes=plt.subplots(1,2,figsize=(11.5,5.1))
fig.subplots_adjust(top=.70,bottom=.24,left=.115,right=.97,wspace=.39)
fig.text(.025,.907,'VaR de Bitcoin  |  ¿Qué cambia al separar subidas y caídas?',size=17,color='#163345',weight='bold')
fig.text(.025,.823,'Reducción de pérdida cuantílica en %  ·  717 días  ·  Intervalos bootstrap del 95 %',size=11,color='#345267')
for ax,tag,title in zip(axes,['asimetria','incremento'],['Asimétrico frente al simétrico de cada fila','Añadir un LLM al TF-IDF asimétrico']):
    ax.set_title(title,loc='left',weight='bold',size=11,pad=12)
    ax.axvline(0,color='#607987',ls='--',lw=1)
    for a,offset,color in [(.05,-.14,'#156187'),(.01,.14,'#b34922')]:
        t=c[(c.prueba==tag)&(c.alfa==a)]
        ax.errorbar(t.ganancia,np.arange(len(t))+offset,xerr=[t.ganancia-t.inferior,t.superior-t.ganancia],fmt='o',ms=6,capsize=3,color=color,label=f'VaR {100*(1-a):.0f} %')
    ax.set(yticks=np.arange(len(t)),yticklabels=['TF-IDF','+ Qwen','+ Llama','+ Gemma'][-len(t):],ylim=(len(t)-.5,-.5))
    ax.tick_params(length=0,pad=7)
    ax.spines[:].set_visible(False);ax.grid(axis='x',alpha=.25)
    ax.xaxis.set_major_locator(plt.MaxNLocator(5))
    ax.xaxis.set_major_formatter(lambda v,_:('%g'%v).replace('.',','))
axes[0].legend(loc='lower left',bbox_to_anchor=(0,-.41),frameon=False,ncol=2)
fig.text(.44,.085,'Valores positivos indican mejora. Las escalas de los ejes difieren.',size=10,color='#345267')
plt.rcParams['svg.fonttype']='none'
fig.savefig(p/'comparacion.svg')
fig.savefig('asx_resultado.png',dpi=90)
