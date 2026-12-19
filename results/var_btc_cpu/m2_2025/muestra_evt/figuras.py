from pathlib import Path
import json,hashlib,platform
import numpy as np,pandas as pd,scipy,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parent
def read(k):return pd.read_csv(out/(k+'.csv'))
plt.rcParams.update({'font.size':10,'text.color':'#1e3652','xtick.color':'#385269','ytick.color':'#385269','svg.hashsalt':'evt352','svg.fonttype':'none','pdf.fonttype':42})
def start(title,note):
    fig,ax=plt.subplots(figsize=(8.7,4.4))
    fig.subplots_adjust(left=.16,right=.945,bottom=.21,top=.74)
    fig.text(.055,.89,title,weight='bold',size=15)
    fig.text(.055,.81,note)
    ax.tick_params(length=0,pad=7)
    for spine in ax.spines.values():spine.set_visible(False)
    ax.grid(axis='x',color='#e1e8ed');ax.set_axisbelow(True)
    return fig,ax
def save(fig,k):
    for ext in ['pdf','svg']:fig.savefig(out/(k+'.'+ext),metadata={'CreationDate':None} if ext=='pdf' else {'Date':None})
a=read('nula')
fig,ax=start('¿Cuántas veces se rechaza una secuencia bien calibrada?','Simulación bajo independencia · 100.000 secuencias por fila · DQ con constante y cuatro rezagos')
bars=ax.barh([3,2,1,0],100*a.rechazo_chi5,color=['#34858a','#bf7054']*2,height=.6)
ax.bar_label(bars,fmt='%.2f%%',padding=5)
ax.set_yticks([3,2,1,0],['2025 · 95 %','2025 · 99 %','2026 · 95 %','2026 · 99 %'])
ax.set_xlim(0,15);ax.axvline(5,ls='--',color='#263a4a')
fig.text(.055,.055,'Línea discontinua = 5 % nominal. Se aplica el umbral asintótico de cinco grados de libertad.')
save(fig,'tamano')
a=read('influencia').query('separacion==0')
fig,ax=start('Influencia de un solo exceso en la media de 2025','Cambio porcentual de la media de excesos relativos al retirar cada observación por separado.')
for idx,r in enumerate(a.itertuples()):
    color=['#bf7054','#34858a','#647bb0'][idx]
    l,h=r.variacion_min_pct,r.variacion_max_pct
    ax.plot([l,h],[2-idx]*2,'o-',color=color,lw=3)
    ax.text(l-.8,2-idx,f'{l:.1f}%',ha='right',va='center')
    ax.text(h+.8,2-idx,f'+{h:.1f}%',va='center')
ax.set_yticks([2,1,0],['AS_M2-L','M0','M2-L']);ax.set_ylim(-.55,2.55);ax.set_xlim(-36,12)
ax.axvline(0,ls='--',color='#263a4a')
fig.text(.055,.055,'Los extremos indican cambios mínimos y máximos observados. No son intervalos de confianza.')
save(fig,'influencia')
reg=dict(fecha='2026-12-19',base='2d714afb4a6b8ce309f369e46b6b042e4600835a',equipo='CPU',python=platform.python_version(),versiones={m.__name__:m.__version__ for m in [np,pd,matplotlib,scipy]},replicas=100000,semillas=['100*periodo+100*alfa','880000+100*n+k','63000+i'],sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.glob('*.*')) if f.suffix in ['.csv','.py','.pdf','.svg']})
(out/'registro.json').write_text(json.dumps(reg,indent=2)+'\n')
