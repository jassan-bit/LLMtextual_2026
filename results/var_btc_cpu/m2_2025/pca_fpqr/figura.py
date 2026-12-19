from .estudio import out,pd,np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'pca_fpqr','font.size':10,'text.color':'#15354a','xtick.color':'#15354a','ytick.color':'#15354a'})
d=pd.read_csv(out/'resumen.csv')
fig,(a,b)=plt.subplots(1,2,figsize=(12,5))
fig.subplots_adjust(left=.065,right=.975,top=.69,bottom=.25,wspace=.21)
fig.text(.04,.89,'PCA y fPQR al 95 %   /   Estabilidad al reducir la dimensión',weight='bold',fontsize=17)
fig.text(.04,.81,'Bitcoin, 606 días activos y 18 episodios   •   Componentes estimados con los titulares de 2024',fontsize=11)
a.set_title('Coseno entre periodos',loc='left',weight='bold',pad=12)
b.set_title('Acuerdo entre réplicas de episodios',loc='left',weight='bold',pad=12)
r=pd.read_csv('fpqr_formato/resumen.csv').set_index('metodo')
bs=pd.read_csv('fpqr_incertidumbre/bootstrap.csv').query("contraste=='replicas'").set_index('metodo')
for (tag,g),lab,color in zip(d.groupby('metodo',sort=False),['Original','Iniciales','Tres variables'],['#2c5586','#008071','#be5528']):
 a.plot(range(7),[*g.cos_anual,r.loc[tag,'cos_anual_F']],'o-',color=color,label=lab)
 b.plot(range(7),np.array([*g.bootstrap080,bs.loc[tag,'frecuencia_080']])*100,'o-',color=color)
a.axhline(.8,color='#767676',ls='--');a.set_ylim(0,1.04);a.legend(loc='lower left',ncol=3,fontsize=9,frameon=False)
b.set_ylim(0,85);b.set_ylabel('% con coseno ≥ 0,80')
for ax in (a,b):
 ax.set_xticks(range(7),['2','5','10','20','50','100','Todas']);ax.set_xlabel('Dimensiones conservadas')
 ax.spines[:].set_visible(False);ax.grid(axis='y',color='#e1e7ee');ax.set_axisbelow(True);ax.tick_params(length=0,pad=5)
fig.text(.04,.056,'Todas corresponde a 1.536 dimensiones sin PCA. La línea discontinua indica el umbral temporal. Ninguna variante superó las tres retiradas de medios.',fontsize=9)
fig.savefig(out/'comparacion.svg',metadata={'Date':None})
