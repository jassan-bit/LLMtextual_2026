"""E2 diagnostics after independent adjudication. No I/O on import."""
import numpy as np
import pandas as pd

TYPES = {
    'E01':'falso positivo de evidencia',
    'E02':'falso negativo de evidencia',
    'E03':'confusión entre NE y cero',
    'E04':'riesgo técnico frente a económico',
    'E05':'fraude frente a liquidez',
    'E06':'volumen frente a precio',
    'E07':'acusación frente a sentencia',
    'E08':'pérdida realizada frente a incertidumbre',
    'E09':'sobreestimación ordinal',
    'E10':'subestimación ordinal',
    'E11':'segmento citado inexistente',
    'E12':'cita existente irrelevante',
    'E13':'justificación contradictoria',
    'E14':'agregación incorrecta',
    'E15':'error atribuible a segmentación'
}
AUTO = ('E01','E02','E03','E09','E10')
KEYS = ['reading','model','arm','doc','dim']
def flags(frame):
    """One row per scheduled decision, including failures. Manual flags are nullable."""
    a=frame.copy().reset_index(drop=True)
    if a.empty or a[KEYS+['family','source','truth','valid','review']].isna().any().any():
        raise ValueError('incomplete identifiers or reference')
    if a.duplicated(KEYS).any() or not a.dim.isin(list('MCLRU')).all():
        raise ValueError('duplicate or unknown dimension')
    if not a.groupby(KEYS[:-1]).size().eq(5).all():
        raise ValueError('retain all five rows')
    if not a.groupby('doc')[['family','source']].nunique().eq(1).all().all():
        raise ValueError('unstable document')
    if not a.groupby(['reading','doc','dim']).truth.nunique().eq(1).all():
        raise ValueError('different reference')
    for k in ['valid','review']:
        if not pd.api.types.is_bool_dtype(a[k]):raise ValueError('boolean required')
    if not a.truth.isin(range(-1,4)).all() or not a.pred.dropna().isin(range(-1,4)).all():
        raise ValueError('scale')
    y=a.truth
    p=a.pred.astype(float)
    ok=a.valid & ~a.review & p.notna()
    numeric=ok & y.ge(0) & p.ge(0)
    for col,mask,hit in [
        ('E01',ok & y.eq(-1),p.ge(0)),('E02',ok & y.ge(0),p.eq(-1)),
        ('E03',ok,(y.eq(-1)&p.eq(0))|(p.eq(-1)&y.eq(0))),
        ('E09',numeric,p.gt(y)),('E10',numeric,p.lt(y))]:
        a[col]=hit.astype('boolean').where(mask)
    for col in set(TYPES)-set(AUTO):
        if col not in a:a[col]=pd.NA
        if not a[col].dropna().map(lambda x:isinstance(x,(np.bool_,bool))).all():
            raise ValueError('manual flags must be true, false or null')
        a[col]=a[col].astype('boolean')
    a['unclassified']=~ok
    return a

def frequencies(frame):
    a=flags(frame)
    fixed=['reading','model','arm']
    result=[]
    for view in [[],['dim'],['source'],['family'],['dim','source','family']]:
        for key,sub in a.groupby(fixed+view,sort=False,observed=True):
            for code,label in TYPES.items():
                n=sub[code].count()
                hits=int(sub[code].sum()) if n else None
                result.append({**dict(zip(fixed+view,key)),'view':'+'.join(view) or 'all',
                    'code':code,'label':label,'scheduled':len(sub),'unclassified':int(sub.unclassified.sum()),
                    'assessed':n,'hits':hits,'frequency':hits/n if n else None})
    return pd.DataFrame(result)
