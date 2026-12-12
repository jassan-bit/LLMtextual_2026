"""Editable vector artwork for the BTC teaching chapters. No drawing dependencies."""
from html import escape
from pathlib import Path
from xml.etree import ElementTree

folder = Path(__file__).resolve().parent/'jbook/figures'
folder.mkdir(exist_ok=True)
ink, green, gray = '#103c62', '#096857', '#425e74'
blue, mint, pale = '#eaf2fb', '#dcf4ea', '#f3f6f8'


def label(x,y,t,size=19,col=ink,bold=False,side='middle'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{600 if bold else 400}" fill="{col}" text-anchor="{side}">{escape(t)}</text>')


def start(title,h):
    global parts
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 {h}" width="920" height="{h}" font-family="Arial, sans-serif"><title>{escape(title)}</title><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0 0L7 3L0 6Z" fill="#426e85"/></marker></defs><rect width="920" height="{h}" rx="16" fill="white"/>']
    label(28,39,title,23,ink,True,'start')


def rect(x,y,w,h,c):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{c}"/>')


def box(x,y,w,t,sub='',c=blue,h=76):
    rect(x,y,w,h,c)
    label(x+w/2,y+h/2+(-5 if sub else 7),t,19,green if c==mint else ink,True)
    if sub:
        label(x+w/2,y+h/2+20,sub,17,gray)


def arrow(*xy):
    coords = ' '.join(str(x) for x in xy)
    parts.append(f'<polyline points="{coords}" stroke="#426e85" fill="none" stroke-linejoin="round" stroke-width="2" marker-end="url(#arrow)"/>')


def end(name):
    s='\n'.join(parts)+'</svg>\n'
    ElementTree.fromstring(s)
    (folder/(name+'.svg')).write_text(s,encoding='utf8')


def row(y,entries):
    count=len(entries)
    w=(864-(count-1)*38)/count
    for i,(t,s) in enumerate(entries):
        x=28+i*(w+38)
        box(x,y,w,t,s,mint if i==count-1 else blue)
        if i:
            arrow(x-36,y+38,x-4,y+38)


start('Tres decisiones y una reserva independiente',302)
row(72,[('E1 · Medir','3 LLM de referencia'),('E2 · Seleccionar','10 candidatos nuevos'),('E3 · Confirmar','Base + verificador')])
for x,s in [(159,'Corpus + rúbrica + S'),(460,'Validación cerrada'),(761,'Prueba por familias')]:
    arrow(x,150,x,181)
    label(x,210,s,18,ink,True)
rect(28,235,864,48,mint)
label(460,266,'Protocolo común   ·   mismos documentos, trazabilidad, costo e incertidumbre',18,green)
end('etapas')

start('Del documento a la distribución del siguiente token',320)
row(72,[('Prefijo','instrucción + BTC'),('Representación','n × d'),('Bloques causales','n × d → n × d'),('Vocabulario','m probabilidades')])
arrow(795,149,795,194,520,194)
box(294,161,223,'Elegir token','máximo o muestra',mint,68)
arrow(291,195,121,195,121,150)
label(184,220,'añadir al prefijo',16,gray)
rect(28,248,864,48,pale)
label(460,279,'EOS o límite de salida   →   analizar JSON   →   cotejar oraciones y revisar evidencia',18,ink)
end('f1')

start('Segmentación de una oración financiera',300)
label(32,93,'S001',18,green,True,'start')
rect(175,61,714,50,pale)
label(532,94,'BTC fell.',23,ink,True)
for i,(token,span,idx) in enumerate([('BTC','[0, 3)',7),('␣fell','[3, 8)',4),('.','[8, 9)',9)]):
    x=175+i*246
    arrow(x+111,112,x+111,137)
    box(x,140,222,token.replace('␣','␣'),span,blue)
    label(x+111,257,'ID  '+str(idx),21,green,True)
label(32,183,'Tramo',18,gray,True,'start')
label(32,257,'Índice',18,gray,True,'start')
end('f2')

start('Embeddings por selección de filas',313)
label(110,86,'Secuencia',18,gray,True)
label(438,86,'E   ·   10 × 2',18,gray,True)
label(772,86,'X   ·   2 × 2',18,gray,True)
for i,(name,idx,v) in enumerate([('BTC',7,'1       0'),('fell',4,'1       1')]):
    y=108+i*91
    box(28,y,166,name,'ID '+str(idx),blue)
    arrow(198,y+38,276,y+38)
    box(280,y,318,'Fila '+str(idx)+'     ·     ( '+v+' )','dos coordenadas',pale)
    arrow(602,y+38,661,y+38)
    box(664,y,228,'[  '+v+'  ]','posición '+str(i+1),mint)
end('f3')

start('Autoatención causal   ·   Q = K = V = X',363)
for j,(name,vals) in enumerate([('Logits Z',('0,707','−∞','0,707','1,414')),('Softmax por fila',('1','0','0,330','0,670')),('Resultado AV',('1','0','1','0,670'))]):
    x=43+j*312
    label(x+105,94,name,20,ink,True)
    for i,v in enumerate(vals):
        xx=x+i%2*108
        yy=116+i//2*65
        rect(xx,yy,103,60,('#e7edf2' if i==1 else blue) if j==0 else (['#a0decc',pale,'#e0f3ef','#bde9dd'][i] if j==1 else mint))
        label(xx+52,yy+37,v,20,green if j else ink,True)
    if j<2: arrow(x+222,177,x+295,177)
label(460,278,'Fila 1   ·   «BTC» solo puede usar su propio valor.',18,gray)
label(460,315,'Fila 2   ·   «fell» combina 0,330 × (1, 0) + 0,670 × (1, 1) = (1, 0,670).',18,green,True)
end('f4')

start('Dos cabezas de una coordenada cada una',304)
box(28,122,140,'Estado X','2 × 2')
for y,j,desc,result in [(67,1,'(1, 0)ᵀ','[1, 1]ᵀ'),(197,2,'(0, 1)ᵀ','[0, 0,731]ᵀ')]:
    arrow(168,160,195,160,195,y+38,219,y+38)
    box(222,y,178,'Cabeza '+str(j),desc,pale)
    arrow(401,y+38,435,y+38)
    box(438,y,179,result,'2 × 1',blue)
    arrow(620,y+38,650,y+38,650,160,681,160)
box(684,122,208,'Concatenar · Wₒ','2 × 2 → 2 × 2',mint)
end('f5')

start('Bloque Transformer causal   ·   variante pre-norm',407)
for y,t,f,update,out in [(79,'X','Norma 1','Atención causal','H'),(262,'H','Norma 2','Feed-forward','Y')]:
    for x,w,txt,sub,c in [(28,94,t,'n × d',blue),(180,152,f,'por fila',pale),(387,214,update,'n × d',blue),(657,77,'+','',mint),(795,97,out,'n × d',mint)]:
        box(x,y,w,txt,sub,c)
    for a,b in [(122,178),(332,385),(601,655),(734,793)]:
        arrow(a,y+38,b,y+38)
    arrow(149,y+38,149,y+107,695,y+107,695,y+79)
    label(413,y+130,'Conexión residual',16,gray)
arrow(844,158,844,228,75,228,75,258)
end('f6')

start('Generación de tres símbolos bajo la regla de la cadena',331)
for i,(prefix,pred,prob) in enumerate([('Noticia de BTC','M','0,8'),('Noticia + M','2','0,5'),('Noticia + M + 2','EOS','0,9')]):
    x=28+301*i
    box(x,70,262,prefix,'prefijo del paso '+str(i+1),pale)
    arrow(x+131,147,x+131,179)
    box(x,182,262,pred,'probabilidad '+prob,mint)
    if i<2: arrow(x+264,220,x+281,220,x+281,108,x+299,108)
label(460,302,'Probabilidad de esta secuencia   ·   0,8 × 0,5 × 0,9 = 0,36',20,ink,True)
end('f7')

start('De la versión fechada al vector de riesgo de Bitcoin',642)
entries=[('Noticia BTC','fuente y versión UTC'),('Validar y preparar','texto + IDs de oración'),('Tokenizar','n identificadores'),('Embeddings','matriz n × d'),('Bloques Transformer','estados n × d'),('Interpretar contexto','negación y modalidad'),('Entidades y eventos','actor, obligación y fase'),('Evidencia literal','oraciones y fragmentos'),('Graduar severidad','un juicio por dimensión'),('Validar respuesta','JSON, citas y revisión'),('Vector financiero','M, C, L, R, U')]
for i,(t,s) in enumerate(entries):
    j=i//3
    k=i%3 if j%2==0 else 2-i%3
    x=28+303*k
    y=74+134*j
    if i:
        if i%3==0: arrow(x+128,y-49,x+128,y-4)
        elif j%2: arrow(x+300,y+42,x+262,y+42)
        else: arrow(x-43,y+42,x-3,y+42)
    box(x,y,258,str(i+1)+' · '+t,s,blue if i<6 else mint,84)
label(157,533,'Ejemplo sintético',18,gray)
label(157,563,'(2, NE, 3, NE, NE)',22,green,True)
arrow(327,518,286,518)
label(460,617,'La salida conserva los episodios y las oraciones que respaldan cada grado.',18,ink)
end('f8')

