"""Static inputs for the four offline labs. No remote requests."""
from pathlib import Path
import json
import shutil
from src.inference_power import indices

PRO=['pages.csv','references.csv','rubric.csv','controls.csv','products.csv','reproduce.md','snapshot.json','checksums.sha256']
RES=['alignment.csv','alignment_artificial.json','contrasts_observed.csv','contrasts_artificial.csv',
     'diagnosis.json','power.csv','extension.csv']
def materials():
    return ['protocol/inference/'+k for k in PRO]+['results/inference/'+k for k in RES]+['requirements-inference.txt']

def assets(root,out):
    (out/'inference').mkdir(exist_ok=True)
    paths=[root/x for x in materials() if '/' in x]
    paths+=[next((root/'notebooks').glob(str(i)+'_*.ipynb')) for i in range(26,31)]
    files=[]
    for src in paths:
        rel='inference/'+src.name
        assert rel not in files
        shutil.copyfile(src,out/rel)
        files.append(rel)
    return files

def prepare(root,book,read):
    tables={Path(k).stem:read(root/'protocol/inference'/k) for k in PRO if k.endswith('.csv')}
    for f in tables.values():
        for r in f:
            if 'Archivo' in r:assert (root/r['Archivo']).is_file(),r
    assert len(tables['rubric'])==12 and sum(int(i['Máximo']) for i in tables['rubric'])==100
    power=[{k:float(x) if x else None for k,x in row.items()} for f in ('power.csv','extension.csv')
           for row in read(root/'results/inference'/f)]
    assert len(power)==62
    samples={str(k):indices(16,k,32).tolist() for k in (1,2,4,8)}
    payload=json.dumps(dict(**tables,power=power,samples=samples),ensure_ascii=False,allow_nan=False,separators=(',',':'))
    (book/'_static/inferencedata.js').write_text('window.inferenceData='+payload+';\n',encoding='utf-8')
    return tables
