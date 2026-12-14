"""Vector plates for the journal and Spanish reader, from the same public aggregates.

No inference, individual labels, input documents or credentials. Run as
python -m src.v31_figures after producing the authenticated report.
"""
import csv
from datetime import datetime, timezone
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from .v31_tables import MODELS, ARMS, ROOT, report, performance, get_metric

INK='#173449'
DARK='#0C5061'
TEAL='#00786F'
AMBER='#B65218'
SLATE='#50657A'
PALE='#EAF3F4'
GRID='#D8E3E8'
GREY='#7E95A9'
PURPLE='#6F5396'
NAMES=['Qwen','Llama','Gemma']
ARM_COL=[GREY, PURPLE, AMBER, TEAL]
MODEL_COL=[DARK,AMBER,TEAL]
DATE=datetime(2026,12,14,tzinfo=timezone.utc)
HEAT=LinearSegmentedColormap.from_list('teal_fill',['#F3F7F9','#68BEB0','#00515C'])
plt.rcParams.update({'font.family':['Lato','DejaVu Sans'],'font.size':9,'font.weight':'normal',
    'text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,'axes.edgecolor':GRID,
    'pdf.fonttype':42,'axes.linewidth':.6,'svg.hashsalt':'e1-31-1701','svg.fonttype':'path',
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,
    'xtick.major.size':0,'ytick.major.size':0,'axes.titleweight':'bold','axes.titlesize':10,
    'axes.titlecolor':INK,'axes.titlelocation':'left','axes.axisbelow':True,
    'lines.solid_capstyle':'round','axes.unicode_minus':True})


def plain(height):
    fig=plt.figure(figsize=(6.35,height))
    ax=fig.add_axes([0,0,1,1])
    ax.set(xlim=(0,1),ylim=(0,1))
    ax.axis('off')
    return fig,ax


def box(ax,x,y,w,h,t,u=None,fill=PALE,color=INK,fs=9):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.004,rounding_size=0.013',
                 lw=0,fc=fill))
    ax.text(x+w/2,y+h*(.66 if u else .5),t,weight='bold',ha='center',va='center',color=color,fontsize=fs)
    if u:
        ax.text(x+w/2,y+h*.32,u,ha='center',va='center',color=color,fontsize=fs-.5,linespacing=1.15)


def flow(ax,a,b,col=SLATE):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',color=col,lw=1.05,mutation_scale=9,
                                shrinkA=0,shrinkB=0))


def dual(es):
    return lambda a,b:b if es else a


def pipeline(es):
    t=dual(es)
    fig,ax=plain(2.42)
    for j,(h,v) in enumerate([
        (t('17 newsletters','17 boletines'),t('1,097 sentences','1.097 oraciones')),
        (t('29 fixed windows','29 ventanas fijas'),t('Native templates','Plantillas nativas')),
        (t('Three checkpoints','Tres modelos'),'BF16  ·  A100')]):
        x=.01+j*.345
        box(ax,x,.751,.288,.233,h,v,INK,'white')
        if j<2: flow(ax,(x+.293,.867),(x+.338,.867))
    flow(ax,(.844,.746),(.844,.636))
    box(ax,.58,.39,.408,.23,t('Constrained decoding','Decodificación restringida'),
        t('Sentence IDs  ·  2,048 tokens','ID de oración  ·  2.048 tokens'),TEAL,'white')
    flow(ax,(.574,.505),(.436,.505))
    box(ax,.01,.39,.42,.23,t('87 encrypted records','87 registros cifrados'),
        t('Claim → generate → verify','Reserva → generación → cotejo'),DARK,'white')
    flow(ax,(.22,.384),(.22,.27))
    box(ax,.01,.014,.42,.235,t('Structural assessment','Evaluación estructural'),
        t('Window → document','Ventana → documento'))
    flow(ax,(.435,.13),(.574,.13))
    box(ax,.58,.014,.408,.235,t('85 decisions per model','85 decisiones por modelo'),
        t('A and B scored separately','A y B por separado'))
    return fig


