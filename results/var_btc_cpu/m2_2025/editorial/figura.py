import matplotlib
matplotlib.use('Agg')
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.pyplot as plt
import pandas as pd,numpy as np
from pathlib import Path
o=Path('editorial')
df=pd.read_csv(o/'exclusiones.csv')
d=df[(df.grupo=='afectados')&(df.periodo!='total')].copy()
methods=['simple','post_N','post_NB','centrado','residual','balance','centro_bal','resid_bal','pre_N','pre_NB']
labels=['Media original','Después · cuota NewsBTC','Después · dos cuotas','Centrado por medio','Residualización por fecha','Peso igual por medio','Centrado + peso igual','Residuales + peso igual','Antes · cuota NewsBTC','Antes · dos cuotas']
d['minimo']=d[['similitud_vector','pearson','concordancia']].min(axis=1)
p=d.pivot(index='metodo',columns=['fuente','periodo'],values='minimo').loc[methods]
matplotlib.rcParams.update({'font.family':'DejaVu Sans','text.color':'#13334a','xtick.color':'#243e53','ytick.color':'#243e53','svg.fonttype':'none','svg.hashsalt':'ed'})
fig,ax=plt.subplots(figsize=(11.6,6.8))
fig.subplots_adjust(top=.715,left=.265,right=.955,bottom=.15)
fig.text(.044,.92,'¿Se conserva la señal cuando falta un medio?',size=18,weight='bold')
fig.text(.044,.852,'Mínimo entre similitud vectorial, correlación y concordancia en días con al menos otra fuente.',size=11)
cmap=LinearSegmentedColormap.from_list('e',['#f4e2cf','#f3f1e7','#a5d5d0','#0a6e69'])
ax.imshow(p.to_numpy(),vmin=0,vmax=1,cmap=cmap,aspect='auto')
ax.set_xticks(range(5),['Sin Bitcoin.com\n2026','Sin NewsBTC\n2025','Sin NewsBTC\n2026','Sin Yahoo\n2025','Sin Yahoo\n2026'])
ax.xaxis.tick_top()
ax.set_yticks(range(10),labels)
ax.tick_params(length=0,pad=8)
for spine in ax.spines.values():spine.set_visible(False)
for i,row in enumerate(p.values):
    for j,val in enumerate(row):
        ax.text(j,i,format(val,'.3f').replace('.',',')+(' *' if val>=.8 else ''),ha='center',va='center',color='white' if val>=.8 else '#103149',weight='bold' if val>=.8 else 'normal')
for y in [2.5,5.5,7.5]:ax.axhline(y,c='white',lw=3)
fig.text(.045,.07,'* Supera el umbral de 0,80 en las tres medidas. En 2025 no hubo titulares admisibles de Bitcoin.com. 2026 cubre enero–agosto.',size=9.5)
fig.savefig(o/'estabilidad.svg',metadata={'Date':None})
fig.savefig('editorial.png',dpi=84)
