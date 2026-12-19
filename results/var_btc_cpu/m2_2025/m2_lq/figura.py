import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
import pandas as pd
import numpy as np
out=Path(__file__).resolve().parent
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'lq970','font.family':'DejaVu Sans','text.color':'#17344c','xtick.color':'#345369','ytick.color':'#17344c'})
w=pd.read_csv(out/'ventanas.csv').query("corte!='panel'")
fig,ax=plt.subplots(figsize=(11,5.5))
fig.subplots_adjust(left=.08,right=.81,bottom=.24,top=.77)
fig.text(.03,.91,'M2-LQ   /   Cuánta variación propia conserva la señal de Qwen',fontsize=16,weight='bold')
fig.text(.03,.835,'Porcentaje de variación que queda tras descontar mercado, volumen, diccionario y TF-IDF.',fontsize=11)
ax.grid(axis='y',color='#dfe6ed')
for (rho,g),color in zip(w.groupby('rho'),['#006859','#187ead','#6556ae','#ac5921','#922e51']):
    v=g.fraccion_Q.to_numpy()*100
    ax.plot(np.arange(24),v,color=color,marker='o',ms=3,lw=2)
    ax.text(23.6,v[-1],('ρ = %.2f'%rho).replace('.',','),va='center',color=color,weight='bold')
ax.set_xlim(-.3,23.4);ax.set_ylim(0,50);ax.set_yticks(range(0,51,10),[str(i)+' %' for i in range(0,51,10)])
ax.set_xticks([0,3,6,9,12,15,18,21,23],['Ene 25','Abr','Jul','Oct','Ene 26','Abr','Jul','Oct','Dic'])
ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=8)
fig.text(.03,.092,'Cada punto usa la historia disponible antes de comenzar ese mes. ρ indica la persistencia del cuantil.',fontsize=10)
fig.text(.03,.038,'Diagnóstico de colinealidad. La variación residual puede incluir ruido y no mide la mejora del VaR.',fontsize=10)
fig.savefig(out/'variacion.svg',metadata={'Date':None})
