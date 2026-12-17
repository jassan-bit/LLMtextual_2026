from .adjudicate import *
def report(target):
 c=canvas.Canvas(str(target),pagesize=(595,842));c.setTitle('D1-R1 | Cierre de la referencia humana')
 def text(x,y,s,sz=10,color='#18344c'):
  c.setFont('DV',sz);c.setFillColor(color);c.drawString(x,y,s)
 for i,page in enumerate(Path('phase3/cierre.md').read_text().split('---\n',2)[-1].split('\\newpage'),1):
  text(36,796,'LLM TEXTUAL 2026    /    D1-R1-ADJ-v1                                          17 DIC 2026',10,'#07796e')
  text(36,750,['Referencia humana adjudicada','Decisión experimental'][i-1],22)
  y=708
  for l in page.strip().splitlines():
   if not l or l.startswith('|---'):continue
   if l.startswith('##'):
    text(36,y,l[3:],14,'#07796e');y-=27
   elif l.startswith('|'):
    c.setFillColor('#e7f4f1' if l.startswith(('|Dim','|Tot')) else '#f3f7fb');c.rect(36,y-6,523,21,fill=1,stroke=0)
    for x,val in zip([42,170,218,260,301,340,380,462],l.strip('|').split('|')):text(x,y,val,9)
    y-=23 if not l.startswith('|Total') else 37
   else:
    if l.startswith('[Plan'):
     for name,url in re.findall(r'\[([^\]]+)\]\(([^)]+)\)',l):
      text(36,y,name,10,'#07796e');c.linkURL(url,(36,y-3,230,y+12));y-=18
     continue
    l=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',l).replace('**','')
    for line in simpleSplit(l,'DV',10,520):text(36,y,line);y-=14
    y-=12
  print(i,y);assert y>40
  text(36,28,'FASE 3     /     CIERRE                                                                                                      '+str(i),8);c.showPage()
 c.save()
if __name__=='__main__':report(Path('phase3/Cierre_D1_R1.pdf'))

