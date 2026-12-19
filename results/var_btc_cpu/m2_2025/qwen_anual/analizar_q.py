"""Diagnóstico retrospectivo de predicciones archivadas. Solo CPU, sin estimación."""
from pathlib import Path
import sys
import numpy as np,pandas as pd
out=Path(__file__).resolve().parent
root=out.parent
sys.path[:0]=[str(root),str(root/'tres')]
from persistencia.analizar import read
from regimen.diagnostico import inputs
from procesar import docs,has
themes={
 'caidas_alertas':r'crash\w*|drop\w*|fall\w*|plung\w*|downtrend|bearish|warn\w*|sell[ -]?offs?|capitulat\w*|panic\w*|dump\w*|liquidat\w*',
 'corporativo':r'strategy|microstrategy|saylor|treasur\w*|corporate',
 'macro_politica':r'fed|fomc|tariffs?|inflation|interest rates?|rate cuts?|rate hikes?|trump|regulat\w*|sec',
 'tecnologia_seguridad':r'quantum|cryptography|hack\w*|breach\w*|exploit\w*|theft|stolen',
 'fondos':r'etfs?|inflows?|outflows?|blackrock|fidelity',
 'recuperacion':r'rall\w*|surge\w*|bullish|rebound\w*|recover\w*|breakout\w*|soar\w*'}
def save(n,r):pd.DataFrame(r).to_csv(out/(n+'.csv'),index=False,float_format='%.12g')
def prepare():
    y,p,m,s,b,_=read()
    h=inputs()[0]
    d=docs().query('year>2024').copy()
    assert len(d)==8976 and len(h)==717
    np.testing.assert_array_equal(y,h.y.values)
    def counts(g):return g.groupby('date').size().reindex(h.index,fill_value=0)
    h['n']=counts(d);h['mod']=counts(d[d.modal])
    np.testing.assert_allclose(h.logn,np.log1p(h.n))
    h['rho']=b;h['stress']=h.S>=.75
    for key,pattern in themes.items():
        d[key]=has(d.s,pattern)
        h[key]=counts(d[d.modal&d[key]])
    src=sorted(d.media_name.unique())
    for k in src:
        g=d[d.media_name==k]
        h[k]=counts(g);h[k+'_mod']=counts(g[g.modal])
    assert (h[src].sum(axis=1)==h.n).all()
    h['principal']=np.where(h.n==0,'ninguna',np.where(h[src].max(axis=1)>h.n/2,h[src].idxmax(axis=1),'mixta'))
    B=p['AS_M2-L'][:,1];T=p['BASE_M2-LQ'][:,1]
    np.testing.assert_array_equal(T,p['AS_M2-LQ'][:,1])
    assert np.array_equal(y<B,y<T)
    h['hit']=y<B;h['mov']=T-B
    for k,q in [('base',B),('llm',T)]:h[k]=(y-q)*(.01-(y<q).astype(float))
    h['dif']=h.base-h.llm
    np.testing.assert_allclose(h.dif,(.01-h.hit.astype(float))*h.mov,atol=1e-14)
    h['mes']=m;h['anio']=h.index.year
    return h,src
def gain(g):return 100*g.dif.sum()/g.base.sum()
def summary(g,den):
    return dict(dias=len(g),titulares=g.n.sum(),modales=g['mod'].sum(),excepciones=g.hit.sum(),QL_base=g.base.mean(),QL_qwen=g.llm.mean(),
      ganancia=gain(g) if len(g) else np.nan,aporte_pp=100*g.dif.sum()/den,media_abs_Q=abs(g.Q).mean(),dias_mejora=(g.dif>1e-12).sum())
