"""Conversión local y estricta de futuros logits. Sin acceso a red ni ejecución de modelos."""
import numpy as np
import pandas as pd
from scipy.special import expit

def exigir(ok,msg):
    if not ok: raise ValueError(msg)

def panel_m2(titulares,pares,n):
    """n contiene el número esperado de titulares por fecha objetivo UTC sin zona."""
    t=titulares.copy()
    p=pares.copy()
    exigir(n.index.is_unique and n.index.is_monotonic_increasing and n.index.tz is None,'calendario')
    exigir(t.id.notna().all() and t.id.is_unique and len(t)>0,'id')
    exigir(set(t.id)==set(p.id) and len(p)==5*len(t),'panel incompleto')
    exigir(p.dimension.isin(list('MCLRU')).all() and not p.duplicated(['id','dimension']).any(),'dimensiones')
    exigir(p.valido.eq(True).all() and p.valido.notna().all(),'fallo técnico')
    exigir(np.isfinite(p[['zA','zB']].to_numpy(dtype=float)).all(),'logits')
    exigir(t.indexed_date.map(lambda x:pd.Timestamp(x).tzinfo is not None).all(),'zona')
    stamp=pd.to_datetime(t.indexed_date,utc=True,format='mixed')
    day=stamp.dt.floor('D')
    exigir((day.dt.strftime('%Y-%m-%d')==t.publish_date).all(),'fecha')
    t['objetivo']=(day+pd.Timedelta(days=1)).dt.tz_localize(None)
    exigir((stamp+pd.Timedelta(minutes=30)<day+pd.Timedelta(days=1)).all(),'corte')
    exigir(t.objetivo.isin(n.index).all(),'fuera del calendario')
    exigir(np.array_equal(t.groupby('objetivo').size().reindex(n.index,fill_value=0),n),'conteo')
    margen=p.zB.to_numpy(dtype=float)-p.zA.to_numpy(dtype=float)
    exigir(np.isfinite(margen).all(),'margen')
    p['q']=expit(margen)
    diario=p.pivot(index='id',columns='dimension',values='q')[list('MCLRU')].join(t.set_index('id').objetivo).groupby('objetivo').mean()
    diario['Q']=diario.mean(axis=1)
    diario=diario.reindex(n.index,fill_value=0)
    diario['sin_titulares']=n.eq(0)
    return diario
