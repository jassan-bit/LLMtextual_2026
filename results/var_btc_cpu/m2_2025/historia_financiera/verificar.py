"""Pruebas de calendario y validación independiente de los momentos ponderados."""
from auditar import *
import scipy,matplotlib,platform,json
from scipy.stats import genpareto
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def read(s):return pd.read_csv(out/(s+'.csv'))
def check():
    c=read('calendario')
    assert c.dias.sum()==2192 and c.incompletos.sum()==16 and c.cierres_validos.sum()==2176
    assert c.retornos.sum()==2191-32 and c.pares_retorno_rezago.sum()==2190-48
    t=read('tramos');assert t.cierres.sum()==2176 and len(t)==17
    for label,h in read('origenes').groupby('escenario'):
        u=read('ventanas').query('escenario==@label and minimo_pares==253').iloc[0]
        assert sum(h.n_objetivos)==u.dias_hasta_2025 and h.pares_previos.min()>=253
        seen=set()
        for r in h.itertuples():
            train=pd.date_range(r.primer_par,r.corte)
            test=pd.date_range(r.primer_objetivo,r.ultimo_objetivo)
            assert len(train)==r.pares_previos and len(test)==r.n_objetivos and train.max()<test.min()
            assert not seen.intersection(test)
            seen.update(test)
    h=read('ventanas').query("escenario=='continuo' and minimo_pares==253").iloc[0]
    assert h.antes_2025==366 and h.en_2025==365
    z=data();prev=archive('CAViaR_BTC_exploratorio_717.npz','9c16485c8ab816d91d1a11e65a1a09540dd513b00f9a3596ce6fc55a8c0a2ddc')
    for name,Q in [('M0',prev['M0']),('M2-L',prev['M2-L']),('AS_M2-L',z['q'])]:
        v=z['y'][:365]/Q[:365,0]-1;ix=np.flatnonzero(v>0);v=v[ix]
        def checkmom(x):
            x=np.sort(x);n=len(x);b0=x.mean()
            b1=x@(n-np.arange(1,n+1))/(n*(n-1))
            t=2-b0/(b0-2*b1);s=2*b0*b1/(b0-2*b1)
            np.testing.assert_allclose(params(x),[t,s,1+genpareto.ppf(.8,t,scale=s)])
            return t
        row=read('gpd').query('modelo==@name').iloc[0]
        assert np.isclose(row.xi,checkmom(v))
        for r in read('sensibilidad').query('modelo==@name').itertuples():
            ids=np.split(np.arange(len(ix)),np.flatnonzero(np.diff(ix)>r.distancia)+1)
            vals=[checkmom(np.delete(v,k)) for k in ids]
            np.testing.assert_allclose([min(vals),max(vals),len(ids)],[r.xi_min,r.xi_max,r.grupos])
    print('Calendarios y parámetros GPD verificados')
def figures():
    plt.rcParams.update({'font.size':10,'text.color':'#203952','xtick.color':'#385269','ytick.color':'#385269','svg.hashsalt':'historico','svg.fonttype':'none','pdf.fonttype':42})
    fig,ax=plt.subplots(1,2,figsize=(11,4.9))
    fig.subplots_adjust(left=.145,right=.965,bottom=.23,top=.71,wspace=.64)
    fig.text(.045,.897,'Historia financiera disponible y sensibilidad de la cola',size=16,weight='bold')
    fig.text(.045,.817,'BTCUSDT   /   Calendarios potenciales hasta 2025 y estimaciones descriptivas sobre excesos observados en 2025')
    for a in ax:
        a.tick_params(length=0,pad=6)
        for s in a.spines.values():s.set_visible(False)
        a.set_axisbelow(True);a.grid(axis='x',color='#e1e7ee')
    a=ax[0];a.set_title('Días de calibración posibles',pad=12)
    a.barh([2,1,0],[365,731,905],color=['#587493','#388887','#9abeb6'],height=.51)
    a.set_yticks([2,1,0],['Archivo M0','Tramo continuo','Con reinicio']);a.set_xlim(0,1050)
    for i,n in enumerate([365,731,905]):a.text(n+22,2-i,str(n),va='center')
    b=ax[1];b.set_title('Forma de la Pareto generalizada',pad=12);b.axvline(0,ls='--',color='#43536e')
    h=read('sensibilidad').query('distancia==0')
    for i,r in enumerate(h.itertuples()):
        xi=read('gpd').set_index('modelo').loc[r.modelo,'xi']
        b.plot([r.xi_min,r.xi_max],[2-i]*2,color='#427f93',lw=3)
        b.plot(xi,2-i,'o',ms=8,color='#b9583c')
    b.set_xlim(-.43,.43);b.set_ylim(-.55,2.55);b.set_yticks([2,1,0],h.modelo)
    fig.text(.04,.087,'El calendario usa 253 pares previos y cortes mensuales. Solo la primera fila contiene pronósticos ya archivados.')
    fig.text(.04,.036,'Los puntos usan todos los excesos. Las líneas muestran el rango al retirar uno cada vez.',size=9)
    for ext in ['pdf','svg']:fig.savefig(out/('historia.'+ext),metadata={'CreationDate':None} if ext=='pdf' else {'Date':None})
if __name__=='__main__':
    check();figures()
    meta=dict(fecha='2026-12-19',base='db1eb0039954dd88b7b115dcd578dd38ab46d33b',cpu=True,python=platform.python_version(),versiones={m.__name__:m.__version__ for m in [np,pd,matplotlib,scipy]},CAViaR_ajustes_nuevos=0,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('*.*')) if p.suffix in ['.py','.csv','.pdf','.svg']})
    (out/'registro.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
