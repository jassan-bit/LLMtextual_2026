from .estudio import out,pd,np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'cobertura','font.size':10,'text.color':'#16344a','xtick.color':'#16344a','ytick.color':'#16344a'})
x=pd.read_csv(out/'sustitucion.csv')
x=x[(x.metodo=='iniciales')&(x.grupo=='revisado')].iloc[::-1]
y=pd.read_csv(out/'operaciones.csv').iloc[[4,3,0]]
fig,(a,b)=plt.subplots(1,2,figsize=(12,4.1))
fig.subplots_adjust(left=.19,right=.97,top=.69,bottom=.23,wspace=.67)
fig.text(.038,.89,'Estabilidad y reconocimiento de operaciones financieras',weight='bold',fontsize=17)
fig.text(.038,.804,'Ajuste de iniciales mayúsculas    /    Medias por fecha de entrenamiento y PCA de 2024',fontsize=11)
a.set_title('Menor desplazamiento diario frente al control',loc='left',fontsize=10,weight='bold',pad=12)
b.set_title('Pareja correcta en primer lugar',loc='left',fontsize=10,weight='bold',pad=12)
a.axvline(0,color='#b34640',ls='--')
for k,r in enumerate(x.itertuples()):
 a.plot([r.p025*1000,r.p975*1000],[k,k],color='#148076',lw=3)
 a.plot(r.ventaja_sust*1000,k,'o',color='#16344a')
a.set_yticks(range(4),['NewsBTC y Yahoo','Bitcoin.com y Yahoo','Bitcoin.com y NewsBTC','Total'])
a.set_ylim(-.6,3.6);a.set_xlabel('Diferencia absoluta media en milésimas de PC1')
b.barh(range(3),y.top1_16,color=['#536b8b','#148076','#364969'],height=.52)
b.set_yticks(range(3),['PC1','Vector completo','TF-IDF'])
for k,r in enumerate(y.itertuples()):b.text(r.top1_16+.35,k,str(r.top1_16)+'/16',va='center')
b.set_xlim(0,16);b.set_xticks([0,4,8,12,16]);b.set_xlabel('Consultas en ambos sentidos')
for ax in (a,b):ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=6);ax.set_axisbelow(True);ax.grid(axis='x',color='#ebeff0')
fig.text(.038,.035,'Izquierda, 80 pares e intervalos descriptivos del 95 % por fecha. Derecha, ocho operaciones de Strategy seleccionadas con un filtro léxico.',fontsize=9)
fig.savefig(out/'comparacion.svg',metadata={'Date':None})
