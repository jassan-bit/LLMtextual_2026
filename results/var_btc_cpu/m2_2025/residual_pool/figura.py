from pathlib import Path
import platform,json,hashlib
import numpy as np,pandas as pd,scipy,sklearn,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'contrastes.csv').query("bloque==14 and familia=='LLM_vs_TFIDF'")
plt.rcParams.update({'font.size':10,'text.color':'#1c344c','xtick.color':'#37546a','ytick.color':'#37546a','svg.fonttype':'none','pdf.fonttype':42,'svg.hashsalt':'resid365'})
fig,axes=plt.subplots(1,2,figsize=(10.5,5),sharey=True)
fig.subplots_adjust(left=.21,right=.96,top=.748,bottom=.22,wspace=.16)
fig.text(.045,.9,'¿Mejora el LLM la corrección de TF-IDF?',weight='bold',size=17)
fig.text(.045,.831,'Reducción porcentual de pérdida cuantílica · 352 fechas · Intervalos del 95 % con bloques de 14 días')
for ax,a,title in zip(axes,[.05,.01],['VaR 95 %','VaR 99 %']):
    h=d[d.alfa==a].reset_index(drop=True)
    ax.axvline(0,ls='--',color='#708194',lw=1)
    for i,r in h.iterrows():
        ax.errorbar(r.ganancia,5-i,xerr=[[r.ganancia-r.inferior],[r.superior-r.ganancia]],color=['#257c89','#bc634b'][i%2],fmt='o',capsize=4,lw=1.8)
    ax.set_yticks(range(5,-1,-1),[u.replace('_',' · ') for u in h.candidato])
    ax.set_title(title,weight='bold')
    ax.set_ylim(-.5,5.5);ax.grid(axis='y',color='#ebeff3');ax.set_axisbelow(True)
    for edge in ax.spines.values():edge.set_visible(False)
    ax.tick_params(length=0,pad=8)
    ax.margins(x=.09)
fig.text(.05,.055,'Valores positivos favorecen al LLM. Cada panel usa su propia escala. La comparación mantiene la misma agregación.',size=9)
for ext in ['pdf','svg']:fig.savefig(out/('contraste.'+ext),metadata={'CreationDate':None} if ext=='pdf' else {'Date':None})
meta=dict(fecha='2026-12-19',base='aa6f8accbf9d96087ba823a35564d03f2a91ea07',cpu=True,python=platform.python_version(),versiones={m.__name__:m.__version__ for m in [np,pd,scipy,sklearn,matplotlib]},calibracion=365,evaluacion=352,replicas=5000,semilla=20261218,bloques=[14,7,28],sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir()) if p.suffix in ['.py','.csv','.svg','.pdf']})
(out/'registro.json').write_text(json.dumps(meta,indent=2)+'\n')
