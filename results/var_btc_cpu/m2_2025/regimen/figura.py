from pathlib import Path
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'regimen717','font.family':'DejaVu Sans','text.color':'#17344c','xtick.color':'#345369','ytick.color':'#17344c'})
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'contrastes.csv').query("bloque==14 and base=='M2-L' and candidato=='M2-Q'").set_index(['alfa','medida'])
fig,ax=plt.subplots(figsize=(10.6,5.2))
fig.subplots_adjust(left=.25,right=.94,bottom=.24,top=.77)
fig.text(.035,.91,'Bitcoin  /  ¿Mejora Qwen frente a TF-IDF durante el estrés?',fontsize=16,weight='bold')
fig.text(.035,.835,'Reducción de pérdida cuantílica en porcentaje. Los valores positivos favorecen a Qwen.',fontsize=11)
ax.set(xlim=(-3,3),ylim=(-.6,4.75))
ax.set_yticks([4,3,1,0],['VaR 95 %   ·   Estrés','Resto','VaR 99 %   ·   Estrés','Resto'])
ax.axvspan(0,3,color='#eef8f6')
ax.axvline(0,color='#526878',lw=1)
ax.axhline(2,color='#d3dde5',lw=.9)
ax.tick_params(length=0,pad=9)
ax.spines[:].set_visible(False)
for a,y in [(.05,4),(.01,1)]:
    for j,key in enumerate(['estres','resto']):
        r=d.loc[a,'ganancia_'+key];v=y-j
        color=['#8e3b21','#166479'][j]
        ax.hlines(v,r.inf,r.sup,color=color,lw=3)
        ax.scatter(r.estimacion,v,s=62,color=color,zorder=4)
        ax.text(r.estimacion,v+.2,('%+.2f'%r.estimacion).replace('.',',')+' %',ha='center',color=color,weight='bold',fontsize=11)
fig.text(.035,.094,'124 días de estrés desde el percentil histórico 75 y 593 días restantes. Volatilidad de los 20 retornos previos.',fontsize=10)
fig.text(.035,.038,'Intervalos del 95 % con 5.000 remuestreos pareados en bloques de 14 días. Diagnóstico exploratorio.',fontsize=10)
fig.savefig(out/'regimen.svg',metadata={'Date':None})
