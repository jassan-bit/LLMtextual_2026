from .estudio import out,np,pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'incert','font.size':10,'text.color':'#15354a','xtick.color':'#15354a','ytick.color':'#15354a'})
x=pd.read_csv(out/'bootstrap.csv').query("contraste=='replicas'")
s=pd.read_csv(out/'simulacion.csv').query("metodo=='iniciales' and direccion=='pc2024' and intensidad>0")
fig,(a,b)=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[1,1.45]})
fig.subplots_adjust(left=.14,right=.973,top=.71,bottom=.26,wspace=.31)
fig.text(.04,.89,'¿Cuánto se reproduce la dirección fPQR con 18 episodios?',weight='bold',fontsize=17)
fig.text(.04,.81,'Bitcoin   /   VaR al 95 %   /   35 excepciones   /   10.000 pares de réplicas por escenario',fontsize=11)
a.set_title('Coseno entre réplicas del panel',loc='left',weight='bold',pad=12)
b.set_title('Acuerdo entre dos muestras simuladas',loc='left',weight='bold',pad=12)
for k,r in enumerate(x.itertuples()):
 a.plot([r.p025,r.p975],[2-k]*2,color='#197e77',lw=3)
 a.plot(r.mediana,2-k,'o',color='#123954')
 a.text(r.mediana,2-k+.15,f'{r.mediana:.3f}',ha='center')
a.set_yticks([2,1,0],['Original','Iniciales','Tres variables']);a.set_xlim(0,1);a.set_ylim(-.4,2.52);a.axvline(.8,color='#b14627',ls='--')
a.set_xlabel('Mediana y percentiles 2,5 y 97,5')
for (level,g),color in zip(s.groupby('intensidad'),['#b14627','#2f588b','#168278','#76508f']):
 b.plot(g.episodios,g.p_replicas*100,'o-',ms=3,color=color,label=f'{level:.2f}')
b.set_xscale('log');b.set_xticks([6,18,48,96,288,576,1152],['6','18','48','96','288','576','1152']);b.minorticks_off()
b.axvline(18,color='#7c8992',ls=':');b.axhline(80,color='#b14627',ls='--')
b.set_xlabel('Episodios por muestra');b.set_ylabel('% con coseno ≥ 0,80')
b.legend(loc='lower right',frameon=False,title='Intensidad',ncol=2,fontsize=9)
for ax,axis in [(a,'x'),(b,'y')]:
 ax.spines[:].set_visible(False);ax.grid(axis=axis,color='#e1e7ee');ax.set_axisbelow(True);ax.tick_params(length=0,pad=5)
fig.text(.04,.064,'Derecha, ajuste de iniciales con señal inyectada en PC1 de 2024. La línea vertical indica 18 episodios por muestra simulada.',fontsize=9)
fig.savefig(out/'incertidumbre.svg',metadata={'Date':None})
