from .muestra import out,pd,np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'validacion_temporal','font.size':10,'text.color':'#19334a','xtick.color':'#19334a','ytick.color':'#19334a'})
d=pd.read_csv(out/'auc.csv').query("muestra=='principal'").set_index('grupo')
r=pd.read_csv(out/'newsbtc.csv').query("metodo=='Q'").set_index('periodo')
fig,(a,b)=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[1.15,1]})
fig.subplots_adjust(left=.205,right=.96,top=.69,bottom=.24,wspace=.38)
fig.text(.035,.90,'Presión direccional de Bitcoin   /   Horizonte del relato y efecto de NewsBTC',weight='bold',fontsize=15)
fig.text(.035,.81,'Muestra principal de 200 titulares, 116 con dirección clara   •   487 fechas con NewsBTC y al menos otro medio',fontsize=10)
a.set_title('Ventaja de Qwen sobre TF-IDF',loc='left',weight='bold',pad=15)
b.set_title('Concordancia al retirar NewsBTC',loc='left',weight='bold',pad=15)
a.axvline(0,ls='--',color='#778593')
for i,k in enumerate(['sin_listas','sin_anclas','futuro','vigente','total']):
 v=d.loc[k];a.plot([v.p025,v.p975],[i,i],lw=3,color='#688baa')
 a.plot(v.diferencia,i,'o',color='#063858')
a.set_yticks(range(5),['Sin ambas listas (51)','Sin anclas (65)','Expectativa (40)','Vigente (76)','Total claro (116)'])
a.set_xlabel('Diferencia de AUC e intervalo del 95 %');a.set_ylim(-.5,4.5)
for i,k in enumerate(['2026','2025','total']):
 v=r.loc[k];b.plot([v.p025,v.p975],[i,i],lw=5,color='#a8bfce')
 b.plot(v.lin_retiro,i,'o',color='#063858',label='Original' if not i else None)
 b.plot(v.lin_equilibrado,i,'D',color='#0a8374',label='Peso igual' if not i else None)
b.set_ylim(-.85,2.4);b.set_yticks(range(3),['2026','2025','Total']);b.legend(loc='lower left',ncol=2,frameon=False,fontsize=9)
b.set_xlabel('Concordancia de Lin');b.set_xlim(.35,.94)
for ax in (a,b):
 ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=5);ax.grid(axis='x',color='#e2e8ee');ax.set_axisbelow(True)
fig.text(.035,.062,'Izquierda, remuestreo por fecha. Derecha, bandas del 95 % para retiros aleatorios con igual cantidad de titulares y ponderación original.',fontsize=9)
fig.savefig(out/'contrastes.svg',metadata={'Date':None})
