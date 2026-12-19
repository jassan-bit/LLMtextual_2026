import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
import pandas as pd,numpy as np
out=Path('fpqr_estabilidad')
d=pd.read_csv(out/'episodios.csv').query("modo=='intervalo'")
s=pd.read_csv(out/'fuentes.csv')
t=pd.read_csv(out/'temporal.csv').tail(1)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#16344c','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':'#42586d','ytick.color':'#304a60','svg.fonttype':'none','svg.hashsalt':'VDfp'})
fig,(a,b)=plt.subplots(1,2,figsize=(13,5.8),gridspec_kw={'width_ratios':[1.26,1]})
fig.subplots_adjust(left=.065,right=.965,top=.73,bottom=.24,wspace=.40)
fig.text(.035,.915,'Estabilidad de la dirección textual al 5 %',size=17,weight='bold')
fig.text(.035,.835,'Un coseno cercano a 1 indica que los pesos apuntan en la misma dirección.',size=11)
for p in [a,b]:
    p.set_axisbelow(True);p.tick_params(length=0,pad=6)
a.set_title('Al excluir cada episodio',loc='left',weight='bold',size=11,pad=14)
a.set_ylim(.885,1.01);a.set_xticks(range(1,19))
a.grid(axis='y',color='#e2ebf0')
a.axhline(.9,color='#ae4f25',ls='--')
for v,c,k in [('F','#006d69','fPQR adaptada'),('PC','#7556a1','PC1')]:
    a.plot(d.episodio,d['cos_'+v],marker='o',markersize=4,color=c,label=k)
a.legend(loc='lower right',frameon=False,bbox_to_anchor=(1,.13))
a.set_xlabel('Episodio en orden cronológico')
b.set_title('Al cambiar la fuente o el periodo',loc='left',weight='bold',size=11,pad=14)
b.set_xlim(0,1.04);b.set_ylim(3.5,-.55)
b.set_yticks(range(4),['Sin Bitcoin.com','Sin NewsBTC','Sin Yahoo','2025 vs. 2026'])
b.axvline(.8,color='#ae4f25',ls='--')
b.grid(axis='x',color='#e2ebf0')
g=pd.concat([s,t])
for j,(_,r) in enumerate(g.iterrows()):
    b.plot([r.cos_F,r.cos_PC],[j,j],color='#b3c5cf',lw=2)
    b.scatter([r.cos_F,r.cos_PC],[j,j],color=['#006d69','#7556a1'],s=44,zorder=3)
    b.text(r.cos_F,j-.16,f'{r.cos_F:.3f}'.replace('.',','),ha='center',color='#006d69',weight='bold')
b.set_xlabel('Coseno de los pesos')
fig.text(.035,.082,'Las líneas discontinuas indican los límites exploratorios de coseno. Las escalas son distintas. El criterio de fuentes exige también correlación ≥ 0,80.',size=9)
fig.text(.035,.035,'BTCUSDT   ·   Enero de 2025 a agosto de 2026   ·   606 fechas activas   ·   35 excepciones',size=9)
fig.savefig(out/'estabilidad.svg',metadata={'Date':None})
fig.savefig('fpview.png',dpi=80)
