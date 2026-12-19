"""Pruebas sobre resultados públicos, sin datos privados."""
from pathlib import Path
import sys,hashlib,json,platform,xml.etree.ElementTree as ET
import scipy,sklearn,matplotlib,pandas as pd,numpy as np
out=Path(__file__).resolve().parent
def read(k):return pd.read_csv(out/(k+'.csv'))
assert __debug__
g=read('geometria');s=read('espectro');r=read('rango')
assert len(g)==108 and len(r)==6 and len(s)==12375
for row in r.itertuples():
    h=s[(s.modelo==row.modelo)&(s.etapa==row.etapa)]
    assert np.allclose(h.singular**2/(row.n-1),h['lambda'])
    assert np.all(np.diff(h.singular)<=0) and np.isclose(h.acumulada.iloc[-1],1)
    assert 1<=row.estable<=row.PR<=row.efectivo<=row.numerico<=min(row.d,row.n-1)
    for k in [1,2,4,8,16,32,64]:
        if row.etapa=='R':continue
        a=g[(g.modelo==row.modelo)&(g.etapa==row.etapa)&(g.periodo==2024)&(g.representacion==str(k))]
        assert np.isclose(a.retencion.item(),h.acumulada.iloc[k-1])
assert np.allclose(g.error+g.retencion,1)
assert np.allclose(g[g.representacion=='total'][['vecinos','confianza','continuidad','CKA']],1)
assert read('integridad').error_diario.max()<1e-12
assert len(read('integridad'))==2 and len(read('series'))==9
assert (read('series').groupby('modelo').dias.sum()==970).all()
a=read('atenuacion')
assert np.allclose(a.proporcion_activa*a.dispersion*a.cancelacion,a.razon)
assert len(read('semantica'))==88 and len(read('marcadores'))==286
assert (read('incertidumbre').replicas==5000).all()
for i in range(1,13):
    p=out/f'fig{i:02}'
    ET.parse(p.with_suffix('.svg'))
    assert p.with_suffix('.pdf').read_bytes().rstrip().endswith(b'%%EOF')
files=sorted(f for f in out.iterdir() if f.suffix in ['.csv','.py','.pdf','.svg','.bib'])
versions={m.__name__:m.__version__ for m in [np,pd,scipy,sklearn,matplotlib]}
print('OK',len(files),'archivos verificados')
if '--registro' in sys.argv:
    data=dict(fecha='2026-12-19',dispositivo='CPU',python=platform.python_version(),dependencias=versions,base='cf8bc65a3c99bf7cba04aefdd5bab20075b34111',titulares=11053,dias=970,matrices=['Llama','Gemma'],Qwen='solo serie diaria y resultados históricos',pruebas='OK',semillas=[871+2024,871+2025,871+2026,719,602,181226,20261219],sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})
    (out/'registro.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
