from pathlib import Path
import pandas as pd,numpy as np
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
s=pd.read_csv(p/'soporte.csv')
c=pd.read_csv(p/'colinealidad.csv')
fig,(a,b)=plt.subplots(1,2,figsize=(11,4.9))
fig.subplots_adjust(top=.72,bottom=.235,left=.065,right=.965,wspace=.29)
fig.text(.025,.91,'CAViaR asimétrico  |  Información disponible antes de cada ajuste',fontsize=16,color='#173447',weight='bold')
fig.text(.025,.83,'24 ventanas mensuales expansivas  ·  Bitcoin  ·  Enero de 2025 a diciembre de 2026',fontsize=11,color='#465f73')
a.set_title('Excepciones esperadas en entrenamiento',loc='left',size=11,weight='bold')
for col,label,color in [('nominal_05','VaR 95 %','#226685'),('nominal_01','VaR 99 %','#b04525')]:
    a.plot(range(24),s[col],lw=2.5,color=color,label=label)
    a.text(23.4,s[col].iloc[-1],('%g'%s[col].iloc[-1]).replace('.',','),va='center',color=color,weight='bold')
a.set(xticks=[0,6,12,18,23],xticklabels=['Ene 25','Jul 25','Ene 26','Jul 26','Dic 26'],xlim=(-.2,26.6),ylim=(0,53))
b.set_title('Solapamiento con los controles · VIF mediano',loc='left',size=11,weight='bold')
for name,label,color in [('M2-LQ','Qwen','#226685'),('M2-LL','Llama','#b04525'),('M2-LG','Gemma','#037361')]:
    b.plot(range(5),c.loc[c.modelo==name,'vif_as_mediana'],lw=2.2,marker='o',color=color,label=label)
b.set(xticks=range(5),xticklabels=['0','0,50','0,80','0,90','0,95'],xlabel='Persistencia común',ylim=(0,10))
for ax in (a,b):
    ax.spines[:].set_visible(False);ax.grid(axis='y',color='#dde4ea')
    ax.legend(frameon=False,loc='upper left',fontsize=9)
    ax.tick_params(length=0,pad=6,labelsize=9)
fig.text(.025,.048,'Los conteos corresponden a la tasa nominal por el tamaño de ventana. Un VIF mayor indica más solapamiento lineal.',size=10,color='#385265')
plt.rcParams['svg.fonttype']='none'
fig.savefig(p/'viabilidad.svg')
fig.savefig('vista_asx.png',dpi=85)