def legend(fig,items,xs,y=.94):
    for x,(label,color) in zip(xs,items):
        fig.text(x,y,'●',fontsize=10,va='center',color=color)
        fig.text(x+.027,y,label,va='center',fontsize=8.8,weight='bold')


def documents(p,es):
    t=dual(es)
    fig,ax=plain(1.94)
    ax.text(.005,.935,t('Condition','Condición'),weight='bold',color=SLATE)
    arms=[t('V1 original','V1 original'),t('V1 compact','V1 compacta'),'V2','V3.1']
    for i,m in enumerate(MODELS):
        x=.2+.27*i
        ax.text(x,.935,NAMES[i],weight='bold',color=DARK)
        for j,v in enumerate(ARMS):
            y=.766-.192*j
            if not i: ax.text(.005,y,arms[j],va='center',weight='bold' if j==3 else 'normal')
            k=p[m,v]['valid_documents']
            for r in range(17):
                ax.add_patch(Rectangle((x+.0118*r,y-.046),.0096,.092,fc=ARM_COL[j] if r<k else GRID))
            ax.text(x+.214,y,f'{k}',ha='left',va='center',weight='bold',color=ARM_COL[j] if k else SLATE)
    ax.text(.005,.004,t('Each bar contains 17 cells. Filled cells count complete newsletters.',
                        'Cada barra contiene 17 celdas. Las celdas en color cuentan boletines completos.'),
            fontsize=8.4,color=SLATE)
    return fig


def truncation(p,es):
    t=dual(es)
    fig,ax=plain(1.68)
    legend(fig,[('V2',AMBER),('V3.1',TEAL)],[.01,.126],.94)
    fig.text(.28,.94,t('Confirmed truncations per 29 windows','Truncamientos confirmados en 29 ventanas'),
             weight='bold',va='center')
    for i,m in enumerate(MODELS):
        y=.747-i*.28
        ax.text(.01,y,NAMES[i],va='center',weight='bold')
        for v,off,c in [('V2',.058,AMBER),('V3.1',-.058,TEAL)]:
            k=p[m,v]['truncated']
            ax.plot([.173,.855],[y+off]*2,color=PALE,lw=7,solid_capstyle='butt')
            if k: ax.plot([.173,.173+.682*k/29],[y+off]*2,color=c,lw=7,solid_capstyle='butt')
            ax.text(.97,y+off,f'{k} / 29',va='center',ha='right',weight='bold',color=c)
    return fig


def tile(ax,arr,scale,labels):
    rgb=HEAT(np.clip(arr/scale,0,1))
    for (i,j),v in np.ndenumerate(arr):
        ax.add_patch(Rectangle((j-.5,i-.5),1,1,fc=rgb[i,j],ec='white',lw=1.3))
        ax.text(j,i,labels[i][j],ha='center',va='center',weight='bold' if v else 'normal',
                color='white' if v/scale>.66 else INK if v else '#698092',fontsize=8.7)
    ax.set(xlim=(-.5,arr.shape[1]-.5),ylim=(arr.shape[0]-.5,-.5))
    ax.tick_params(axis='x',labeltop=True,labelbottom=False,pad=2)


def confusion(x,es):
    t=dual(es)
    fig=plt.figure(figsize=(6.35,3.38))
    for i,m in enumerate(MODELS):
        for j,r in enumerate('AB'):
            a=np.array(get_metric(x['models'][m],'V3.1',r,'all')['matrix'])
            assert a.shape==(5,6) and int(a.sum())==85
            left=.057+i*.339
            bottom=.561-.466*j
            ax=fig.add_axes([left,bottom,.264,.283])
            tile(ax,a,65,a)
            ax.set_xticks(range(6),['NE','0','1','2','3','×'])
            ax.set_yticks(range(5),['NE','0','1','2','3'])
            fig.text(left,bottom+.392,NAMES[i]+'   /   '+t('Reading ','Lectura ')+r,weight='bold',color=DARK,fontsize=9)
    fig.text(.011,.009,t('Rows = reference   ·   Columns = V3.1 output   ·   × = invalid   ·   Counts out of 85',
                        'Filas = referencia   ·   Columnas = salida V3.1   ·   × = inválida   ·   Recuentos sobre 85'),
                        color=SLATE,fontsize=8.6)
    return fig


