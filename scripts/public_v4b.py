"""Public supplement. Only new aggregate chapters and their own static diagrams."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from html import escape
from markdown_it import MarkdownIt
import re
b=Path(__file__).resolve().parents[1]/'jbook'
md=MarkdownIt().enable('table')
parts=[]
assets=set()
for i in range(69,82):
    text=(b/f'e1-{i}.md').read_text()
    title=text.splitlines()[0][2:]
    img=re.search(r'figures/(?:v31|v4b)_\d\d.svg',text)[0]
    assets.add(img)
    text=re.sub(r'```\{figure\}.*?```','!['+title+']('+img+')',text,flags=re.S)
    text=re.sub(r'\$\$\n(.*?)\n\$\$',r'**\1**',text).replace('\\times','×').replace('\\Delta','Δ').replace('\\quad','  ').replace('\\geq','≥').replace('\\%','%')
    for key in ['tr','si','capital','1']:
        text=text.replace('\\mathrm{'+key+'}',key).replace('\\mathbf{'+key+'}',key)
    parts.append(f'<section id="p{i}">'+md.render(text)+'</section>')
nav=''.join(f'<a href="#p{i}">{i}</a> ' for i in range(69,82))
html="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bitcoin · Evidencia financiera</title><style>body{font:18px/1.6 system-ui;color:#15334b;max-width:820px;margin:auto;padding:3vw}nav{background:white;position:sticky;top:0;padding:1rem 0}a{color:#06766c;margin-right:8px}section{scroll-margin-top:90px;padding:24px 0;border-top:2px solid #15776e}img,table{width:100%}th,td{text-align:left;border-bottom:1px solid #cdd;padding:6px}th{background:#edf6f6}h1{line-height:1.2}</style><body><header>BITCOIN / V3.1 Y V4-B · CAPÍTULOS 69–81</header><nav>"""+nav+'</nav>'+''.join(parts)+'</body></html>'
with ZipFile(b/'Resultados_V31_V4B.zip','w',ZIP_DEFLATED) as z:
    z.writestr('index.html',html)
    for img in sorted(assets):
        data=(b/img).read_bytes()
        assert b'<script' not in data
        z.writestr(img,data)
