import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,pandas as pd
from matplotlib.colors import ListedColormap
from pathlib import Path
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'e21','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
C=['#0c3857','#006b61','#a14023','#56357c','#585b27','#193596','#782556']
def read(s):return pd.read_csv('results/e21/'+s+'.csv')
def plot(i,title,tag):
    global f,ax
    f,ax=plt.subplots(figsize=(8,3.5),layout='constrained')
    ax.set_prop_cycle(color=C);ax.set_title(title,loc='left',pad=12,color=C[0],weight='bold')
    ax.text(1,1.055,tag,transform=ax.transAxes,ha='right',color=C[2],fontsize=9)
    ax.set_axisbelow(True);ax.grid(axis='y',alpha=.2)
    for path,ext in [('paper','pdf'),('jbook','svg')]:
        setattr(f,ext,path+'/figures/e21_%02d.'%i+ext)
def save(legend=False):
    if legend:ax.legend(frameon=False,fontsize=8,ncol=3)
    f.savefig(f.pdf,metadata={'CreationDate':None});f.savefig(f.svg,metadata={'Date':None});plt.close(f)
def flow(i,title,labels):
    plot(i,title,'Conceptual');ax.set(xlim=(-.65,3.65),ylim=(-1,1));ax.axis('off')
    for j,text in enumerate(labels):
        y=.3*(-1)**j
        if j:ax.annotate('',(j-.27,y*.38),(j-.73,-y*.38),arrowprops=dict(arrowstyle='->',color=C[0],lw=2))
        ax.text(j,y,text,ha='center',va='center',color='white',bbox=dict(boxstyle='round,pad=.8',fc=C[j],ec='none'))
    save()
r=read('relations');p=read('panels');m=read('means');base=m.query("scenario=='40'")
plot(1,'Revisión segmentaria frente a E1','Observado · IA')
a=np.zeros((7,17))
for w in r[r.other.str.startswith('OP')].itertuples():a[int(w.doc[-3:])-1,int(w.other[-3:])-310]=' FEDHCB'.index(w.type)
ax.imshow(a,cmap=ListedColormap(['#f0f1f3','#c9d7de','#abc4c7',C[3],C[2],C[1],C[0]]),aspect='auto',vmin=0,vmax=6)
for j,k in zip(*np.nonzero(a)):ax.text(k,j,' FEDHCB'[int(a[j,k])],ha='center',va='center',color='white' if a[j,k]>2 else C[0])
ax.set(xticks=range(17),xticklabels=range(310,327),yticks=range(7),yticklabels=range(328,335),xlabel='Boletín histórico · vacío = sin revisión dirigida');save()
plot(2,'Episodios compartidos con el resumen anual','Observado · IA')
ax.axis('off');ax.set(xlim=(-2,6),ylim=(-.65,4.65))
for j,(s,h) in enumerate([('OP 310','Newbery'),('OP 312','ChillDKG'),('OP 314','Hyperion'),('OP 319','OP_CAT'),('OP 324','btcd')]):
    ax.plot([0,2,4],[j,j,2],color='#9bb3c0')
    for k,x in enumerate([s,h]):ax.text(2*k,j,x,ha='center',va='center',bbox=dict(fc=C[k],ec='none',pad=4),color='white')
ax.text(4,2,'Optech 334',ha='center',va='center',bbox=dict(fc=C[2],ec='none',pad=5),color='white');save()
plot(3,'Grupos según el método de enlace','Exploratorio')
z=read('clusters').iloc[:,1:].nunique();ax.barh([*z.index,'sensible a H'],[*z,43],color=C[:4]);ax.set_xlabel('Grupos de D1 · sin garantía de independencia');save()
plot(4,'Publicación de los documentos candidatos','Observado')
for name,x in read('membership').groupby('panel'):
    ax.scatter(pd.to_datetime(x.day),[name]*len(x),s=26)
