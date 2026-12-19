from .datos import out,methods,pd,np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'fpqr3','font.size':10,'text.color':'#143349','xtick.color':'#143349','ytick.color':'#143349'})
fig,(a,b)=plt.subplots(1,2,figsize=(12,4.8),gridspec_kw={'width_ratios':[1.6,1]})
fig.subplots_adjust(left=.075,right=.975,top=.71,bottom=.22,wspace=.18)
fig.text(.04,.90,'Estabilidad de la dirección fPQR para el VaR al 95 %',fontsize=17,weight='bold')
fig.text(.04,.825,'606 días activos   /   35 excepciones   /   Bitcoin, enero de 2025 a agosto de 2026',fontsize=11)
a.set_title('Coseno al retirar cada episodio',loc='left',weight='bold',pad=12)
b.set_title('Coseno entre periodos',loc='left',weight='bold',pad=12)
d=pd.read_csv(out/'resumen.csv')
for k,(tag,label,color) in enumerate(zip(methods,['Original','Iniciales','Tres variables'],['#305b8b','#098373','#c25b25'])):
 x=pd.read_csv(out/(tag+'_episodios.csv')).query("modo=='intervalo'")
 a.scatter(x.episodio+(k-1)*.19,x.cos_F,color=color,label=label,s=26)
 v=d.cos_anual_F.iloc[k]
 b.barh(2-k,v,color=color,height=.52)
 b.text(v+.02,2-k,f'{v:.3f}',va='center')
 b.text(.03,2-k+.38,label,va='center',fontsize=9);b.set_ylim(-.45,2.65)
a.set_xticks(range(1,19));a.set_ylim(.66,1.025);a.set_xlim(.35,18.65)
a.axhline(.9,ls='--',color='#606060');a.legend(loc='lower right',frameon=False);a.set_xlabel('Episodio omitido')
b.set_xlim(0,1);b.set_yticks([]);b.axvline(.8,ls='--',color='#606060');b.set_xlabel('2025 frente a enero–agosto de 2026')
for ax,axis in [(a,'y'),(b,'x')]:
 ax.spines[:].set_visible(False);ax.grid(axis=axis,color='#e4e9ed');ax.tick_params(length=0,pad=5);ax.set_axisbelow(True)
fig.text(.04,.046,'Las líneas discontinuas indican los umbrales del protocolo. El episodio 2 contiene cinco excepciones en 14 días activos.',fontsize=9)
fig.savefig(out/'comparacion.svg',metadata={'Date':None})
