"""Análisis descriptivo sin estimación de una dirección textual."""
import pandas as pd,numpy as np,json,hashlib
from pathlib import Path
from m0_m1_mc import backtest,loss
if not __debug__:raise RuntimeError('Usar Python sin -O')
out=Path('vd608')
file=Path('privado_vd608.csv')
assert hashlib.sha256(file.read_bytes()).hexdigest()==json.loads((out/'integridad.json').read_text())['sha256']
z=pd.read_csv(file,index_col=0,parse_dates=True,float_precision='round_trip')
assert z.index.equals(pd.date_range('2025-01-01','2026-08-31'))
assert (z.index-pd.to_datetime(z.texto_utc)==pd.Timedelta(days=1)).all()
assert z.n.gt(0).sum()==606 and z.hit01.le(z.hit05).all()
def save(file,rows,cols):
    pd.DataFrame(rows,columns=cols.split()).to_csv(out/(file+'.csv'),index=False,float_format='%.10g')
def group(x,k):
    return x.index.to_series().diff().dt.days.gt(k).cumsum()
def counts(x,c):
    return int(x['hit'+c].sum())
def split(x,c):
    return x[(x['hit'+c]==1)&x.n.gt(0)]
monthly=[];cases=[];rel=[];contexts=[];seq=[]
for c in ['05','01']:
    p=int(c)/100
    assert np.array_equal((z.y<z['q'+c]).astype(int),z['hit'+c])
    for m,b in z.groupby(z.index.to_period('M')):
        monthly.append([c,str(m),len(b),b.n.gt(0).sum(),counts(b,c),len(split(b,c)),b['exceso'+c].sum()])
    for label,b in [('2025',z.iloc[:365]),('2026',z.iloc[365:]),('total',z)]:
        x=split(b,c)
        h=b['hit'+c].groupby(b.index.to_period('M')).sum()
        quarter=x.index.to_period('Q').value_counts()
        y=b.y.values;q=b['q'+c].values
        k,uc,ind,cc,dq,ex=backtest(y,q,p)
        assert k==counts(b,c)
        if label=='2026':
            old=pd.read_csv('controles/metricas.csv').query("modelo=='VD' and alfa==@p").iloc[0]
            np.testing.assert_allclose([k,uc,ind,cc,dq,ex,loss(y,q,p).mean()],old[['excepciones','UC','IND','CC','DQ','exceso','QL']].values.astype(float),rtol=0,atol=1e-8)
        cases.append([c,label,len(b),int(b.n.gt(0).sum()),k,len(x),1-k/len(b),int((h>0).sum()),int(h.max()),len(quarter),int(quarter.max()),uc,ind,cc,dq,ex,loss(y,q,p).mean()])
        for gap in [1,3,7,14]:
            g=x.groupby(group(x,gap))
            sizes=g.size()
            sev=g['exceso'+c].sum()
            rep=g.head(1)
            rel.append([c,label,gap,len(x),len(rep),int((sizes==1).sum()),int(sizes.max()),float(sev.max()/sev.sum()),len(x)-int(sizes.max())])
            if gap==7:
                for i,kind in enumerate(['baja','media','alta']):
                    for trend,flag in [('negativa',True),('no_negativa',False)]:
                        def mask(v):return v.grupo.eq(i)&(v.prev20.lt(0)==flag)
                        contexts.append([c,label,kind,trend,mask(b[b.n>0]).sum(),mask(x).sum(),mask(rep).sum()])
    for dt in ['2025-06-30','2025-09-30','2025-12-31','2026-03-31','2026-06-30','2026-08-31']:
        b=z.loc[:dt];x=split(b,c)
        seq.append([c,dt,len(b),len(x),group(x,7).nunique(),len(x)-x.index.to_period('M').value_counts().max()])
save('mensual',monthly,'cola mes n activas excepciones con_texto exceso_acumulado')
save('resumen',cases,'cola periodo n activas excepciones con_texto cobertura meses_con_evento max_mes trimestres_con_evento max_trimestre UC IND CC DQ exceso QL')
save('rachas',rel,'cola periodo separacion excepciones episodios aislados max_tamano cuota_exceso_maxima minimo_sin_mayor')
save('contextos',contexts,'cola periodo volatilidad tendencia dias_con_texto excepciones inicios_episodio')
save('acumulado',seq,'cola corte n excepciones episodios7 minimo_sin_mes')
