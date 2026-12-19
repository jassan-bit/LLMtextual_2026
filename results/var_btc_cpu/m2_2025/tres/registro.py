"""Metadatos de ejecución y huellas de resultados. Sin registros individuales."""
from pathlib import Path
import hashlib,json,sys,numpy as np,pandas as pd,scipy,sklearn
from comparar import here,MODELS
out={'python':sys.version.split()[0],'numpy':np.__version__,'scipy':scipy.__version__,'pandas':pd.__version__,'sklearn':sklearn.__version__,'bloques':[14,7,28],'replicas':5000,'semilla':20261218,'fechas':717,'inicio':'2025-01-01','fin':'2026-12-18','modelos':{},'sha256':{}}
for k,(name,rev) in MODELS.items():
    with np.load(k+'.npz',allow_pickle=False) as z:
        x=z['x']
        out['modelos'][k]=dict(modelo=name,revision=rev,torch=str(z['torch']),transformers=str(z['transformers']),forma=list(x.shape),error_norma=float(abs(np.linalg.norm(x,axis=1)-1).max()),sha256_matriz=hashlib.sha256(x.tobytes()).hexdigest())
for p in [here/'metricas.csv',here/'contrastes.csv',Path('privado_tres.npz'),Path('M2-LL.csv'),Path('M2-LG.csv')]:
    out['sha256'][p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
(here/'ejecucion.json').write_text(json.dumps(out,indent=2)+'\n')
