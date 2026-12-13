"""Paired technical counts from the six derived rows. No original text or model calls."""
from html import escape
from pathlib import Path
from .common import ROOT, read
from .colab_report import RUN, SCOPE, ARMS

def render():
    table=read(RUN/'summary.csv').set_index(['model','arm'],verify_integrity=True)
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="465" viewBox="0 0 1040 465" role="img" aria-labelledby="title desc">',
         '<title id="title">Validación de formato por modelo y condición</title>',
         '<desc id="desc">La condición compacta facilitó la lectura de JSON. Una de las 174 ventanas cumplió el esquema y ningún boletín tuvo todas sus ventanas válidas.</desc>',
         '<rect width="1040" height="465" fill="#ffffff"/>']
    def text(x,y,s,size=16,weight=400,color='#18374c',anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')
    text(24,37,'Validez del formato por modelo',25,700)
    text(24,65,'Cada fila reúne las mismas 29 ventanas de 17 boletines. Las barras muestran conteos de ventanas.',16)
    for x,label in [(24,'Modelo'),(179,'Instrucción'),(315,'JSON legible'),(575,'Esquema válido'),(823,'Límite de salida')]:
        text(x,104,label,16,700)
    for i,m in enumerate(SCOPE):
        top=122+93*i
        svg.append(f'<rect x="14" y="{top}" width="1010" height="85" rx="6" fill="{("#f1f6f9" if i%2==0 else "#f7f9fa")}"/>')
        text(24,top+37,('Qwen 2.5','Llama 3.2','Gemma 2')[i],18,700)
        text(24,top+60,('1.5B Instruct','1B Instruct','2B IT')[i],14,400,'#486678')
        for j,a in enumerate(ARMS):
            r=table.loc[(m,a)]
            y=top+27+39*j
            text(179,y,('Original','Compacta')[j])
            for x,k,c,width in [(315,'syntax','#2d7094',184),(575,'schema','#117466',168),(823,'cap','#a44f2c',147)]:
                count=int(r[k])
                svg.append(f'<rect x="{x}" y="{y-12}" width="{width}" height="12" rx="2" fill="#dde6eb"/>')
                if count:
                    svg.append(f'<rect x="{x}" y="{y-12}" width="{count*width/29:.3f}" height="12" rx="2" fill="{c}"/>')
                text(x+width+12,y,str(count),16,700,c)
    text(24,428,'Ninguna condición produjo un boletín completo con las cinco dimensiones válidas.',17,700)
    text(24,450,'El límite de 1.024 tokens se cuenta por separado. Puede coincidir con un fallo de formato.',15)
    svg.append('</svg>')
    out=ROOT/'jbook/figures/validacion_a100.svg'
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text('\n'.join(svg)+'\n',encoding='utf8')

if __name__=='__main__':
    render()
