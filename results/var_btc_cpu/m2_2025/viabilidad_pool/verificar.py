"""Pruebas y figuras públicas. No requiere archivos privados."""
from pathlib import Path
import platform,json,hashlib
import numpy as np,pandas as pd,scipy,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parent
def read(f):return pd.read_csv(out/(f+'.csv'))
assert __debug__
d=read('denso');r=read('rango');s=read('sensibilidad');b=read('bloques');h=read('soporte');z=read('solapamiento')
assert len(s)==42 and len(z)==40 and len(b)==12 and len(r)==18
assert (d.rango_medias+d.nulidad_min_lineal==d.d).all() and d.error_historico.max()<1e-12
assert (h.vacios+h.uno+h.multiples==h.dias).all()
for k,g in h.groupby('nivel'):
    assert np.allclose(g.esperadas,g.dias*(1-k))
    assert np.allclose(g.iloc[0,2:].astype(float),g.iloc[1:,2:].sum().astype(float))
assert (r.p==r.rango).all() and (r.rango_min_omision_trimestre==r.p).all()
assert s.mediana_fraccion.between(0,1).all()
assert np.allclose(s[s.metodo=='Mean'].mediana_fraccion,1)
for m in ['Llama','Gemma']:
    for tag in ['Mean','Attention']:
        val=z.query('modelo==@m and comparador==@tag and controles==1 and trimestre_excluido==0').fraccion_cross_ortogonal.item()
        assert np.isclose(val,r[(r.modelo==m)&r.columnas_texto.str.startswith(tag+'+estado')].fraccion_ultima_unica.item())
    g=s.query("grupo=='total' and modelo==@m and beta<=1 and beta!=0.5").set_index('metodo')
    for tag in ['Attention','Cross']:
        assert np.allclose(b.query('modelo==@m and metodo==@tag').diferencia_media,g.media_cambio[tag]-g.media_cambio.Mean)
plt.rcParams.update({'font.size':10,'text.color':'#223950','xtick.color':'#35536b','ytick.color':'#35536b','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'pool365'})
for k,title,sub in [('sensibilidad','¿Cuánto cambia la señal al retirar un titular?','Mediana del mayor cambio diario en unidades de desviación típica de 2024. Intensidad fija de uno.'),('solapamiento','Variación de Cross que queda fuera del control','Porcentaje ortogonal al comparador, su interacción con el estado y los controles comunes.')]:
    fig,axes=plt.subplots(1,2,figsize=(9.8,4.3),sharey=True)
    fig.subplots_adjust(left=.085,right=.97,top=.74,bottom=.23,wspace=.17)
    fig.text(.045,.9,title,weight='bold',size=16);fig.text(.045,.825,sub)
    for i,ax in enumerate(axes):
        for j,m in enumerate(['Llama','Gemma']):
            color=['#468898','#c47964'][j]
            if k=='sensibilidad':
                group=['total','estres'][i]
                u=s.query('grupo==@group and modelo==@m and (beta==1 or beta==0)').set_index('metodo').loc[['Mean','Attention','Cross']]
                ax.bar(np.arange(3)+.32*(j-.5),u.mediana_cambio,width=.3,color=color,label=m)
                ax.set_xticks(range(3),u.index);ax.set_title(['362 días con varios titulares','49 de ellos en estrés'][i])
            else:
                tag=['Mean','Attention'][i]
                u=z.query('modelo==@m and controles==1 and comparador==@tag')
                ax.plot(np.arange(5),100*u.fraccion_cross_ortogonal,marker=['o','s'][j],color=color,label=m)
                ax.set_xticks(range(5),['Año','Sin T1','Sin T2','Sin T3','Sin T4'])
                ax.set_title('Comparador '+tag);ax.set_ylim(bottom=0)
        ax.grid(axis='y',color='#e1e8ef');ax.set_axisbelow(True)
        for p in ax.spines.values():p.set_visible(False)
        ax.tick_params(length=0,pad=7)
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=2,frameon=False)
    for ext in ['pdf','svg']:fig.savefig(out/(k+'.'+ext),metadata={'CreationDate':None} if ext=='pdf' else {'Date':None})
    plt.close(fig)
meta=dict(fecha='2026-12-19',base='c6977c425eb1cc3b29e06b30d52d48cff16b564a',equipo='CPU',python=platform.python_version(),dependencias={m.__name__:m.__version__ for m in [np,pd,scipy,matplotlib]},periodo='2025',dias=365,replicas=5000,semillas=[1708,1715,1729],entrenamientos=0,pruebas='OK',sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir()) if p.suffix in ['.py','.csv','.pdf','.svg']})
(out/'registro.json').write_text(json.dumps(meta,indent=2)+'\n')
print('OK',len(meta['sha256']))
