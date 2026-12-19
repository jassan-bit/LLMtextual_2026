from analizar_q import *
import matplotlib.pyplot as plt
h,src=prepare()
coverage=[]
for mo,g in h.groupby('mes'):
    for k in src:
        coverage.append(dict(mes=mo,medio=k,dias_mes=len(g),dias_con_cobertura=(g[k]>0).sum(),titulares=g[k].sum(),modales=g[k+'_mod'].sum()))
save('cobertura_mensual',coverage)
m=pd.read_csv(out/'meses.csv')
fig,(a,b)=plt.subplots(1,2,figsize=(11.6,5.2),gridspec_kw={'width_ratios':[1.3,1]})
fig.subplots_adjust(left=.07,right=.97,wspace=.49,bottom=.235,top=.70)
fig.text(.023,.91,'Bitcoin al 99 %  |  Dos meses concentran la ventaja de Qwen',size=17,weight='bold',color='#183447')
fig.text(.023,.825,'Pérdida cuantílica frente a TF-IDF con la misma persistencia mensual  ·  717 pronósticos',size=11,color='#3d5465')
a.set_title('Aporte mensual a la ganancia anual (pp)',loc='left',size=11,weight='bold')
a.axhline(0,lw=.8,color='#71808b')
a.axvline(11.5,lw=.9,color='#71808b',ls='--')
a.bar(range(24),m.aporte_pp,color=['#166784' if x>=0 else '#b64927' for x in m.aporte_pp])
a.set(xticks=[0,5,10,12,17,23],xticklabels=['Ene','Jun','Nov','Ene','Jun','Dic'],ylim=(-.26,1.05))
for i in (17,23):a.text(i-.2,m.aporte_pp.iloc[i]+.045,('%+.3f'%m.aporte_pp.iloc[i]).replace('.',','),ha='center',size=9,weight='bold')
for i,yr in [(5.5,2025),(17.5,2026)]:a.text(i,-.48,str(yr),ha='center',color='#3d5465')
b.set_title('Ganancia de 2026 (%)',loc='left',size=11,weight='bold')
s=pd.read_csv(out/'sensibilidad.csv').query('anio==2026').set_index('omision')
v=[gain(h[h.anio==2026])]+s.loc[['mayores_ahorros_1','mayores_ahorros_2','meses_6_12'],'ganancia'].tolist()
b.axvline(0,color='#71808b',lw=.9)
for i,t in enumerate(v):
    b.barh(i,t,color='#166784' if t>=0 else '#b64927',height=.48)
    b.text(t+(.035 if t>=0 else -.035),i,('%+.3f'%t).replace('.',','),ha='left' if t>=0 else 'right',va='center',size=10)
b.set(yticks=range(4),yticklabels=['Toda la muestra','Sin el mejor día','Sin los dos mejores','Sin junio ni diciembre'],ylim=(3.5,-.5),xlim=(-.83,1.75))
b.set_xticks([-.5,0,.5,1,1.5],['−0,5','0','0,5','1','1,5'])
a.yaxis.set_major_formatter(lambda v,_:('%.1f'%v).replace('.',','))
for ax in (a,b):
    ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=5)
fig.text(.023,.048,'Positivo indica menor pérdida. Las omisiones evalúan sensibilidad y mantienen los pronósticos originales. Diciembre de 2026 llega al día 18.',size=9.5,color='#3d5465')
plt.rcParams['svg.fonttype']='none'
fig.savefig(out/'concentracion.svg')
fig.savefig('anual_q.png',dpi=85)
