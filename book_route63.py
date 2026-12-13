"""Compile the route-specific teaching materials from audited, public-safe derivatives."""
import json
import shutil
from pathlib import Path
from src.route63_examples import buy

PROTOCOL=['README.md','compliance.csv','cumplimiento.md','episodes.csv','format_en.txt','plan.json']
OUTPUT=['audit.json','crossings.csv','development.csv','later_versions.csv','lexical.csv','multiplicity.csv',
        'synthetic.json','synthetic_bootstrap.json']
COLAB='colab/25_validacion_manual.ipynb'


def materials():
    return (['protocol/route63/'+n for n in PROTOCOL]+['results/route63/'+n for n in OUTPUT]+
            ['requirements-route63.txt', COLAB])


def prepare(root,book,read):
    p=root/'protocol/route63'
    d=root/'results/route63'
    matrix=read(p/'compliance.csv')
    assert all((root/x['Archivo o enlace']).is_file() for x in matrix)
    cases=json.loads((d/'synthetic.json').read_text())
    assert len(matrix)==23 and len(cases)==21
    assert all(c['esperado']==c['obtenido'] and c['material']=='ficticio' for c in cases)
    sim={}
    for actual in ('hecho','plan'):
        for pred in ('hecho','plan'):
            for mode,copies in [('twice',2),('one',1),('shared',2),('none',0)]:
                sim['|'.join((actual,pred,mode))]=buy(actual,pred,copies,mode=='shared')
    dev=read(d/'development.csv')
    assert [int(dev[-1][k]) for k in ('docs','sentences','neg_sentences','revisions','crossing')]==[100,6986,865,197,6]
    payload=dict(matrix=matrix,cases=cases,examples=sim,dev=dev)
    (book/'_static/route63data.js').write_text('window.routeData='+json.dumps(payload,ensure_ascii=False,
        separators=(',',':'),allow_nan=False)+';\n',encoding='utf8')


def assets(root,out):
    paths=[root/x for x in materials() if not x.startswith('requirements')]
    paths.extend(sorted((root/'notebooks').glob('2[1-4]_*.ipynb')))
    files=[]
    (out/'route63').mkdir(exist_ok=True)
    for src in paths:
        rel='route63/'+src.name
        assert rel not in files
        shutil.copyfile(src,out/rel)
        files.append(rel)
    return files
