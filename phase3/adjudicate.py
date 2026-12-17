"""Private, fixed queue. Never infer a human grade."""
from .verify import *
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
import io
from matplotlib import font_manager
pdfmetrics.registerFont(TTFont('DV',font_manager.findfont('DejaVu Sans')))
Q=recover(key,P/'queue.enc')
assert Q['lock']==digest(O/'PRE.sha256')
cases=Q['cases']
def progress():
 prev=''
 records=sorted(P.glob('decision-*.enc'))
 for j,p in enumerate(records):
  r=recover(key,p);assert r['previous']==prev and r['code']==cases[j]['code'];prev=digest(p)
 return len(records),prev
def register(message):
 n,prev=progress();r=cases[n];d=load()[2][r['uid']]
 lines=[x.strip() for x in message.splitlines() if x.strip()]
 assert len(lines)==6 and lines[0]==r['code']+' - '+d['day']
 data={}
 for name,line in zip(['Dimensión','Calificación definitiva','Segmentos','Justificación definitiva','Motivo de la discrepancia'],lines[1:]):
  a,sep,b=line.partition('=');assert a.strip()==name and sep and b.strip();data[name]=b.strip()
 assert data['Dimensión']==r['dim'] and data['Calificación definitiva'] in ['NE','0','1','2','3']
 s=data['Segmentos'];ids=[] if s=='S___' else [x.strip() for x in s.split(',')]
 assert (not ids)==(data['Calificación definitiva']=='NE') and len(ids)==len(set(ids)) and set(ids)<=set(d['sentences'])
 assert all(x=='segment' for x in quotes(data['Justificación definitiva'],d['sentences']))
 protect(P/f'decision-{n+1:03}.enc',dict(code=r['code'],original=message,data=data,previous=prev,utc=datetime.now(timezone.utc).isoformat()))
 assert progress()[0]==n+1
def packet(out):
 A,B,D,_=load();n,_=progress();out.mkdir(exist_ok=True,parents=True)
 zpath=out/f'ADJ-{n+1:03}_{min(n+5,len(cases)):03}.zip'
 allpdf=fitz.open();toc=[]
 with zipfile.ZipFile(zpath,'w',8) as z:
  for r in cases[n:n+5]:
   u=r['uid'];d=D[u];dim=r['dim'];code=r['code'];day=d['day'];bio=io.BytesIO()
   c=canvas.Canvas(bio,pagesize=(595,842));c.setTitle(code)
   def page():
    c.setFillColorRGB(.08,.21,.32);c.rect(0,747,595,95,fill=1,stroke=0);c.setFillColorRGB(1,1,1)
    c.setFont('DV',11);c.drawString(36,809,'D1-R1     /     REVISIÓN HUMANA                                 '+day)
    c.setFont('DV',18);c.drawString(36,770,code+'     ·     Dimensión '+dim)
    c.setFont('DV',9);c.setFillColorRGB(.2,.33,.45);c.drawString(36,24,'Uso privado     /     Identificadores cruzados ocultos     /     Anexo bilingüe a continuación')
    return 717
   y=page()
   def write(s,size=10):
    nonlocal y
    for line in simpleSplit(s,'DV',size,518):
     if y<56:c.showPage();y=page()
     c.setFont('DV',size);c.setFillColorRGB(.09,.23,.32);c.drawString(36,y,line);y-=size*1.38
    y-=7
   write(d['title'],12)
   for j,rec in enumerate(([A[u],B[u]][::(-1 if r['flip'] else 1)]),1):
    g,ids,reason=rec['answer'][dim]
    reason=rec.get('raw',{}).get(dim,reason)
    write('Alternativa %d     /     %s     /     %s'%(j,'NE' if g==-1 else g,', '.join(ids) or 'S___'),12)
    write(re.sub(r'D1-(?:B-)?\d{3}','[ref.]',reason))
    for x in ids:write(x+'    '+d['sentences'][x],9)
   if y<195:c.showPage();y=page()
   for l in [code+' - '+day,'Dimensión = '+dim,'Calificación definitiva = ___','Segmentos = ___','Justificación definitiva = ___','Motivo de la discrepancia = ___']:write(l)
   c.save()
   pdf=fitz.open(stream=bio.getvalue(),filetype='pdf')
   src=fitz.open(stream=base64.b64decode(recover(key,v/(d['id']+'.enc'))),filetype='pdf')
   for p in src:
    rects=p.search_for(d['id']);assert rects
    for rect in rects:p.add_redact_annot(rect,fill=(1,1,1))
    p.apply_redactions(graphics=0);p.insert_text((25,34),code,fontsize=12)
   pdf.insert_pdf(src);pdf.set_metadata({'title':code})
   t=' '.join(p.get_text() for p in pdf)
   assert not re.search(r'D1-(?:B-)?\d{3}',t) and set(d['sentences'])<=set(re.findall(r'S\d{3}',t))
   z.writestr(code+'.pdf',pdf.tobytes(garbage=4,deflate=True))
   toc.append([1,code+'   '+dim+'   '+day,len(allpdf)+1]);print(code,day,dim,len(allpdf)+1,len(allpdf)+len(pdf))
   allpdf.insert_pdf(pdf)
 allpdf.set_toc(toc);allpdf.save(zpath.with_suffix('.pdf'),garbage=4,deflate=True)
 with zipfile.ZipFile(zpath) as z:assert not z.testzip() and sum(len(fitz.open(stream=z.read(x),filetype='pdf')) for x in z.namelist())==len(allpdf)
if __name__=='__main__':packet(P/'delivery')

