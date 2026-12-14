"""Verify the release offline without executing the manual notebook."""
import hashlib,json,zipfile,re
import xml.etree.ElementTree as ET
from pathlib import Path
from bs4 import BeautifulSoup
import nbformat

root=Path(__file__).resolve().parent
dist=root/'book-dist'
archive=dist/'Jupyter_Book_Bitcoin.zip'
with zipfile.ZipFile(archive) as z:
    assert not z.testzip()
    names=z.namelist()
    assert len(set(names))==len(names)
    assert len([f for f in names if f.startswith('notebooks/') and f.endswith('.ipynb')])==29
    pages=[f for f in names if '/' not in f and f.endswith('.html')]
    assert len(pages)==75
    assert all(f'e1-{i}.html' in pages for i in range(64,68))
    assert not any(n.endswith('evidencia_privada.zip') or 'E1-ESTRUCTURA-V2-01/' in n for n in names)
    assert z.read('llm_bitcoin.pdf') == (root/'paper/llm_bitcoin.pdf').read_bytes()
    checks=json.loads(z.read('results/diagnostics/e1_v3/cpu.json'))
    assert checks['generation_calls']==0 and sum(r['v2_complete'] for r in checks['rows'])==38
    for path in names:
        b=z.read(path)
        assert not path.startswith(('data/','upload/','tokcache/','reviewpdf/','/')) and '..' not in Path(path).parts
        assert not path.endswith(('.safetensors','.pem','.xlsx','.partial','adaptacion_interna.md'))
        if path.endswith('.svg'):ET.fromstring(b)
        if path.endswith(('.js','.html','.md','.jsonl','.csv','.ipynb','.json','.txt','.py')):
            assert not re.search(rb'(?:hf_[a-zA-Z0-9]{32,}|gh[pousr]_[a-zA-Z0-9]{35,}|github_pat_[0-9A-Za-z_]{28,})',b),path
        if path.endswith('.ipynb'):nbformat.validate(nbformat.reads(b.decode(),as_version=4))
    for p in dist.rglob('*'):
        if p.is_file() and p!=archive:assert z.read(p.relative_to(dist).as_posix())==p.read_bytes()
    result=json.loads(z.read('results/colab/E1-COLAB-VALIDACION-01/agreement_v2.json'))
    assert result['pooled']['matches']==84 and result['pooled']['pairs']==85
    assert all(not Path(n).name.startswith(('lectura_A.json','lectura_B','validation_17.json',
                                            'consenso_validacion','episodios_consenso')) for n in names)
    assert 'e1-63.html' in pages and 'e1-62.html' in pages
    dl=0
    for name in pages:
        s=BeautifulSoup(z.read(name).decode(),'html.parser')
        assert len(s.select('nav a[href^="e1-"]'))==67,name
        for a in s.select('a[download]'):
            ref=a.get('href','')
            if not ref or ref.startswith('https://'):continue
            assert len(z.read(ref))>0
            dl+=1
    assert 'GENERAR=False' in z.read('colab/25_validacion_manual.ipynb').decode()
    def bundle(k):return json.loads(z.read('_static/'+k+'.js').decode().strip().split('=',1)[1][:-1])
    assert len(bundle('study')['search'])==75
    assert [int(r['max_new_tokens']) for r in bundle('study')['v3_budget']]==[1024,2048,4096]
    assert b'id="v3budget"' in z.read('e1-65.html')
    v=bundle('inferencedata')
    assert [len(v[k]) for k in ('power','references','rubric','controls','products','pages')]==[62,23,12,10,6,6]
    for r in v['references']:
        if r['Ficha']:
            page='e1-14.html' if int(r['Ficha'])<=38 else 'e1-33.html'
            assert ('id="ref-'+r['Ficha']+'"') in z.read(page).decode()
    for rec in z.read('protocol/inference/checksums.sha256').decode().splitlines():
        digest,src=rec.split('  ')
        assert hashlib.sha256(z.read(src)).hexdigest()==digest,src
    print(len(names),'zip entries,',len(pages),'pages,',dl,'direct downloads,',len(v['power']),'scenarios')
    print(hashlib.sha256(archive.read_bytes()).hexdigest())

