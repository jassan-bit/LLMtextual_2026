from .archivo import pd,np,out,check,test
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'balance','font.size':10,'text.color':'#19334a','xtick.color':'#19334a','ytick.color':'#19334a'})
test()
m=pd.read_csv(out/'metricas.csv').set_index(['periodo','modelo','alfa'])
c=pd.read_csv(out/'contrastes.csv')
for r in c.itertuples():
    a=m.loc[r.periodo,r.control,r.alfa];b=m.loc[r.periodo,r.candidato,r.alfa]
    check(a.dias==b.dias and a.cruces==b.cruces==0 and abs(100*(1-b.QL/a.QL)-r.mejora_pct)<1e-7)
for key in m.index.get_level_values(1).unique():
    for p in [.05,.01]:
        x,y,z=[m.loc[h,key,p] for h in ['total','2025','2026']]
        check(x.excepciones==y.excepciones+z.excepciones and abs(x.QL-(y.QL*365+z.QL*243)/608)<1e-9)
fig,axes=plt.subplots(1,2,figsize=(11,4.6))
fig.subplots_adjust(left=.12,right=.965,top=.68,bottom=.25,wspace=.34)
fig.text(.04,.90,'¿Mejora el VaR de Bitcoin al añadir Qwen a TF-IDF?',weight='bold',fontsize=17)
fig.text(.04,.81,'M2-QT frente a M2-T   /   608 pronósticos diarios   /   Valores positivos favorecen la inclusión de Qwen',fontsize=10.5)
for ax,p in zip(axes,[.05,.01]):
    g=c[(c.control=='M2-T')&(c.candidato=='M2-QT')&(c.bloque==14)&(c.alfa==p)]
    ax.set_title('VaR al '+('95 %' if p==.05 else '99 %'),loc='left',weight='bold',pad=12)
    ax.axvline(0,ls='--',color='#778593')
    for i,r in enumerate(g.itertuples()):
        k=2-i
        col='#147767' if r.mejora_pct>0 else '#af492a'
        ax.plot([r.inferior,r.superior],[k,k],lw=3,color=col)
        ax.plot(r.mejora_pct,k,'o',color='#183750')
        ax.text(r.mejora_pct,k+.17,('%+.2f %%'%r.mejora_pct).replace('.',','),ha='center')
    ax.set_ylim(-.45,2.6);ax.set_yticks([2,1,0],['Total','2025','Ene–ago 2026'] if p==.05 else ['','',''])
    ax.set_xlabel('Reducción de pérdida cuantílica (%)')
    ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=5)
fig.text(.04,.052,'Intervalos descriptivos del 95 % con 5.000 remuestreos pareados por bloques de 14 días. Los ejes horizontales tienen escalas distintas.',fontsize=9)
fig.savefig(out/'contraste.svg',metadata={'Date':None})
