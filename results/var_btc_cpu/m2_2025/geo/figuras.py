from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,pandas as pd
out=Path(__file__).resolve().parent
def read(f):return pd.read_csv(out/(f+'.csv'))
models=['Qwen','Llama','Gemma']
rows=[]
for m,d in zip(models,[1536,2048,2304]):
    for k,p,f,u in [('PCA 4',4,4*d,4),('Lineal',d,0,d),('Atención',2*d,0,d),('Cruzada',2*d*8+16,0,16),('MIL',8*d+16,0,8),('Rango 4',4*d+80,0,20),('Residual',49,4*d,8)]:
        rows.append([m,k,d,p,p/365,f,4*(p+f),4*(d+u),4*d*11053])
pd.DataFrame(rows,columns='modelo arquitectura d parametros p_por_365 base_fija bytes_pesos bytes_entrada_y_salida_por_titulo bytes_corpus'.split()).to_csv(out/'costes.csv',index=False)
mpl.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#bccdd5','text.color':'#17354c','xtick.color':'#35536b','ytick.color':'#35536b','axes.labelcolor':'#35536b','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'btc','axes.axisbelow':True})
colors=['#418899','#bf7667','#8279b4']
def begin(i,title,sub):
    global a,fig,num
    num=i
    fig=plt.figure(figsize=(8.3,4.45))
    a=fig.add_axes([.115,.17,.84,.56])
    fig.text(.06,.89,f'{i:02d}   {title}',size=15,weight='bold')
    fig.text(.06,.81,sub,color='#506783')
    a.grid(axis='y',color='#e1e9ef')
def end(legend=True):
    if legend:a.legend(frameon=False,ncols=3,loc='upper center',bbox_to_anchor=(.5,-.16))
    for ext in ['svg','pdf']:fig.savefig(out/f'fig{num:02}.{ext}',metadata={'Date':None} if ext=='svg' else {'CreationDate':None})
    plt.close(fig)
def bars(mat,labels,names,log=False):
    for j,m in enumerate(names):
        a.bar(np.arange(len(labels))+(j-(len(names)-1)/2)*.25,mat[j],width=.235,color=colors[j],label=m)
    a.set_xticks(range(len(labels)),labels)
    if log:a.set_yscale('log')
    end()
s=read('espectro').query("etapa=='Y'")
assert s.modelo.nunique()==2
for i,title,key,sub in [(1,'Espectro de valores singulares','singular','2024 · Residuos normalizados y centrados. Ejes logarítmicos, primeros 2.000 valores.'),(2,'Varianza acumulada por PCA','acumulada','2024 · Fracción de la varianza corregida según el número de componentes (escala log).')]:
    begin(i,title,sub)
    for j,m in enumerate(models[1:]):
        h=s[s.modelo==m].iloc[:2000 if i==1 else None]
        a.plot(h.k,h[key],color=colors[j],label=m,lw=2)
    a.set_xscale('log')
    if i==1:a.set_yscale('log')
    end()
begin(3,'La dimensión depende del criterio','2024 · Rango efectivo por entropía, razón de participación y rango estable de Y.')
bars(read('rango').query("etapa=='Y'")[['efectivo','PR','estable']].values,['Entropía','Participación','Estable'],models[1:])
begin(4,'Dimensión local estimada','2024 · Espacio corregido. Levina–Bickel con 10 y 20 vecinos.')
bars(read('local').query("etapa=='Y' and periodo==2024")[['TwoNN','LB10','LB20']].values,['TwoNN','LB 10','LB 20'],models[1:])
for i,title,key,sub in [(5,'Error relativo de reconstrucción','error','2.077 titulares · Proporción de energía centrada sin reconstruir.'),(6,'Similitud coseno','mae_cos','600 titulares · Error absoluto medio del coseno centrado. Menor es mejor.'),(7,'Vecinos conservados','vecinos','600 titulares · Fracción de los 10 vecinos que siguen siendo vecinos.')]:
    begin(i,title,'2024 · '+sub)
    h=read('geometria').query("periodo==2024 and etapa=='Y'").pivot(index='modelo',columns='representacion',values=key)
    bars(h.loc[models[1:],['eje','1','2','4','8','16','32','64','total']].values,['Eje','PCA 1','2','4','8','16','32','64','Todo'],models[1:])
begin(8,'Dirección financiera antes y después del filtro','AUC e intervalo descriptivo del 95 % por fecha · 116 casos claros, 40 prospectivos.')
h=read('incertidumbre')
for j,m in enumerate(models[1:]):
    f=h[(h.modelo==m)&h.grupo.isin(['total','prospectivo'])&h.medida.isin(['eje','filtro'])]
    a.errorbar(np.arange(4)+j*.12,f.estimacion,yerr=[f.estimacion-f.p025,f.p975-f.estimacion],fmt='o',color=colors[j],capsize=5,label=m)
a.axhline(.5,color='#8095a8',ls='--');a.set_xticks(np.arange(4)+.06,['Eje · total','Filtro · total','Eje · futuro','Filtro · futuro']);end()
begin(9,'Atenuación al agregar titulares','Mediana de |media diaria| / máximo absoluto tras el filtro, en días con señal.')
bars(read('agregacion').query("modo=='filtro' and metodo=='media'").razon_mediana.values.reshape(2,3),['2024','2025','2026'],models[1:])
begin(10,'Coste de cada corrección propuesta','Parámetros entrenables en escala logarítmica. Ejemplos de diseño sin entrenar.')
h=read('costes')
bars(h.parametros.values.reshape(3,7),['PCA 4','Lineal','Atención','Cruzada','MIL','Rango 4','Residual'],models,True)
begin(11,'Dimensiones por día de calibración','365 días en 2025 · La razón d/n describe exposición dimensional, no potencia estadística.')
a.bar(range(6),np.array([4,16,64,1536,2048,2304])/365,color=['#aacbc8']*3+colors)
a.set_xticks(range(6),['PCA 4','PCA 16','PCA 64']+models);a.set_yscale('log');end(False)
begin(12,'Propuesta para una validación futura','Dos canales de dirección con cobertura explícita. Sin ajuste en esta auditoría.')
a.axis('off');a.set(xlim=(0,1),ylim=(0,1))
for x,y,t,c in [(.10,.8,'Eje por titular\ncongelado',0),(.46,.8,'Media modal y media\ncomplementaria',0),(.84,.8,'Corrección común\npositiva',1),(.1,.20,'Volumen y\ncoberturas',2),(.46,.2,'Cuantiles base\nya ordenados',2),(.84,.2,'VaR corregido\n95 % y 99 %',1)]:
    a.text(x,y,t,ha='center',va='center',bbox=dict(boxstyle='round,pad=.7',edgecolor=colors[c],facecolor=colors[c]+'20'))
for x,y,u,v in [(.21,.8,.317,.8),(.61,.8,.706,.8),(.84,.61,.84,.39),(.59,.2,.72,.2),(.2,.26,.72,.68)]:
    a.annotate('',xy=(u,v),xytext=(x,y),arrowprops=dict(arrowstyle='->',lw=1.4,color='#54728b'))
fig.text(.1,.075,'Misma capacidad y controles para TF-IDF y cada LLM. Ventana independiente reservada.',size=9)
end(False)
