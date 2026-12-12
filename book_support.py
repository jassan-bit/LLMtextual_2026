"""Render offline mathematics, cross-references and teaching material."""
import csv
import json
import re
import html
from html import escape
from urllib.parse import urlsplit
from xml.etree import ElementTree
from latex2mathml.converter import convert


def enrich(root, data):
    folder = root / 'protocol'
    def rows(name):
        with (folder/name).open(encoding='utf8', newline='') as f:
            return list(csv.DictReader(f))
    refs = rows('literatura.csv')
    cases = rows('casos_sinteticos.csv')
    assert [int(r['id']) for r in refs] == list(range(1,39))
    assert len(set(r['Título'] for r in refs)) == 38
    assert all(urlsplit(r['URL']).scheme == 'https' for r in refs)
    assert len(cases) == len({c['id'] for c in cases}) == 26
    assert all(c['evidencia'] in c['texto'] for c in cases)
    assert all({r['grado'] for r in cases if r['señal']==d}==set('0123')|{'NE'} for d in 'MCLRU')
    data.update(cases=cases, refs=refs, instruction=(folder/'prompt_v2.txt').read_text(encoding='utf8'),
                source=json.loads((folder/'demo.document.json').read_text(encoding='utf8')),
                response=json.loads((folder/'demo.response.json').read_text(encoding='utf8')))


def mathml(m):
    tag = m[1]
    display = tag == "div"
    tex = html.unescape(m[2]).strip()[2:-2].strip()
    tex = tex.replace(r"\begin{split}","").replace(r"\end{split}","").strip()
    tex = tex.replace(r"\sqrt2",r"\sqrt{2}").replace(r"\mathbf1",r"\mathbf{1}")
    tex = tex.replace(r"\mathbb R",r"\mathbb{R}").replace(r"\mathcal F",r"\mathcal{F}")
    tex = tex.replace(r"\mathcal L",r"\mathcal{L}").replace(r"\mathcal A",r"\mathcal{A}")
    code = convert(tex, display="block" if display else "inline")
    ElementTree.fromstring(code)
    assert '\\' not in code, (tex,code)
    return f'<{tag} class="equation">{code}</{tag}>'


def bib(rows):
    out = ['<label class="filter">Filtrar por autor, tema o método <input id="keyword" type="search" placeholder="Ej. incertidumbre"></label><p id="count" aria-live="polite"></p>']
    for r in rows:
        link=escape(r['URL'])
        doi=escape(r['DOI'])
        line = 'DOI '+doi if doi else 'Registro bibliográfico'
        detail=''.join(f'<dt>{escape(k)}</dt><dd>{escape(v)}</dd>' for k,v in list(r.items())[7:])
        out.append(f'''<section class="bib" id="ref-{r["id"]}">
<p class="refno">[{r["id"]}] &nbsp; {escape(r["Autor"])} · {r["Año"]}</p>
<h3><a href="{link}">{escape(r['Título'])}</a></h3>
<div class="journal">{escape(r['Publicación'])} · {line}</div>
<details><summary>Ver ficha de lectura</summary><dl>{detail}</dl></details></section>''')
    return '<div id="literature">' + ''.join(out) + '</div>'


def portable(source,data):
    source = re.sub(r'<(div|span) class="math notranslate nohighlight">(.*?)</\1>',mathml,source,flags=re.S)
    if 'id="literature"' in source:
        source = source.replace('<div id="literature"></div>',bib(data['refs']))
    if 'id="lit-extra"' in source:
        source=source.replace('<div id="lit-extra"></div>',bib(data["more"]))
    return source


def verify(out,pages,files):
    docs = {(p+'.html'):(out/(p+'.html')).read_text(encoding='utf8') for p in pages}
    total=0
    refs=set()
    maths=0
    for name,source in docs.items():
        assert 'math notranslate' not in source and not re.search(r'\[\[\d',source)
        maths+=source.count('<math ')
        for link in re.findall(r'(?:src|href)="([^"]+)"',source):
            url=urlsplit(html.unescape(link))
            if url.scheme=='https':
                assert url.netloc and ' ' not in link,link
                continue
            key=url.path or name
            assert key in files and (out/key).is_file(), (name,link)
            if url.fragment:
                assert 'id="'+url.fragment+'"' in docs[key],(name,link)
                if url.fragment.startswith("ref-"):
                    refs.add(int(url.fragment[4:]))
            total+=1
    assert refs==set(range(1,65)),refs
    assert maths>100, maths
    print(total, "local links and resources checked,", maths, "MathML expressions,",len(refs),"references")