ax.set_xlabel('Fecha registrada · las marcas pueden superponerse');save()
plot(5,'Documentos y dependencia intragrupo','Escenario')
for k,s in enumerate(['n','groups','neff']):ax.bar(np.arange(5)+.23*(k-1),p[s],.22,label=['Documentos','Grupos','Equivalentes'][k])
ax.set(xticks=range(5),xticklabels=p.panel,ylim=(0,63));save(True)
flow(6,'Componentes de OEV-V3',['Episodio\nSxxx','Soporte\ny colas','Validez y\ncontradicción','Utilidad\ny cita'])
plot(7,'Decisión con validez condicional de 0,8','Conceptual')
x=np.linspace(0,1);ax.plot(x,x/.8,label='Ausencia');ax.plot(x,(1-x)*.8/1.2,label='Único grado posible');ax.set(xlabel='Probabilidad de ausencia · prevalencia 0,40',ylabel='Utilidad');save(True)
flow(8,'Dos decisiones distintas',['¿Hay soporte?','Ausencia\no presencia','Si existe\n0 < 1 < 2 < 3','Validar\nsegmento'])
plot(9,'Pesos para los dos estratos','Conceptual')
x=np.linspace(.05,.95,150);ax.plot(x,.5/x,label='Ausencia');ax.plot(x,.5/(1-x),label='Grado y cita');ax.set(xlabel='Prevalencia de ausencia',ylabel='Peso');save(True)
plot(10,'Crédito conjunto por regla','Simulado · 40 % NE')
for name in ['native','mode','utility','70']:
    t=base.query('setting==@name');ax.scatter(t.model,t.Sproxy,label=name)
ax.set_ylim(.42,.69);save(True)
for l in [11,12]:
    plot(l,'Riesgo conjunto y cobertura' if l==11 else 'Calibración de clase','Simulado')
    if l==12:ax.plot([0,1],[0,1],color='#aac3cd')
    for name,t in read('curves').groupby('model'):
        if name not in ('CLM-logit','V1','V2','V3','CORN') or (l==12 and name in ('V1','V2')):continue
        ax.plot(t.decile/10 if l==11 else t.conf/t.n,t.risk if l==11 else t.hits/t.n,label=name,marker='.')
    ax.set(xlabel='Cobertura' if l==11 else 'Confianza media',ylabel='Riesgo' if l==11 else 'Frecuencia empírica');save(True)
plot(13,'Cambios en la prevalencia','Simulado')
for name in ['CLM-logit','V1','V2','V3']:
    t=m.query("setting=='native' and model==@name");t=t[t.scenario.str.isdigit()].assign(rate=lambda v:v.scenario.astype(int)).sort_values('rate')
    ax.plot(t.rate,t.Sproxy,marker='o',label=name)
ax.set(xlabel='Ausencia objetivo (%)',ylabel='Crédito conjunto');save(True)
plot(14,'Cambio marginal por etapa','Simulado')
t=read('effects');t=t[t.new.str.startswith('A')].sort_values('new')
ax.errorbar(t.new,t['mean'],yerr=[t['mean']-t.low,t.high-t['mean']],fmt='o',capsize=5);ax.axhline(0,color=C[2]);ax.set_ylabel('Diferencia · IC 95 % puntual');save()
plot(15,'Potencia exacta de McNemar','Teórico · discordancia 30 %')
for n,t in read('mde').groupby('n'):ax.plot(t.difference,t.power,label=str(n)+' grupos')
ax.axhline(.8,color='#999999');ax.set(xlabel='Ventaja absoluta',ylabel='Potencia');save(True)
plot(16,'Error de tipo I con 41 unidades','Simulado')
for name in ['iid','time']:
    t=read('operating').query("families==41 and scenario==@name and effect==0")
    ax.scatter(t.method,t.alpha,label=name)
ax.tick_params(axis='x',labelrotation=25,labelsize=8);ax.axhline(.05,color=C[2],label='Nivel 5 %');save(True)
plot(17,'Diseño B · una sesión por modelo','Proyección')
for (gpu,case),t in read('budget').query('blocks==1').groupby(['gpu','case']):ax.scatter(t.panel,t.units,label=gpu+' '+case)
ax.set(ylabel='Unidades de cómputo',ylim=(0,105));save(True)
flow(18,'Extensión prospectiva hacia VaR',['LLM\ncongelado','OEV-V3\npor episodio','Señales\ndisponibles en t','VaR futuro\ny backtest'])
