"""Ejecutar en CPU con Python, pandas y numpy desde el directorio de entradas.
Solo escribe agregados diarios y mensuales en el directorio indicado.
"""
from pathlib import Path
import sys, hashlib, re, unicodedata, json
import numpy as np
import pandas as pd

def check(path,digest):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=digest:
        raise ValueError('Entrada distinta de la auditada')

def utc(s):
    return pd.to_datetime(s,utc=True,format='mixed',errors='raise')

def norm(s):
    return ' '.join(re.findall(r'[a-z0-9]+',unicodedata.normalize('NFKC',s).casefold()))

def main(out):
    check('corpus_btc_v1.csv','5a2e4200ac4548329693d65cdfa608e9d8ff57b22b17a21d013c5e77d6298b9b')
    check('observations.csv','5a0b29ed6e9d80ae619edd51a66984f20d7e62b576685df73f4501eb17496f46')
    cols='fuente_id id_noticia id_version titular medio_original idioma uso_texto estado_disponibilidad publicado_en_utc primera_disponibilidad_verificada_utc dia_publicacion_reportado'.split()
    c=pd.read_csv('corpus_btc_v1.csv',usecols=cols,low_memory=False)
    c['stamp']=utc(c.primera_disponibilidad_verificada_utc)
    c['published']=utc(c.publicado_en_utc)
    c['witness']=c.estado_disponibilidad.eq('testigo_temporal_de_version') & c.stamp.notna()
    c['eligible']=c.witness & c.uso_texto.eq('texto_academico')
    first=c[c.eligible].sort_values(['stamp','id_version']).drop_duplicates('id_noticia').copy()
    first['target']=first.stamp.dt.floor('D')+pd.Timedelta(days=1)
    first=first[first.target.between('2023-01-01','2026-08-31')]
    print('familias por fuente y año previo al control de desfase')
    print(first.groupby([first.target.dt.year,'fuente_id']).size())
    k=first[first.fuente_id.eq('KAT')].copy()
    assert len(k)==10947 and k.id_noticia.is_unique
    assert k.idioma.eq('en').all() and k[['titular','medio_original','published']].notna().all().all()
    k['lag']=(k.stamp-k.published).dt.total_seconds()/60
    print('inversiones',sum(k.lag<0))
    k=k[k.lag>=0].copy()
    k['key']=k.titular.map(norm)
    assert k.key.str.len().gt(0).all()
    # Solo se suprimen coincidencias normalizadas si ya existían en las 48 h previas.
    k=k[k.groupby('key').stamp.diff().gt(pd.Timedelta('48h')) | ~k.duplicated('key')].copy()
    k['prefix']=k.key.str.split().str[:6].str.join(' ')
    k['possible_repeat']=k.groupby('prefix').stamp.diff().le(pd.Timedelta('48h'))
    k['late']=(k.stamp+pd.Timedelta('30min')).dt.floor('D')+pd.Timedelta(days=1)
    x=k.groupby('target')
    d=x.agg(n=('id_noticia','size'),outlets=('medio_original','nunique'),median_lag_min=('lag','median'),prefix_repeat=('possible_repeat','sum'))
    shares=k.groupby(['target','medio_original']).size()/d.n
    d['hhi']=shares.pow(2).groupby(level=0).sum()
    d['top_share']=shares.groupby(level=0).max()
    d['log_n']=np.log1p(d.n)
    d['n_30min']=k.groupby('late').size().reindex(d.index)
    d['n_wo_top']=k[k.medio_original.ne(k.medio_original.value_counts().idxmax())].groupby('target').size().reindex(d.index,fill_value=0)
    d['weekday_utc']=d.index.dayofweek
    # El extremo inicial del escenario con demora no tiene el arrastre del día previo.
    d.loc[d.index.min(),'n_30min']=np.nan
    assert d.index.equals(pd.date_range('2026-02-02','2026-05-01',tz='UTC'))
    b=pd.read_csv('observations.csv',usecols=['feature_date','last_close'])
    close=b.set_index(utc(b.feature_date)).last_close.sort_index()
    assert close.index.is_unique and (close>0).all()
    y=np.log(close.asfreq('D')).diff().reindex(d.index)
    assert y.notna().all()
    print('n, medios, días, desplazados, posibles repeticiones',len(k),k.medio_original.nunique(),len(d),sum(k.late!=k.target),k.possible_repeat.sum())
    print('medio más frecuente',k.medio_original.value_counts().head(1).to_dict())
    print('por día',d.describe().round(4).to_string())
    print('mediana y p95 minutos',k.lag.quantile([.5,.95]).to_dict())
    print('n por mes de ingesta',k.groupby(k.stamp.dt.month).size().to_dict())
    print('noches con cambio neto',int((d.n!=d.n_30min).iloc[1:].sum()))
    print('distribución semana',d.groupby('weekday_utc').n.agg(['size','mean']).round(1))
    print('fechas reportadas frente a testigo y permiso')
    rows=[]
    for source,z in c.groupby('fuente_id'):
        for year in ('2023','2024','2025'):
            dates=pd.to_datetime(z.dia_publicacion_reportado,errors='coerce',utc=True,format='mixed').dt.floor('D')
            a=dates.dt.year.eq(int(year))
            w=z.stamp.dt.year.eq(int(year)) & z.witness
            rows.append([source,year,dates[a].nunique(),z.stamp[w].dt.floor('D').nunique(),z.stamp[w & z.eligible].dt.floor('D').nunique()])
    a=pd.DataFrame(rows,columns=['fuente','anio','dias_publicacion_reportada','dias_testigo','dias_testigo_y_permiso'])
    print(a[a.iloc[:,2:].sum(axis=1)>0].to_string(index=False))
    out.mkdir(exist_ok=True,parents=True)
    d.index=d.index.strftime('%Y-%m-%d')
    d.to_csv(out/'panel_diario.csv',index_label='fecha_objetivo_utc',float_format='%.8f')
    a.to_csv(out/'fuentes.csv',index=False)

if __name__=='__main__':
    main(Path(sys.argv[1]))
