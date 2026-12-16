"""Render a private form from reviewed, aligned Spanish lines."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
def render(d,es,title,out):
    assert len(es)==len(d['sentences']) and all(s.strip() for s in es)
    for n,s in [('regular',''),('bold','-Bold')]:fm.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+s+'.ttf'))
    c=Canvas(str(out),pagesize=(700,950));c.setTitle(d['id']+' | Bitcoin')
    def line(x,y,s,size=10,font='regular',col='#17324d'):
        c.setFillColor(col);c.setFont(font,size);c.drawString(x,y,s)
    def page():
        line(30,910,d['id']+'     /     '+d['day'],15,'bold')
        line(30,26,'M  Mercado    C  Contraparte    L  Liquidez    R  Regulación    U  Incertidumbre económica',9)
        line(642,26,str(c.getPageNumber()))
        line(30,46,'−1  Evidencia insuficiente      0  Estabilidad documentada      1  Bajo      2  Moderado      3  Alto',10,'bold')
        line(30,882,'EN    /    Original',11,'bold','#00675e');line(360,882,'ES    /    Traducción de apoyo',11,'bold','#00675e')
        return 855
    y=page()
    for (id,en),sp in zip([('T000',d['title']),*d['sentences'].items()],[title,*es]):
        cols=[simpleSplit(s,'regular',10,307) for s in [en,sp]]
        h=14*max(map(len,cols))+30
        if y-h<56:c.showPage();y=page()
        assert y-h>=56
        line(30,y,id,9,'bold','#00675e')
        for j,ls in enumerate(cols):
            for k,s in enumerate(ls):line(30+330*j,y-16-14*k,s)
        y-=h
    c.save()
