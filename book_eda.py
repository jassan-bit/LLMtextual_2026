"""Copy reviewed public derivatives into the private offline edition."""
import csv, json, shutil, subprocess, sys
from pathlib import Path

def extend(root,book,data,read):
    protocol=root/'protocol'
    res=root/'results'
    refs=read(protocol/'literatura_ampliada.csv')
    assert refs[:38]==data['refs'] and len(refs)==64 and len(set(r['Título'] for r in refs))==64
    data['more']=refs[38:]
    bundle={}
    for name in ['qc','days','periods','inventory_by_group','archive','documents','token_summary','token_counts',
                 'tokenizers','exposure','split_manifest','drift','data_dictionary','correlation_time','descriptive']:
        path=next(d/(name+'.csv') for d in [protocol,res/'tables',res/'statistics'] if (d/(name+'.csv')).exists())
        values=read(path)
        if name=='token_counts':
            values=[{k:v for k,v in row.items() if k not in ['hash_solicitud','cerca_de']} for row in values]
        if name=='documents':
            values=[{k:r[k] for k in ['version','story','source','lang','stage','date','words','chars','sentences','ttr','mattr50','entropy']} for r in values]
        bundle[name]=values
    (book/'_static/edadata.js').write_text('window.eda='+json.dumps(bundle,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    if not (res/'figures/figuras_eda.pdf').exists():
        subprocess.run([sys.executable,'-m','src.visualization'],cwd=root,check=True)

def extra_files(root,out):
    res=root/'results'; protocol=root/'protocol'
    assets=list((res/'figures').glob('*.svg'))+list((res/'figures').glob('*.pdf'))
    assert len(assets)==51
    assets+=[protocol/s for s in ['cumplimiento_e1_parte2.md','annotation_form.csv','literatura_ampliada.csv','preregistration.json','preregistration.yaml',
            'preregistration.md','corpus_datasheet.md','sources.csv','data_dictionary.csv','tokenizers.csv','split_manifest.csv','exposure.csv']]
    for name in ['descriptive','inventory_by_group','days','periods','correlation_time','qc','missing','ngrams','tfidf',
                 'cooccurrence','mentions','grade_support','length_grade','budget','token_counts','segments','intersections','drift','planning_S']:
        assets+=list(res.glob('*/'+name+'.csv'))
    (out/'eda').mkdir(exist_ok=True)
    for p in assets:
        shutil.copy2(p,out/'eda'/p.name)
    return ['eda/'+p.name for p in assets]

def offline_files(root):
    included=['src/*.py','tests/*.py','notebooks/*.ipynb','protocol/*.csv','protocol/splits/*.csv','protocol/preregistration.*',
        'protocol/corpus_datasheet.md','protocol/methodology_log.md','protocol/cumplimiento_e1_parte2.md',
        'results/tables/*.csv','results/statistics/*.csv','results/statistics/*.json','results/diagnostics/*.csv',
        'results/diagnostics/*.json','protocol/*.sha256','requirements-eda.txt','replication/requirements.txt','protocol/rubrica_v2.md']
    skip={'notebooks/01_atencion.ipynb','notebooks/02_evidencia.ipynb','protocol/casos_sinteticos.csv'}
    return sorted({p.relative_to(root).as_posix() for pattern in included for p in root.glob(pattern)}-skip)

