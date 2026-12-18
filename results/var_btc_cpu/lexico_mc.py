"""Uso desde results/var_btc_cpu con corpus privado en cwd.
python lexico_mc.py carpeta_csv previa adicional daily_2020_2025.csv risk_lexicon.csv
"""
from pathlib import Path
import sys,re,hashlib
import pandas as pd
import numpy as np
from m0_m1_mc import panel
if __name__=='__main__':
    sys.path.insert(0,str(Path('gdelt').resolve()))
    from cruce_mediacloud import mc
    z=panel(sys.argv[4])
    lex=Path(sys.argv[5])
    assert hashlib.sha256(lex.read_bytes()).hexdigest()=='98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880'
    w=pd.read_csv(lex)
    sets={s:set(g.term) for s,g in w.groupby('signal')}
    sets['D']=set(w.term)
    m=mc[mc.target.dt.tz_localize(None).isin(z.index)].copy()
    m['date']=m.target.dt.tz_localize(None)
    assert len(m)==5922 and m.groupby('date').size().reindex(z.index,fill_value=0).eq(z.n).all()
    assert ((m.stamp+pd.Timedelta(minutes=30))<m.target).all()
    out=Path('lexico_2025')
    out.mkdir(exist_ok=True)
    words=m.title.map(lambda x:re.findall('[a-z]+',x.lower()))
    length=words.map(len)
    assert length.min()>0
    for k,v in sets.items():
        m[k]=1000*words.map(lambda x:sum(t in v for t in x))/length
    m['periodo']=np.where(m.date.dt.year==2025,'evaluacion','entrenamiento')
    m['mes']=m.date.dt.strftime('%Y-%m')
    stats=[]
    for key in ['periodo','media_name','mes']:
        for label,g in m.groupby(key):
            for k in sets:
                stats.append([key,label,k,len(g),int((g[k]>0).sum()),g[k].mean(),g[k].median(),int(g.groupby('date')[k].max().eq(0).sum())])
    pd.DataFrame(stats,columns='grupo nivel dimension titulares con_senal densidad_media mediana dias_activos_sin_senal'.split()).to_csv(out/'cobertura.csv',index=False)
    pd.DataFrame([(k,sum(x.count(k) for x in words)) for k in sorted(sets['D'])],columns=['termino','menciones']).to_csv(out/'terminos.csv',index=False)
    z['D']=m.groupby('date').D.mean().reindex(z.index,fill_value=0)
    z['Dfill']=z.D.where(z.n>0,z.D.where(z.n>0).expanding().median().shift())
    z['D7']=z.D.shift(7).fillna(0)
    for host,key in [('newsbtc.com','no_newsbtc'),('yahoo.com','no_yahoo')]:
        subset=m[m.media_name!=host].groupby('date').D
        z[key]=subset.mean().reindex(z.index,fill_value=0)
        z[key+'_n']=np.log1p(subset.size().reindex(z.index,fill_value=0))
    assert z.notna().all().all()
    print(z.groupby(z.index.year).D.agg(['mean','median',lambda x:(x==0).sum()]))
    z['absret']=z.lag.abs()
    print(z[['D','logn','n','absret']].corr().D)
    print(z[['D','logn','n','absret']].corr('spearman').D)
    from fit_lexico import run
    run(z)
