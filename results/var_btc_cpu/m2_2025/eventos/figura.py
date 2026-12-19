from .pares import pd,out
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'eventos','font.size':10,'text.color':'#17334c','xtick.color':'#17334c','ytick.color':'#17334c'})
d=pd.read_csv(out/'contrastes.csv')
d=d[(d.metodo=='centrado_global')&(d.grupo=='revisado')].set_index('bloque')
f,(a,b)=plt.subplots(1,2,figsize=(12,4.2))
f.subplots_adjust(left=.19,right=.97,top=.70,bottom=.20,wspace=.72)
f.text(.035,.91,'Coincidencias entre medios y estilo de los titulares',fontsize=17,weight='bold')
f.text(.035,.83,'80 pares compatibles en 60 fechas   •   Aplicación histórica de 2025 a agosto de 2026',fontsize=11)
a.set_title('Ventaja sobre el control del mismo día',fontsize=11,loc='left',pad=13,weight='bold')
b.set_title('Mayúsculas y PC1 en Yahoo',fontsize=11,loc='left',pad=13,weight='bold')
for k,(key,label) in enumerate(zip(['newsbtc-yahoo','bitcoin-yahoo','bitcoin-newsbtc','total'],['NewsBTC y Yahoo','Bitcoin.com y Yahoo','Bitcoin.com y NewsBTC','Todos los pares'])):
 r=d.loc[key]
 a.plot([r.p025,r.p975],[k,k],color='#188476',lw=3)
 a.plot(r.diferencia,k,'o',color='#133853')
 a.text(r.p975+.012,k,f'{r.diferencia:.3f}',va='center')
a.set_yticks(range(4),['NewsBTC y Yahoo (26)','Bitcoin.com y Yahoo (38)','Bitcoin.com y NewsBTC (16)','Total (80)'])
a.set_xlim(0,.68);a.set_ylim(-.6,3.6);a.set_xlabel('Diferencia media de cosenos centrados')
e=pd.read_csv(out/'estilo.csv')
v=e[e.fuente=='yahoo'].correlacion.values
b.barh([1,0],v,color='#496890',height=.5)
for k,x in enumerate(v):b.text(-.05,1-k,f'{x:.3f}',color='white',va='center',ha='right',weight='bold')
b.set_yticks([1,0],['2025','2026']);b.set_xlim(-1,0);b.set_xlabel('Correlación por titular')
for ax in (a,b):
 ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=6);ax.grid(axis='x',color='#e3e9ef');ax.set_axisbelow(True)
f.text(.035,.035,'Izquierda, intervalos descriptivos del 95 % por fecha. Derecha, proporción de palabras con inicial mayúscula, excluida la primera.',fontsize=9)
f.savefig(out/'eventos.svg',metadata={'Date':None})
