from pathlib import Path
import numpy as np,pandas as pd
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
D=pd.read_csv(p/'descomposicion.csv')
I=pd.read_csv(p/'influencia.csv')
fig,ax=plt.subplots(figsize=(10,4.9))
fig.subplots_adjust(left=.29,right=.95,bottom=.24,top=.73)
fig.text(.035,.90,'VaR de Bitcoin al 99 %  |  ¿Qué explica el rechazo?',size=16,color='#17374a',weight='bold')
fig.text(.035,.818,'Estadístico DQ de los cuatro modelos en la muestra completa y al omitir respuestas concretas',size=11,color='#374d60')
rows=[D[D.prueba=='completo'].DQ]+[I[I.omision==k].DQ for k in I.omision.unique()]
for i,s in enumerate(rows):
    c='#a04024' if s.min()>12.592 else '#026965'
    ax.plot([s.min(),s.max()],[i,i],lw=4,color=c)
    ax.scatter(s,np.arange(4)*.055+i-.0825,color=c,s=34,zorder=3,edgecolor='white',linewidth=.6)
    ax.text(max(s.max()+.55,13.1) if i==1 else s.max()+.55,i,('%.2f – %.2f'%(s.min(),s.max())).replace('.',','),va='center',fontsize=10,color=c)
ax.axvline(12.592,ls='--',color='#586c7b')
ax.set(yticks=range(4),yticklabels=['Muestra completa','Sin la repetición de enero','Sin la repetición de diciembre','Sin ambas repeticiones'],ylim=(3.45,-.55),xlim=(0,26),xticks=[0,5,10,15,20,25])
ax.grid(axis='x',alpha=.17)
ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=7)
fig.text(.035,.098,'La línea marca el umbral asintótico del 5 % (12,59). Cada punto representa un modelo. Se conservan los rezagos.',size=10)
fig.text(.035,.045,'Las omisiones miden influencia. No constituyen pruebas independientes ni modifican los pronósticos.',size=10)
plt.rcParams['svg.fonttype']='none'
fig.savefig(p/'influencia.svg')
fig.savefig('vista_dq.png',dpi=85)
