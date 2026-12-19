from .piloto import pd,np,out
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'nov2026','font.size':10,'text.color':'#18344c','xtick.color':'#18344c','ytick.color':'#18344c'})
d=pd.read_csv(out/'contrastes.csv')
v=pd.read_csv(out/'composicion.csv').query("periodo==2026 and muestra!='todos'").iloc[::-1]
fig,(a,b)=plt.subplots(1,2,figsize=(12,4.9),gridspec_kw={'width_ratios':[1.1,1]})
fig.subplots_adjust(left=.085,right=.95,top=.68,bottom=.24,wspace=.60)
fig.text(.037,.89,'Novedad de titulares de Bitcoin   /   Sensibilidad a la cobertura',fontsize=17,weight='bold')
fig.text(.037,.81,'7.831 titulares de aplicación   •   Historial de días anteriores   •   Qwen con ajuste de iniciales',fontsize=11)
a.set_title('Correlación diaria de Qwen con TF-IDF',loc='left',weight='bold',pad=13)
b.set_title('Asociación con la mezcla de medios',loc='left',weight='bold',pad=13)
for k,(yr,lab,c) in enumerate([('2025','2025','#285985'),('2026','Ene–ago 2026','#008572')]):
 g=d[d.periodo==yr];y=np.arange(3)[::-1]+.12-k*.24
 a.errorbar(g.pearson,y,xerr=np.stack([g.pearson-g.p025,g.p975-g.pearson]),color=c,fmt='o',lw=2.5,label=lab)
a.set_xlim(0,.8);a.set_ylim(-.9,2.5);a.set_yticks([2,1,0],['7 días','30 días','90 días']);a.legend(loc='lower left',frameon=False,ncol=2,fontsize=9)
a.set_xlabel('Pearson e intervalo descriptivo del 95 %')
b.barh(range(4),100*v.R2_medios_Q,color=['#138272','#6b8eaa','#6b8eaa','#285985'],height=.55)
for k,x in enumerate(v.R2_medios_Q):b.text(x*100+.7,k,('%.1f %%'%(100*x)).replace('.',','),va='center')
b.set_yticks(range(4),['Retiro en ambos','Retiro en historial','Retiro en el día','Panel completo']);b.set_xlim(0,48);b.set_xlabel('R² de Qwen a 30 días (%)')
for ax in (a,b):
 ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=6);ax.grid(axis='x',color='#e3e8ec');ax.set_axisbelow(True)
fig.text(.037,.05,'Derecha, se retira Bitcoin.com de los titulares actuales, del historial o de ambos en las mismas 240 fechas de 2026.',fontsize=9)
fig.savefig(out/'comparacion.svg',metadata={'Date':None})
