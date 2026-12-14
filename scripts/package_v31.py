"""Bundle or check the release using only aggregate files and the standard library.

By default no writing is permitted. Run from the repository root.
"""
from argparse import ArgumentParser
import csv
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'results/diagnostics/v31'
PAPER=ROOT/'paper'
BOOK=ROOT/'jbook'
TEXZIP=PAPER/'llm_bitcoin_source.zip'
BOOKZIP=BOOK/'Jupyter_Book_Bitcoin.zip'
MANIFEST=DATA/'SHA256SUMS'
MATS=BOOK/'_static/v31matrices.js'


def required(flag,what):
    if not flag:
        raise ValueError(what)


def bundle():
    src=[PAPER/'llm_bitcoin.tex',PAPER/'elsarticle.cls']+[PAPER/f'figures/v31_{i:02}.pdf' for i in range(1,11)]
    with zipfile.ZipFile(TEXZIP,'w') as z:
        for f in src:
            info=zipfile.ZipInfo(f.relative_to(PAPER).as_posix(),(2026,12,14,12,0,0))
            info.external_attr=0o644<<16
            z.writestr(info,f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)


def csvdata(name):
    with (DATA/(name+'.csv')).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))


def compare():
    report=json.loads((DATA/'report.json').read_text())
    required(report['archive']['verified'] and report['archive']['members']==176,'Open journal')
    required(re.fullmatch('[0-9a-f]{40}',report['archive']['commit']),'Archive reference')
    required(report['adjudicated'] is False and report['replicates']==10000 and report['seed']==1701,'Analysis scope')
    summary=csvdata('performance')
    required(len(summary)==12 and sum(int(x['attempts']) for x in summary)==348,'Trial counts')
    required(sum(int(x['input_tokens']) for x in summary if x['version']=='V3.1')==210316,'Inputs')
    req={'primary':3,'semantic':144,'by_class':720,'confusion':720,'joint_errors':108,
         'alerts':3,'dimension_coverage':60}
    for name,n in req.items():
        required(len(csvdata(name))==n,name)
    counts=json.loads(MATS.read_text().split('=',1)[1].strip().rstrip(';'))
    seen=0
    for m,versions in counts.items():
        for v,readings in versions.items():
            for label,by_dim in readings.items():
                for dim,mat in by_dim.items():
                    code={'V2':'v2','V3.1':'v31'}[v]
                    expected=report['models'][m]['readings'][label][dim][code]['matrix']
                    required(mat==expected and sum(map(sum,mat))==(85 if dim=='all' else 17),'Explorer')
                    seen+=1
    required(seen==72,'Missing matrix')
    required(not any(x['kappa_linear'] or x['macro_f1_all_five'] for x in csvdata('semantic')),'Support')
    for p in csvdata('primary'):
        t=report['completion'][p['model']]
        required(int(p['gains'])-int(p['losses'])==round(17*t['delta']),'Gain mismatch')
        required(abs(float(p['p_holm'])-t['p_holm'])<1e-8,'Holm mismatch')
    return report['archive']['commit']


def archives():
    with zipfile.ZipFile(TEXZIP) as z:
        required(len(z.namelist())==12 and z.testzip() is None,'TeX bundle')
        for p in z.namelist():
            required('..' not in p and not p.startswith('/') and z.read(p)==(PAPER/p).read_bytes(),p)
    with zipfile.ZipFile(BOOKZIP) as z:
        required(z.testzip() is None and z.read('llm_bitcoin.pdf')==(PAPER/'llm_bitcoin.pdf').read_bytes(),'PDF')
        pages={n for n in z.namelist() if n.startswith('e1-') and n.endswith('.html')}
        required(pages=={f'e1-{i:02}.html' for i in range(1,78)},'Chapter coverage')
        for p in (MATS,BOOK/'_static/v31view.js',*(BOOK/'figures').glob('v31_*.svg')):
            required(z.read(p.relative_to(BOOK).as_posix())==p.read_bytes(),p.name)
        for f in DATA.glob('*.csv'):
            required(z.read('v31/'+f.name)==f.read_bytes(),f.name)
        for k in ('pilotdata','edadata','study'):
            obj=json.loads(z.read(f'_static/{k}.js').decode().split('=',1)[1].strip().rstrip(';'))
            if k=='edadata':
                required('archive' not in obj and sum(r['n'] for r in obj['archive_counts'])==180,'Historical archive')
            elif k=='pilotdata':
                required(all(set(x)=={'date','version','words'} for x in obj['docs']),'Historical metadata')
                required(all(set('MCLRU').isdisjoint(x) for x in obj['logs']),'No individual grades')
            else:
                required(len(obj['search'])==85,'Search index')
    text=(PAPER/'llm_bitcoin.tex').read_text()
    required('@@' not in text and len(set(re.findall(r'\\plate\{([0-9]{2})\}',text)))==10,'Incomplete manuscript')
    keys=set(re.findall(r'\\bibitem\{([^}]+)\}',text))
    refs={k for match in re.findall(r'\\cite\{([^}]+)\}',text) for k in match.split(',')}
    required(refs<=keys,'Unresolved reference')


def make_manifest():
    files=[*DATA.glob('*.csv'),DATA/'report.json',DATA/'README.md',DATA/'session.json',
           PAPER/'llm_bitcoin.tex',PAPER/'llm_bitcoin.pdf',PAPER/'elsarticle.cls',
           TEXZIP,BOOKZIP,BOOK/'_toc.yml',BOOK/'_templates/layout.html',MATS,BOOK/'index.md',
           BOOK/'README.md',BOOK/'manuscrito.md',BOOK/'requirements.txt',
           *(BOOK/'_static'/f for f in ('v31view.js','reader.css','reader.js','eda.js')),
           *(BOOK/f'e1-{i:02}.md' for i in range(1,78)),
           *(PAPER/f'figures/v31_{i:02}.pdf' for i in range(1,11)),
           *(BOOK/f'figures/v31_{i:02}.svg' for i in range(1,13)),
           ROOT/'colab/v31_a100.py',ROOT/'protocol/route63/release_v31.json',ROOT/'protocol/route63/contrastes_v31.md',
           *(ROOT/'src'/f'v31_{f}.py' for f in ('evaluation','recovery','contrasts','reference','tables','reader','figures')),
           ROOT/'tests/test_v31_readonly.py',ROOT/'tests/test_v31_publication.py',
           ROOT/'scripts/build_book_v31.py',Path(__file__).resolve()]
    return ''.join(f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(ROOT).as_posix()}\n'
                   for f in sorted(files))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--tex',action='store_true',help='Create the TeX bundle only')
    p.add_argument('--seal',action='store_true',help='Write a first manifest after checking all products')
    args=p.parse_args()
    if args.tex:
        bundle()
    else:
        commit=compare()
        archives()
        body=make_manifest()
        if args.seal:
            with MANIFEST.open('x',encoding='utf-8') as f:
                f.write(body)
        required(MANIFEST.read_text()==body,'File digest mismatch')
        print('Verified',len(body.splitlines()),'files. Archive at',commit)
