"""Diagnóstico exploratorio. La lectura auxiliar del analista IA no es referencia humana."""
import json, numpy as np, pandas as pd
from pathlib import Path
expected=['undetermined','undetermined','decrease','increase','undetermined','decrease','decrease','undetermined','undetermined','decrease','undetermined','increase','stable','decrease','stable','stable']
rows=[json.loads(s) for s in Path('privado.jsonl').read_text().splitlines()]
assert len(rows)==16 and [r['index'] for r in rows]==list(range(16))
details=[]
for row in rows:
    i=row['index']
    for k,r in row['answers'].items():
        a,b=r['original'],r['other']
        x,y=(a,b) if r['cited'] else (b,a)
        details.append(dict(i=i,panel='principal' if i<12 else 'contraste',dim=k,cita=r['cited'],positivo=a['q']>=.5,positivo_sin_cita=a['q']>=.5 and not r['cited'],cambia=(x['q']>=.5)!=(y['q']>=.5),diferencia=x['q']-y['q'],q=a['q'],masa=a['mass']))
frame=pd.DataFrame(details)
def summary(g):
    return g.agg(n=('i','size'),citadas=('cita','sum'),positivas=('positivo','sum'),sin_respaldo_extractor=('positivo_sin_cita','sum'),cambios=('cambia','sum'),delta_medio=('diferencia','mean'),q_media=('q','mean'),masa_mediana=('masa','median'))
for key in ['panel',['panel','dim']]:
    a=summary(frame.groupby(key))
    print(a.to_string())
    a.to_csv('resumen.csv' if key=='panel' else 'dimensiones.csv')
d=pd.DataFrame([dict(panel='principal' if i<12 else 'contraste',lectura=expected[i],normal=r['direction'][0][0],inverso=r['direction'][1][0]) for i,r in enumerate(rows)])
d['acuerdo']=d.normal==d.inverso
d['coincide1']=d.normal==d.lectura
d['coincide2']=d.inverso==d.lectura
d['ambas']=d.coincide1&d.coincide2
a=d.groupby('panel')[['acuerdo','coincide1','coincide2','ambas']].sum()
print(a)
a.to_csv('direccion.csv')
print(pd.crosstab(d.lectura,d.normal))
print(pd.crosstab(d.lectura,d.inverso))
print('seconds',sum(r['seconds'] for r in rows))