def dimensions(x,es):
    t=dual(es)
    fig=plt.figure(figsize=(6.35,1.99))
    for j,r in enumerate('AB'):
        a=np.array([[get_metric(x['models'][m],'V3.1',r,d)['details']['hits'] for d in 'MCLRU'] for m in MODELS])
        left=.107+.51*j
        ax=fig.add_axes([left,.17,.36,.55])
        tile(ax,a,17,a)
        ax.set_xticks(range(5),list('MCLRU'))
        ax.set_yticks(range(3),NAMES)
        fig.text(left,.909,t('Reading ','Lectura ')+r,color=DARK,weight='bold',fontsize=10)
    fig.text(.007,.014,t('Exact labels per 17 newsletters. Invalid records contribute zero matches.',
                        'Aciertos en 17 boletines por dimensión. Cada respuesta inválida suma cero aciertos.'),fontsize=8.6,color=SLATE)
    return fig


def tokens(p,es):
    t=dual(es)
    fig,ax=plain(2.54)
    legend(fig,[(t('Input tokens','Tokens de entrada'),DARK),(t('Generated tokens','Tokens de salida'),TEAL)], [.27,.661],.956)
    for i,m in enumerate(MODELS):
        top=.862-.3*i
        ax.text(.004,top-.098,NAMES[i],va='center',weight='bold')
        for j,v in enumerate(ARMS):
            y=top-j*.067
            ax.text(.116,y,['V1 O','V1 C','V2','V3.1'][j],va='center',fontsize=8.25)
            for k,field in enumerate(('input_tokens','output_tokens')):
                n=p[m,v][field]
                x=.202+.402*k
                color=[DARK,TEAL][k]
                ax.add_patch(Rectangle((x,y-.019),n/80000*.26,.038,fc=color))
                ax.text(x+.351,y,format(n,',').replace(',','.' if es else ','),ha='right',
                        fontsize=8.15,color=color,va='center',weight='bold' if j==3 else 'normal')
    for y in [.61,.31]: ax.plot([.005,.99],[y,y],color=GRID,lw=.8)
    return fig


