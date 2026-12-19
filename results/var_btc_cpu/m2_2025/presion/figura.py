from .diseno import pd,np,out
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'presion','font.size':10,'text.color':'#19334a','xtick.color':'#19334a','ytick.color':'#19334a'})
d=pd.read_csv(out/'discriminacion.csv')
p=d.set_index(['referencia','grupo']).loc[[('lectura','prospectivo'),('lectura','total'),('lexico','total')]]
fig,(a,b)=plt.subplots(1,2,figsize=(11.6,4.6))
fig.subplots_adjust(left=.216,right=.97,top=.68,bottom=.24,wspace=.2)
fig.text(.04,.90,'¿Distingue Qwen titulares bajistas y alcistas sin las palabras de entrenamiento?',weight='bold',fontsize=14)
fig.text(.04,.81,'BTC   /   Evaluación textual retrospectiva   /   Titulares de 2025 y enero–agosto de 2026',fontsize=10.5)
a.set_title('AUC por representación',loc='left',weight='bold',pad=14)
b.set_title('Diferencia de AUC y percentiles del 95 %',loc='left',weight='bold',pad=14)
b.axvline(0,ls='--',color='#778593')
for i,r in enumerate(p.itertuples()):
 for m,c,v,sign in [('Qwen','#0a746a',r.auc_Q,1),('TF-IDF','#3b5f96',r.auc_T,-1)]:
    a.plot(v,i+sign*.11,'o',color=c,label=m if i==0 else None)
    a.text(v+.012,i+sign*.11,f'{v:.3f}',color=c,va='center',fontsize=9)
 b.plot([r.p025,r.p975],[i,i],lw=3,color='#6584a4')
 b.plot(r.diferencia,i,'o',color='#17344b')
 b.text(r.diferencia,i+.19,f'{r.diferencia:+.3f}',ha='center')
a.set_yticks(range(3),['Subgrupo prospectivo (23)','Lectura interna (71)','Contraste léxico (1.146)'])
a.legend(ncol=2,loc='lower left',frameon=False,fontsize=9)
a.set_xlim(.5,1);b.set_xlim(-.08,.45);b.set_yticks([])
for ax in (a,b):
 ax.set_ylim(-.8,2.48);ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=5);ax.grid(axis='x',color='#e2e8ee');ax.set_axisbelow(True)
fig.text(.04,.06,'5.000 remuestreos por fecha. El subgrupo prospectivo forma parte de la lectura interna. La dirección del titular no es un pronóstico del retorno.',fontsize=9)
fig.savefig(out/'direccion.svg',metadata={'Date':None})
