from pathlib import Path
import numpy as np,pandas as pd,scipy,matplotlib,hashlib,json,platform
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parent
def read(f):return pd.read_csv(out/(f+'.csv'))
p=read('perfil');d=read('dependencia');e=read('envolvente')
plt.rcParams.update({'font.size':10,'text.color':'#203952','xtick.color':'#385368','ytick.color':'#385368','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'audit010'})
pal=['#32848b','#b86a4f','#7c73ac']
for figid,title,note in [('limite','¿Cuánto cuesta mantener el límite de 0,10?','Reducción porcentual de pérdida conjunta frente al radio 0,10 · Solo calibración de 2025'),('separacion','Beneficio de separar las dos colas en calibración','Reducción porcentual de pérdida frente a la corrección compartida · Radio 0,10 · 2025')]:
    fig,axes=plt.subplots(1,3,figsize=(10.5,4.65),sharey=True)
    fig.subplots_adjust(left=.09,right=.97,top=.74,bottom=.23,wspace=.15)
    fig.text(.05,.90,title,weight='bold',size=16);fig.text(.05,.82,note)
    for i,(ax,model) in enumerate(zip(axes,['TFIDF','Llama','Gemma'])):
        ax.set_title(model.replace('TFIDF','TF-IDF'),weight='bold')
        for j,k in enumerate(['Mean','Attention','Cross']):
            name=model+'_'+k
            if figid=='limite':
                h=p[p.modelo==name].iloc[:-1]
                x=h.limite.astype(float).values
                w=np.isin(x,[.05,.09,.10,.11,.15,.2,.30])
                ax.plot(x[w],100*(1-h.suma.values[w]/h.suma.values[x==.1][0]),marker='os^'[j],color=pal[j],ms=4,label=k)
            else:
                v=d[d.modelo==name].iloc[0]
                ax.bar(np.arange(2)+.24*(j-1),[v.mejora_95_pct,v.mejora_99_pct],width=.23,label=k,color=pal[j])
        if figid=='limite':
            ax.axvline(.10,ls='--',color='#8795a3',lw=1)
            ax.set_xticks([.05,.1,.15,.2,.3],['0,05','0,10','0,15','0,20','0,30'])
        else:ax.set_xticks([0,1],['VaR 95 %','VaR 99 %'])
        ax.grid(axis='y',color='#e2e9ee');ax.set_axisbelow(True)
        for spine in ax.spines.values():spine.set_visible(False)
        ax.tick_params(length=0,pad=7)
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False)
    for ext in ['pdf','svg']:fig.savefig(out/(figid+'.'+ext),metadata={'CreationDate':None} if ext=='pdf' else {'Date':None})
fig,ax=plt.subplots(figsize=(9,4.6));fig.subplots_adjust(left=.09,right=.96,top=.77,bottom=.23)
fig.text(.05,.9,'Las ocho configuraciones superan el valor crítico',size=16,weight='bold')
fig.text(.05,.825,'Cota inferior del estadístico DQ al 99 % · 352 días de 2026 · Corrección máxima de ±10 %')
bars=ax.bar(e.escenario,e.cota_inferior_DQ,color=['#37818b' if x>16 else '#c37656' for x in e.cota_inferior_DQ],width=.65)
ax.bar_label(bars,fmt='%.2f',padding=3)
ax.axhline(12.591587,ls='--',color='#9f4934')
ax.text(4.5,10.1,'Umbral asintótico del 5 % = 12,59',ha='center',color='#91402d',bbox=dict(facecolor='white',edgecolor='none',pad=2.2))
ax.set_xticks(e.escenario,[f'{k} exc.' for k in e.excepciones]);ax.set_ylim(0,33)
ax.set_axisbelow(True);ax.grid(axis='y',color='#e2e9ee')
for spine in ax.spines.values():spine.set_visible(False)
ax.tick_params(length=0,pad=6)
fig.text(.06,.055,'Cada barra representa una configuración posible de las tres fechas que pueden cambiar de estado.',size=9)
for ext in ['pdf','svg']:fig.savefig(out/('envolvente.'+ext),metadata={'CreationDate':None} if ext=='pdf' else {'Date':None})
meta=dict(fecha='2026-12-19',base='e80e8da9366cad69daaebcceeea714f7cd3a1e3d',equipo='CPU',python=platform.python_version(),versiones={m.__name__:m.__version__ for m in [np,pd,scipy,matplotlib]},CAViaR_reestimaciones=0,LP_calibracion=182,simulaciones_pares_por_n_k=100000,sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.iterdir()) if f.suffix in ['.py','.csv','.pdf','.svg']})
(out/'registro.json').write_text(json.dumps(meta,indent=2)+'\n')
