from analizar import out,pd,np
import matplotlib.pyplot as plt
z=pd.read_csv(out/'orden.csv').query('bloque==14 and alfa==0.01')
fig,(ax,b)=plt.subplots(1,2,figsize=(11.5,5.1),gridspec_kw={'width_ratios':[1,1.16]})
fig.subplots_adjust(left=.086,right=.97,bottom=.24,top=.70,wspace=.53)
fig.text(.03,.91,'Bitcoin al 99 %  |  ¿Qué parte de la ganancia corresponde al texto?',size=16,color='#14314b',weight='bold')
fig.text(.03,.824,'Variación de la pérdida cuantílica respecto a TF-IDF asimétrico  ·  717 días  ·  Intervalos del 95 %',size=11,color='#375672')
for panel,t,title,names in [(ax,z[z.termino=='texto_primero'],'Con la persistencia de TF-IDF',['Qwen','Llama','Gemma']),(b,z[(z.modelo=='M2-LG')&z.termino.isin(['texto_shapley','rho_shapley','total'])],'Gemma con selección propia',['Texto','Persistencia','Total'])]:
    panel.set_title(title,loc='left',weight='bold',size=12,pad=13)
    panel.axvline(0,color='#74848f',ls='--')
    for i,r in enumerate(t.itertuples()):
        c=['#126580','#126580' if panel==ax else '#ad491c','#126580' if panel==ax else '#06745b'][i]
        panel.plot([r.inferior,r.superior],[i,i],lw=2.3,marker='|',ms=9,color=c)
        panel.plot(r.aporte_pp,i,'o',ms=8,color=c)
        panel.text(r.aporte_pp,i-.17,('%+.3f'%r.aporte_pp).replace('.',','),ha='center',weight='bold',color=c)
    panel.set(yticks=range(3),yticklabels=names,ylim=(2.45,-.64))
    panel.spines[:].set_visible(False);panel.grid(axis='x',alpha=.18)
    panel.tick_params(length=0,pad=6)
    panel.xaxis.set_major_locator(plt.MaxNLocator(6,integer=True))
fig.text(.03,.10,'Puntos porcentuales de mejora. Los valores positivos indican menor pérdida. Los ejes tienen escalas distintas.',size=10)
fig.text(.03,.045,'El panel derecho promedia los dos órdenes de cambio. Bootstrap pareado con 5.000 réplicas y bloques de 14 días.',size=10)
plt.rcParams['svg.fonttype']='none'
fig.savefig(out/'interaccion.svg')
fig.savefig('vista_interaccion.png',dpi=85)
