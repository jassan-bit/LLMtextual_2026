"""Pruebas públicas y figura basadas exclusivamente en agregados."""
import json,platform,hashlib
from pathlib import Path
import pandas as pd,numpy as np,scipy,sklearn,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parent
def read(n):return pd.read_csv(out/(n+'.csv'))
assert __debug__
x=read('direccion')
a=read('cobertura')
assert a.iloc[0].dias==970 and a.iloc[0].titulares==11053
assert (a.iloc[1:,1:].sum()==a.iloc[0,1:]).all()
assert (a.ambos+a.solo_M+a.solo_C+a.vacios==a.dias).all()
assert (read('diario').rango_centrado==2).all()
assert read('pruebas')[['error_historico','error_media']].max().max()<1e-12
h=read('horizonte')
assert (h.VP+h.FP+h.FN+h.VN==h.claros).all()
assert h.claros.sum()==243
for _,b in x.groupby(['modelo','muestra','tarea']):
    v=b.set_index('medida').auc
    for k in v.index:
        if '_menos_' in k:
            p,q=k.split('_menos_')
            assert np.isclose(v[k],v[p]-v[q])
        elif k!='sin_dos_clases':assert 0<=v[k]<=1
assert x.validas.max()==5000
plt.rcParams.update({'svg.hashsalt':'canales','svg.fonttype':'none','pdf.fonttype':42,'font.size':10,'text.color':'#203952','xtick.color':'#354c65','ytick.color':'#354c65'})
fig,axes=plt.subplots(1,2,figsize=(10,4.7),sharey=True)
fig.subplots_adjust(left=.21,right=.96,wspace=.15,bottom=.24,top=.74)
fig.text(.045,.90,'¿Ayuda dar el mismo peso a los dos canales?',fontsize=16,weight='bold')
fig.text(.045,.825,'Diferencia de AUC respecto a la media de todos los titulares · Intervalos descriptivos del 95 %')
for ax,m,color in zip(axes,['Llama','Gemma'],['#267987','#ae594d']):
    b=x[(x.modelo==m)&(x.tarea=='claros')&(x.medida=='equilibrada_menos_libre')].set_index('muestra').loc[['inicial','azar','deterioro']]
    ax.axvline(0,color='#65778a',lw=1,ls='--')
    ax.errorbar(b.auc,[2,1,0],xerr=[b.auc-b.inferior,b.superior-b.auc],fmt='o',color=color,capsize=4,lw=2)
    ax.set(ylim=(-.45,2.45),xlim=(-.2,.2),yticks=[2,1,0],yticklabels=['Inicial · 116','Azar · 63','Deterioro · 64'],xticks=[-.2,-.1,0,.1,.2])
    ax.set_title(m,weight='bold',color=color)
    ax.grid(axis='y',color='#e2e9ee');ax.set_axisbelow(True)
    for spine in ax.spines.values():spine.set_visible(False)
    ax.tick_params(length=0,pad=8)
fig.text(.045,.075,'Izquierda favorece la media libre. Derecha favorece el reparto por igual. Referencia interna por titular.',fontsize=10)
for ext in ['pdf','svg']:fig.savefig(out/('contraste.'+ext),metadata={'CreationDate':None} if ext=='pdf' else {'Date':None})
data=dict(fecha='2026-12-19',base='9e85ffc13e7c51a4591b56e401328af5a99f7f21',python=platform.python_version(),versiones={k.__name__:k.__version__ for k in [np,pd,scipy,sklearn,matplotlib]},cpu=True,replicas=5000,semilla=602,controles='OK',sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('*')) if p.suffix in ('.py','.csv','.svg','.pdf')})
(out/'registro.json').write_text(json.dumps(data,indent=2)+'\n')
print('OK',len(x),x.validas[x.validas>0].min())
