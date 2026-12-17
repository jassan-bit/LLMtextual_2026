"""Build the Spanish decision report and attach ten vector plots."""
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from matplotlib.font_manager import findfont,FontProperties
from pathlib import Path
import fitz,io
for key,weight in [('D','normal'),('B','bold')]:pm.registerFont(TTFont(key,findfont(FontProperties(family='DejaVu Sans',weight=weight))))
src=Path('phase3d/Informe.md').read_text()
out=io.BytesIO();c=canvas.Canvas(out,pagesize=(595,842))
def label(x,y,s,sz=10,f='D',color='#1b344b'):
 c.setFillColor(color);c.setFont(f,sz);c.drawString(x,y,s)
def header(i,title):
 label(40,802,'LLM TEXTUAL    /    FASE 3D                                       17 DIC 2026     •     DISEÑO EXPERIMENTAL',9,'B','#21756E')
 label(40,760,title,21,'B')
 label(40,24,'Jassan A. Arteta    /    Bitcoin    •    Referencia D1-R1-ADJ-v1',8)
 label(522,24,'%02d / 12'%i,9,'B')
for i,page in enumerate(src.split('\n# '),1):
 title,*lines=page.strip().splitlines()
 header(i,title.lstrip('# '))
 for size in [10.5,10.2,10,9.8,9.6,9.4,9.2,9]:
  chunks=[simpleSplit(s,'D',size,514) if not s.startswith(('|','#')) else [s] for s in lines]
  if sum(31 if s.startswith('#') else 19 if s.startswith('|') else len(a)*size*1.37+9 for s,a in zip(lines,chunks))<681:break
 y=735;t=0
 for s,a in zip(lines,chunks):
  if s.startswith('#'):
   label(40,y-12,s.strip('# '),12,'B','#17675F');y-=31;t=0
  elif s.startswith('|'):
   vals=s.strip('|').split('|');c.setFillColor('#204561' if not t else '#e5f0f3' if t%2 else '#f2f7f8');c.rect(40,y-14,515,19,fill=1,stroke=0)
   for j,v in enumerate(vals):
    width=404/(len(vals)-1) if j else 111
    x=44 if j==0 else 155+(j-1)*width;f='D' if t else 'B'
    label(x,y-8,v,min(9,(width-7)/pm.stringWidth(v,f,1)),f,'#18374e' if t else '#ffffff')
   y-=19;t+=1
   if t==sum(q.startswith('|') for q in lines):y-=9
  else:
   for v in a:label(40,y-6,v,size);y-=size*1.37
   y-=9
 print(i,size,y);assert y>35
 c.showPage()
for j,h in enumerate(['Referencia observada','Soporte bajo muestreo aleatorio','Potencia y estabilidad del criterio','Precisión y recursos','Admisión y diseño propuesto']):
 header(j+8,h)
 for k in range(2):label(43,720-k*341,'FIGURA %02d'%(2*j+k+1),9,'B','#21756E')
 c.showPage()
c.save();pdf=fitz.open(stream=out.getvalue(),filetype='pdf')
for j in range(10):
 y=130+j%2*341
 with fitz.open('results/phase3d/figures/F%02d.pdf'%(j+1)) as p:pdf[7+j//2].show_pdf_page(fitz.Rect(40,y,555,y+289),p,0)
pdf.set_metadata({'title':'Fase 3D | Ampliación del corpus y potencia estadística'})
pdf.save('phase3d/Informe_Fase_3D.pdf',garbage=4,deflate=True)