def main():
    assert __debug__
    h,src=prepare()
    rows=[];medios=[];epis=[];omit=[];bootstrap=[];mix=[]
    for yr,g in h.groupby('anio'):
        den=g.base.sum()
        masks={'total':np.ones(len(g),bool),'excepcion':g.hit,'sin_excepcion':~g.hit,'estres':g.stress,'resto':~g.stress,
               'estres_largo':g.largo>=.75,'extremo':g.S>=.9,'Q_activa':g.Q!=0,'Q_cero':g.Q==0,
               'hasta_18_dic':(g.index.month<12)|(g.index.day<=18),'hasta_noviembre':g.index.month<12}
        for rho in [0,.5,.8]:masks['rho_'+str(rho)]=g.rho==rho
        for k in src:
            masks['mayoria_'+k]=g.principal==k
            masks['modal_'+k]=g[k+'_mod']>0
            masks['sin_modal_'+k]=g[k+'_mod']==0
            medios.append(dict(anio=yr,medio=k,n=g[k].sum(),cuota=g[k].sum()/g.n.sum(),dias=(g[k]>0).sum(),
               modales=g[k+'_mod'].sum(),cuota_modal=g[k+'_mod'].sum()/g['mod'].sum(),dias_modal=(g[k+'_mod']>0).sum()))
        for k in themes:
            masks['tema_'+k]=g[k]>0
            masks['sin_tema_'+k]=g[k]==0
        for k,ix in masks.items():
            rows.append(dict(anio=yr,grupo=k,**summary(g[ix],den)))
        for mo,t in g.groupby('mes'):
            omit.append(dict(mes=mo,ganancia_sin_mes=gain(g[g.mes!=mo]),**summary(t,den)))
        for n in [1,2,3]:
            omit_ix=g.dif.nlargest(n).index
            epis.append(dict(anio=yr,omision='mayores_ahorros_'+str(n),**summary(g.drop(omit_ix),den)))
        for months in [[12],[6,12],[2,6,12]]:
            epis.append(dict(anio=yr,omision='meses_'+'_'.join(map(str,months)),**summary(g[~g.index.month.isin(months)],den)))
    # Descomposición simétrica de la diferencia anual de ganancias en puntos.
    # Pesos por pérdida del control. Categorías ausentes se informan por separado.
    for label,group in [('fuente',h.principal),('estres',h.stress),('excepcion',h.hit),('rho',h.rho),('actividad',h.Q!=0),
                        ('volumen',pd.cut(h.n,[-1,5,10,20,10000],labels=['0-5','6-10','11-20','21+']))]:
        for val in group.unique():
            pair=[g[group.loc[g.index]==val] for _,g in h.groupby('anio')]
            w,v=[g.base.sum()/h[h.anio==yr].base.sum() for g,yr in zip(pair,[2025,2026])]
            a,c=[gain(g) if len(g) else np.nan for g in pair]
            common=w*v>0
            mix.append(dict(factor=label,grupo=val,n25=len(pair[0]),n26=len(pair[1]),peso25=w,peso26=v,g25=a,g26=c,
                 composicion=(v-w)*(a+c)/2 if common else 0,dentro=(w+v)*(c-a)/2 if common else 0,
                 exclusivo=0 if common else (v*c if v else -w*a)))
    for size in (14,7,28):
        rng=np.random.default_rng(20261219)
        vals=[];observ=[]
        for yr,g in h.groupby('anio'):
            n=len(g)
            ix=((rng.integers(n,size=(5000,(n+size-1)//size,1))+np.arange(size))%n).reshape(5000,-1)[:,:n]
            vals.append(100*g.dif.values[ix].sum(1)/g.base.values[ix].sum(1))
            observ.append(gain(g))
        for name,v,z in zip(['2025','2026','brecha_pp'],vals+[vals[1]-vals[0]],observ+[observ[1]-observ[0]]):
            lo,hi=np.percentile(v,[2.5,97.5])
            bootstrap.append(dict(periodo=name,bloque=size,ganancia=z,inferior=lo,superior=hi))
    np.testing.assert_allclose(pd.DataFrame(mix).groupby('factor')[['composicion','dentro','exclusivo']].sum().sum(axis=1),observ[1]-observ[0])
    for n,r in [('grupos',rows),('medios',medios),('meses',omit),('sensibilidad',epis),('bootstrap',bootstrap),('composicion',mix)]:save(n,r)
if __name__=='__main__':main()
