"""Shared definitions. Execute modules from the repository root with python -m src.NAME."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json, csv, sys, re, unicodedata
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'replication'))
RAW=ROOT/'data'
PRO=ROOT/'protocol'
RES=ROOT/'results'
TAB=RES/'tables'
STA=RES/'statistics'
DIA=RES/'diagnostics'
SPL=PRO/'splits'
FIG=RES/'figures'
DIM=list("MCLRU")
ORDER=['train','validation','calibration','test2025','test2026']
SEED=1701
for d in [TAB,STA,DIA,SPL,FIG]:d.mkdir(exist_ok=True,parents=True)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def save(df,path):
    pd.DataFrame(df).to_csv(path,index=False,float_format='%.8g',lineterminator='\n')
def read(path):
    return pd.read_csv(path,keep_default_na=False,low_memory=False)
def js(file,obj):
    file.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,indent=1,default=lambda v:v.item())+'\n')
def norm(s):
    return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def words(s):
    return re.findall(r"[^\W\d_]+(?:[’'-][^\W\d_]+)*|\d+(?:[.,]\d+)?",s.casefold(),re.UNICODE)
def sentences(s):
    # Exact offsets. Soft newlines inside a sentence are preserved.
    return [(m.start(),m.end(),m.group()) for m in re.finditer(r'\S[\s\S]*?(?=(?<=[.!?])\s+(?=[A-Z0-9"“])|\n\s*\n|\s*\Z)',s)]
def numbered(title,s):
    return {'T000':title,**{f'S{i:03}':v for i,(_,_,v) in enumerate(sentences(s),1)}}
def data():
    c=read(RAW/'corpus_btc_v1.csv')
    cal=read(ROOT/'replication/derived/calendar.csv')
    c['date']=c.corte_minimo_por_disponibilidad_utc.str[:10]
    c['period']=c.date.map(cal.set_index('fecha_objetivo_utc').period.astype(str)).fillna('')
    c['full']=c.cuerpo_completo_verificado.eq(1)&c.uso_texto.eq('texto_academico')&c.texto_entregado.str.strip().ne('')
    c['key']=c.id_noticia+'|'+c.idioma
    return c.sort_values(['primera_disponibilidad_verificada_utc','id_version']),cal
def optech(c):
    p=c[c.full & c.fuente_id.eq('OP')].copy()
    p['first']=~p.key.duplicated()
    p['stage']=p.period.map({'Fit':'train','Cal':'calibration','2025':'test2025','2026':'test2026'}).fillna('gap')
    p.loc[p.period.eq('Fit') & p.date.ge('2024-07-01'),'stage']='validation'
    return p
def development(c):
    op=optech(c)
    dev=op[op['first'] & op.stage.isin(ORDER[:3])].copy()
    doj=c[c.full & c.fuente_id.eq('DOJ') & c.dia_publicacion_reportado.str[:4].isin(['2023','2024'])].sort_values(['dia_publicacion_reportado','id_version']).drop_duplicates('id_noticia').copy()
    doj['stage']='archive'
    doj['date']=doj.dia_publicacion_reportado
    return pd.concat([dev,doj],ignore_index=True).sort_values(['date','id_version'])
def stats(x):
    a=pd.Series(x,dtype=float).dropna()
    if a.empty:return dict(n=0)
    q=a.quantile
    return dict(n=len(a),mean=a.mean(),median=a.median(),mode=a.mode().iloc[0] if a.value_counts().max()>1 else None,
        variance=a.var(),sd=a.std(),cv=a.std()/a.mean() if a.mean()>0 else None,min=a.min(),q1=q(.25),q3=q(.75),
        iqr=q(.75)-q(.25),p90=q(.9),p95=q(.95),p99=q(.99),max=a.max(),skew=a.skew(),excess=a.kurt())

