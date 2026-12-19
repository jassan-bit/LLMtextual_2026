from .analisis import out,pd,np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'formato','font.size':10,'text.color':'#15354a','xtick.color':'#15354a','ytick.color':'#15354a'})
d=pd.read_csv(out/'exclusiones.csv')
v=pd.read_csv(out/'eventos.csv')
v=v[(v.grupo=='revisado')&(v.bloque=='total')]
f,(a,b)=plt.subplots(1,2,figsize=(12,4.8),gridspec_kw={'width_ratios':[1.45,1]})
f.subplots_adjust(left=.19,right=.97,top=.67,bottom=.23,wspace=.18)
f.text(.035,.91,'Estabilidad por fuente y similitud entre acontecimientos',weight='bold',fontsize=17)
f.text(.035,.83,'Cinco variantes de PCA   /   606 días de aplicación   /   80 pares revisados en 60 fechas',fontsize=11)
a.set_title('Concordancia de Lin al retirar cada medio',loc='left',pad=13,weight='bold',fontsize=11)
b.set_title('Ventaja sobre el control del día',loc='left',pad=13,weight='bold',fontsize=11)
x=d.lin.values.reshape(5,5)
a.imshow(x,aspect='auto',cmap='Blues',vmin=0,vmax=.93)
a.set_xticks(range(5),['NewsBTC\n2025','Yahoo\n2025','Bitcoin.com\n2026','NewsBTC\n2026','Yahoo\n2026'])
a.set_yticks(range(5),['Original','Solo mayúsculas','Sin variables numéricas','Completo','Completo y peso igual'])
for (i,j),val in np.ndenumerate(x):a.text(j,i,f'{val:.3f}',va='center',ha='center',color='white' if val>.52 else '#18374b')
for k,r in enumerate(v.itertuples()):
 b.plot([r.p025,r.p975],[k,k],color='#11796c',lw=3)
 b.plot(r.ventaja,k,'o',color='#10334b')
 b.text(r.p975+.007,k,f'{r.ventaja:.3f}',va='center')
b.set_ylim(4.5,-.5);b.set_xlim(.20,.48);b.set_yticks([]);b.grid(axis='x',color='#e1e9ef');b.set_xlabel('Diferencia media de cosenos centrados')
for ax in [a,b]:ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=6)
f.text(.035,.046,'Ninguna concordancia alcanzó 0,80. Las barras muestran intervalos descriptivos del 95 % por fecha para la ventaja de cada variante.',fontsize=9)
f.savefig(out/'comparacion.svg',metadata={'Date':None})