def efficiency(p,es):
    t=dual(es)
    fig,ax=plain(2.36)
    time='seconds'
    cost='reference_units_per_complete'
    rows=[(m,v) for m in MODELS for v in ('V2','V3.1')]
    for j,(k,h) in enumerate([(time,t('Generation time (min)','Generación (min)')),
                             (cost,t('Units / complete document','Unidades por boletín completo'))]):
        left=.21+j*.392
        ax.text(left,.917,h,fontsize=8.9,weight='bold')
        vals=[p[key][k] for key in rows]
        scale=max([z for z in vals if z is not None] or [1])
        for i,(m,v) in enumerate(rows):
            y=.816-(i//2)*.313-(i%2)*.111
            if not j:
                if not i%2: ax.text(.002,y-.055,NAMES[i//2],weight='bold',va='center',fontsize=8.6)
                ax.text(.123,y,v,va='center',color=ARM_COL[2+i%2],fontsize=8.6)
            z=vals[i]
            if z is not None:
                ax.add_patch(Rectangle((left,y-.03),.245*z/scale,.06,fc=ARM_COL[2+i%2]))
                label=(f'{z/60:.2f}' if not j else f'{z:.3f}')
                label=label.replace('.',',' if es else '.')
            else:label='—'
            ax.text(left+.348,y,label,va='center',ha='right',fontsize=8.4,weight='bold')
    return fig


def intervals(x,es):
    t=dual(es)
    fig=plt.figure(figsize=(6.35,2.63))
    for j in range(2):
        left=.10+.492*j
        ax=fig.add_axes([left,.21,.384,.595])
        ax.axvline(0,color=INK,lw=1,alpha=.78)
        for i,m in enumerate(MODELS):
            z=x['models'][m]
            measures=[x['completion'][m]] if not j else [z['readings'][r]['all']['exact']['1'] for r in 'AB']
            for k,rec in enumerate(measures):
                y=i+(k*2-1)*.13*j
                c=[TEAL,PURPLE][k]
                a=rec['delta']*100
                if rec['ci95']:
                    l,h=np.array(rec['ci95'])*100
                    ax.plot([l,h],[y,y],color=c,lw=2)
                    ax.plot([l,h],[y,y],'|',color=c,ms=6)
                ax.plot(a,y,'o' if k==0 else 's',color=c,mec='white',mew=.6,ms=6)
        ax.set(xlim=(-106,106),ylim=(2.5,-.5))
        ax.set_yticks(range(3),NAMES,fontsize=8.5)
        ax.set_xticks([-100,-50,0,50,100],['−100','−50','0','50','100'],fontsize=8)
        ax.grid(axis='x',color=GRID,lw=.6)
        fig.text(left,.925,[t('H1   Complete documents','H1   Boletines completos'),
                 t('H5   Exact labels / 85','H5   Aciertos / 85')][j],weight='bold',fontsize=9.3)
    fig.text(.10,.83,t('17 families','17 familias'),color=SLATE,fontsize=8.5)
    fig.text(.592,.83,t('●  Reading A','●  Lectura A'),color=TEAL,fontsize=8.5)
    fig.text(.79,.83,t('■  Reading B','■  Lectura B'),color=PURPLE,fontsize=8.5)
    fig.text(.009,.029,t('V3.1 shifts from V2 in percentage points   ·   95% paired family bootstrap intervals',
                       'Cambio de V2 a V3.1 en puntos porcentuales   ·   IC del 95 % por remuestreo de familias'),
                       fontsize=8.4,color=SLATE)
    return fig


def ne_zero(x,es):
    t=dual(es)
    fig,ax=plain(2.39)
    for k,h in enumerate((t('Zeros among reference NE','Ceros entre referencias NE'),
                          t('Reference NE among zeros','Referencias NE entre ceros'))):
        left=.233+.39*k
        ax.text(left,.926,h,weight='bold',fontsize=8.9)
        for i,m in enumerate(MODELS):
            z=x['models'][m]
            for j,v in enumerate(('V2','V3.1')):
                y=.778-.289*i-.113*j
                if not k:
                    if not j:ax.text(.003,y-.055,NAMES[i],weight='bold',va='center',fontsize=8.8)
                    ax.text(.137,y,v,va='center',color=ARM_COL[j+2],fontsize=8.6)
                d=get_metric(z,v,'A','all')['details']
                hits=d['zero_and_NE']
                den=d['predicted_zero' if k else 'reference_NE']
                if den:
                    ax.add_patch(Rectangle((left,y-.028),.222,.056,fc=PALE))
                    ax.add_patch(Rectangle((left,y-.028),.222*hits/den,.056,fc=ARM_COL[j+2]))
                ax.text(left+.34,y,f'{hits}/{den}' if den else '—',va='center',ha='right',
                        fontsize=8.5,weight='bold')
    return fig


def relationship(x,es):
    t=dual(es)
    fig,ax=plain(2.10)
    legend(fig,[(t('Exact label','Acierto'),TEAL),(t('Valid, different label','Válida, otro grado'),AMBER),
                (t('Invalid','Inválida'),GRID)], [.006,.293,.676],.94)
    for i,m in enumerate(MODELS):
        z=x['models'][m]
        for j,v in enumerate(('V2','V3.1')):
            y=.796-.294*i-.123*j
            if not j:ax.text(.003,y-.061,NAMES[i],weight='bold',va='center',fontsize=8.8)
            ax.text(.13,y,v,va='center',fontsize=8.7)
            d=get_metric(z,v,'A','all')['details']
            counts=[d['hits'],d['valid']-d['hits'],d['invalid']]
            assert sum(counts)==85
            start=.212
            for n,c in zip(counts,[TEAL,AMBER,GRID]):
                width=n*.59/85
                ax.add_patch(Rectangle((start,y-.042),width,.084,fc=c))
                start+=width
            ax.text(.991,y,'  /  '.join(map(str,counts)),ha='right',va='center',fontsize=8.25)
    return fig


def candidates(es):
    t=dual(es)
    rows=list(csv.DictReader((ROOT/'protocol/route63/candidate_screen.csv').open(encoding='utf-8-sig')))
    assert [r['candidate'] for r in rows]==[f'M{i}' for i in range(1,11)]
    fig=plt.figure(figsize=(6.35,3.36))
    ax=fig.add_axes([.12,.13,.82,.735])
    for j,r in enumerate(rows):
        a=int(r['input_at_2048'])
        c=AMBER if a==2048 else DARK
        ax.plot([1024,a],[j,j],color=GRID,lw=3)
        ax.plot(a,j,'o',ms=5.4,color=c)
        ax.text(a*1.16,j,f'{a:,}'.replace(',','.' if es else ','),fontsize=8.15,color=c,va='center')
    ax.set_xscale('log',base=2)
    vals=2**np.arange(10,19,2)
    ax.set_xticks(vals,[f'{v:,}'.replace(',','.' if es else ',') for v in vals],fontsize=8.3)
    ax.set_yticks(range(10),[r['candidate'] for r in rows])
    ax.grid(axis='x',color=GRID,lw=.6)
    ax.set(xlim=(970,560000),ylim=(9.5,-.5))
    fig.text(.01,.929,t('Input positions with 2,048 reserved for generation','Posiciones de entrada al reservar 2.048 para la salida'),weight='bold',fontsize=10)
    return fig


def ordinal(es):
    t=dual(es)
    fig,ax=plain(2.16)
    ax.text(.009,.916,t('One event per row','Un episodio por fila'),weight='bold',color=DARK)
    ax.text(.336,.916,t('Support','Respaldo'),ha='center',weight='bold')
    ax.text(.55,.916,t('Severity','Gravedad'),ha='center',weight='bold')
    ax.text(.827,.916,t('Joint probability','Probabilidad conjunta'),ha='center',weight='bold')
    for j,nums in enumerate([(.95,.20),(.20,.95)]):
        y=.668-.243*j
        ax.text(.01,y,t('Event ','Episodio ')+str(j+1),weight='bold',va='center')
        for k,x in enumerate([.336,.55,.827]):
            n=nums[k] if k<2 else nums[0]*nums[1]
            box(ax,x-.083,y-.09,.166,.18,f'{n:.2f}'.replace('.',',' if es else '.'),
                fill=DARK if n>.5 else PALE,color='white' if n>.5 else INK)
        for x,s in [(.443,'×'),(.689,'=')]:
            ax.text(x,y,s,va='center',ha='center',fontsize=13)
    box(ax,.009,.012,.98,.218,t('Best joint support = 0.19    <    0.50 cutoff',
                              'Mayor respaldo conjunto = 0,19    <    umbral de 0,50'),fill=TEAL,color='white')
    return fig


def save(fig,path):
    path.parent.mkdir(exist_ok=True,parents=True)
    fig.canvas.draw()
    r=fig.canvas.get_renderer()
    for artist in fig.findobj(matplotlib.text.Text):
        if not artist.get_visible() or not artist.get_text():continue
        bb=artist.get_window_extent(r)
        if min(bb.x0,bb.y0)<-2 or bb.x1>fig.bbox.width+2 or bb.y1>fig.bbox.height+2:
            raise ValueError(('Clipped text',path.name,artist.get_text()))
    meta={'Creator':'E1 · Public aggregate graphics'}
    if path.suffix=='.pdf':
        meta['CreationDate']=DATE
    else:
        meta['Date']=DATE.isoformat()
    fig.savefig(path,metadata=meta)
    plt.close(fig)


def make(x,root=ROOT):
    p={(r['model'],r['version']):r for r in performance(x)}
    assert len(p)==12
    for es in (False,True):
        for i,fn in enumerate([pipeline,documents,truncation,confusion,dimensions,tokens,
                               efficiency,intervals,ne_zero,relationship,candidates,ordinal],start=1):
            if not es and i>10:continue
            args=[] if i in (1,11,12) else [p if i in (2,3,6,7) else x]
            out=root/('jbook' if es else 'paper')/'figures'/('v31_%02d.'%i+('svg' if es else 'pdf'))
            save(fn(*args,es),out)


if __name__=='__main__':
    make(report())
