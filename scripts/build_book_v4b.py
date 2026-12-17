"""Build the portable book with the public, historical resources and no individual grades.

Usage: python scripts/build_book_v4b.py --previous /tmp/prior.zip
Requires the previous portable edition identified by SHA-256 below.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
from collections import Counter
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit,unquote
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from bs4 import BeautifulSoup
from latex2mathml.converter import convert
import yaml

ROOT=Path(__file__).resolve().parents[1]
BOOK=ROOT/'jbook'
PREVIOUS='b4715ce4a638104f375b2b08bceb3288e4c5d0694f8e79d7a995d028eaf4be75'
BUNDLE=BOOK/'Jupyter_Book_Bitcoin.zip'
STATIC=('edadata','inferencedata','pilotdata','route63data','study')
RESTRICTED={'eda/annotation_form.csv','route63/episodes.csv','pilot/data/requests.jsonl',
            'pilot/data/documents.csv','pilot/annotation/reader_A.csv','pilot/annotation/reader_B.csv',
            'pilot/annotation/consensus.csv','pilot/annotation/lectura.html'}

def check(ok,why):
    if not ok:
        raise ValueError(why)


def normalize_html(data,files,key,prev):
    page=BeautifulSoup(data,'html.parser')
    if key in ('e1-14','e1-33'):
        target=page.select_one('#literature, #lit-extra')
        preserved=BeautifulSoup(prev.read(key+'.html').decode(),'html.parser').select_one('#literature')
        check(len(preserved.select('.bib'))==(38 if key=='e1-14' else 26),'Reference count')
        target.replace_with(preserved)
    for tag in page.select('span.math, div.math'):
        block=tag.name=='div'
        value=tag.get_text().strip()
        if not value.startswith((r'\[',r'\(')):continue
        formula=convert(value[2:-2].strip(),display='block' if block else 'inline')
        tag.clear()
        tag.append(BeautifulSoup(formula,'html.parser'))
    for node in page.select('[href],[src]'):
        attr='href' if node.has_attr('href') else 'src'
        site='https://github.com/jassan-bit/LLMtextual_2026/blob/main/'
        if node[attr]==site+'jbook/e1-69.md':
            node[attr]='e1-69.html'
        if node[attr].startswith(site+'results/diagnostics/v31/') and node[attr].endswith('.csv'):
            node[attr]='v31/'+node[attr].rsplit('/',1)[1]
        p=urlsplit(node[attr])
        if p.scheme or not p.path:continue
        name=unquote(p.path)
        if name in RESTRICTED:
            if name=='pilot/annotation/lectura.html':
                node.parent.replace_with('La lectura se realiza en un entorno privado. La edición portátil excluye los formularios individuales.')
            else:
                node.replace_with('Material de revisión privada' if 'annotation' in name else 'Registro de acceso restringido')
        elif not name.endswith('.html'):
            files.add(name)
    return page


def verify(data,n):
    pages={k:BeautifulSoup(v.decode('utf-8'),'html.parser') for k,v in data.items()
           if k.endswith('.html') and '/' not in k}
    check(len(pages)==n+8,'Unexpected page count')
    ids={k:{t.get('id') for t in p.select('[id]')} for k,p in pages.items()}
    links=0
    missing=set()
    for k,page in pages.items():
        check(len(page.select('a[aria-current="page"]'))==1,'Navigation '+k)
        check(len(page.select('nav a[href$=".html"]'))>=n,'Chapter links '+k)
        if k.startswith('e1-') and 69<=int(k[3:5])<=77:
            check(page.select_one('article math') and page.select_one('article table')
                  and page.select_one('article figure img'), 'Chapter assets '+k)
        for node in page.select('[href],[src]'):
            url=node.get('href',node.get('src',''))
            p=urlsplit(url)
            if p.scheme or p.netloc:continue
            dest=unquote(p.path) or k
            if dest not in data or (p.fragment and dest in ids and unquote(p.fragment) not in ids[dest]):
                missing.add((k,url))
            links+=1
    check(not missing,sorted(missing)[:12])
    check(not RESTRICTED.intersection(data),'Private material must not be bundled')
    check(not any('evidencia_privada' in k or 'validation_17' in k or 'sealed/' in k for k in data),'Private path')
    for k,b in data.items():
        check(not re.search(rb'github_pat_[A-Za-z0-9_]{30,}|gh[pousr]_[A-Za-z0-9_]{30,}|hf_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----',b),k)
    return dict(chapters=n,html=len(pages),links=links,missing=len(missing),members=len(data))


def build(previous,dest=BUNDLE):
    check(hashlib.sha256(previous.read_bytes()).hexdigest() in (PREVIOUS,'cc83da713a2c38a0fc4d4c25be0066049d5a5b37fb5bfd8677feeaefd66c7c74','f0bd7664714f0eab27bb60b7cd0d642291e8f7cef4c7d29fff5c46ec0fe7fe8b','bd783837a6342909177f20e5abaae0f5d61b69d682f0616c10d3c85aa3abb847','a9014951e780126c37496b39159950d68fda1b6a02c70f9e650431184ac104f5','808d49dcc809bb756404b2884b307bd921aeb210858c59873584a0363c2a4e0a','42350e416183e801ce33dcd37c57272e232cb3a9a315977e12618d76ae3389c5'),'Unexpected base edition')
    toc=yaml.safe_load((BOOK/'_toc.yml').read_text())
    pages=[toc['root']]+[f['file'] for p in toc['parts'] for f in p['chapters']]
    n=len(pages)-8
    check(pages[8:]==['e1-%02d'%i for i in range(1,n+1)],'Discontinuous chapter numbering')
    result={}
    with TemporaryDirectory() as tmp, ZipFile(previous) as prev:
        subprocess.run(['jupyter-book','build',str(BOOK),
            '--all','--path-output',tmp],cwd=ROOT,check=True,
            env={**os.environ,'SOURCE_DATE_EPOCH':'1797285600','PYTHONHASHSEED':'0'})
        raw=Path(tmp)/'_build/html'
        files={'llm_bitcoin.pdf'}
        search=[]
        for key in pages:
            name=key+'.html'
            page=normalize_html((raw/name).read_text(),files,key,prev)
            text=page.article.get_text(' ',strip=True)
            title=page.article.find('h1').get_text(strip=True).strip('¶')
            search.append([key,title,text])
            result[name]=page.encode('utf-8',formatter='minimal')
        for f in sorted(files):
            check('..' not in f and not f.startswith('/'),f)
            if f=='llm_bitcoin.pdf':
                result[f]=prev.read(f)  # Only the previously published article is distributed with this edition.
            elif f.startswith('_static/') and Path(f).stem in STATIC:
                prefix,body=prev.read(f).decode().split('=',1)
                obj=json.loads(body.strip().rstrip(';'))
                if f.endswith('study.js'):
                    check(obj['source']==json.loads((ROOT/'protocol/demo.document.json').read_text()),'Example')
                    check(obj['response']==json.loads((ROOT/'protocol/demo.response.json').read_text()),'Example')
                    obj['search']=search
                if f.endswith('edadata.js') and 'archive' in obj:
                    tally=Counter((row['particion'],d,row[d]) for row in obj.pop('archive') for d in 'MCLRU')
                    check(sum(tally.values())==180,'Auxiliary decisions')
                    obj['archive_counts']=[dict(stage=s,signal=d,grade=g,n=n)
                                           for (s,d,g),n in sorted(tally.items())]
                if f.endswith('pilotdata.js'):
                    obj['docs']=[{k:x[k] for k in ('version','date','words')} for x in obj['docs']]
                    allowed='version group stage window span model model_id input_tokens output_tokens stop batch batch_sec status fenced run utc elapsed_cost request_hash output_hash'.split()
                    obj['logs']=[{k:x[k] for k in allowed} for x in obj['logs']]
                    check(all(re.fullmatch('[a-f0-9]{64}',x[k]) for x in obj['logs']
                          for k in ('request_hash','output_hash')),'Historical digest')
                result[f]=(prefix+'='+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+';').encode()
            elif (BOOK/f).is_file() and (BOOK/f).resolve()!=dest.resolve() and f!=BUNDLE.name:
                result[f]=(BOOK/f).read_bytes()
            elif f.startswith('_images/') and (raw/f).is_file():
                result[f]=(raw/f).read_bytes()
            elif f.startswith('v31/'):
                result[f]=(ROOT/'results/diagnostics/v31'/Path(f).name).read_bytes()
            else:
                check(f in prev.namelist(),f)
                result[f]=prev.read(f)
        for k in prev.namelist():
            if k.startswith(('pilot/f','eda/f')) and k.endswith(('.pdf','.svg')):
                result[k]=prev.read(k)
        for csv in (ROOT/'results/diagnostics/v31').glob('*.csv'):
            result['v31/'+csv.name]=csv.read_bytes()
    for item in (ROOT/'results/diagnostics/v4b').glob('*.csv'):
        result['v4b/'+item.name]=item.read_bytes()
    check(len(search)==n+8,'Search index')
    print(verify(result,n))
    with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name,body in sorted(result.items()):
            item=ZipInfo(name,(2026,12,14,12,0,0))
            item.external_attr=0o644<<16
            z.writestr(item,body,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(dest) as z:
        check(z.testzip() is None and all(z.read(k)==v for k,v in result.items()),'Bad ZIP')
    print('SHA256',hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--previous',required=True,type=Path)
    p.add_argument('--output',type=Path,default=BUNDLE)
    args=p.parse_args()
    build(args.previous,args.output)
