from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
p=Path(__file__).resolve().parent
df=pd.read_csv(p/'contrastes.csv').query("base=='M2-L' and bloque==14")
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','pdf.fonttype':42})
fig,axes=plt.subplots(1,2,figsize=(10.8,4.55),sharex=True)
fig.subplots_adjust(left=.105,right=.975,top=.725,bottom=.245,wspace=.37)
fig.text(.025,.91,'¿Mejora el VaR de Bitcoin al añadir un LLM a TF-IDF?',size=17,weight='bold',color='#112f44')
fig.text(.025,.835,'Ganancia en pérdida cuantílica frente a M2-L  ·  717 días  ·  Intervalos bootstrap del 95 %',size=11,color='#355467')
mx=df[['inferior','superior']].abs().max().max()*1.21
for ax,a in zip(axes,[.05,.01]):
    ax.set_title('VaR al %d %%'%round(100*(1-a)),fontsize=12,weight='bold',loc='left')
    ax.axvline(0,color='#667b87',ls='--',lw=1.25)
    part=df[df.alfa==a].set_index('candidato')
    for i,(k,c) in enumerate(zip(['M2-LQ','M2-LL','M2-LG'],['#226587','#a64929','#007368'])):
        r=part.loc[k]
        ax.plot([r.inferior,r.superior],[i,i],color=c,lw=2,marker='|',ms=10)
        ax.plot(r.ganancia,i,'o',color=c,ms=8)
        ax.text(r.ganancia,i-.17,('%+.3f %%'%r.ganancia).replace('.',','),ha='center',color=c,weight='bold',size=10)
    ax.set(ylim=(2.37,-.62),xlim=(-mx,mx),yticks=[0,1,2],yticklabels=['Qwen','Llama','Gemma'])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6)
    ax.grid(axis='x',color='#d9e2e7',alpha=.6)
    ax.xaxis.set_major_locator(plt.MaxNLocator(5))
    ax.xaxis.set_major_formatter(lambda v,_:('%g'%v).replace('.',',')+' %')
fig.text(.025,.085,'Valores positivos indican menor pérdida. Los intervalos usan 5.000 remuestreos pareados en bloques de 14 días.',size=10,color='#355467')
for ext in ('svg','pdf'):fig.savefig(p/('comparacion.'+ext))
