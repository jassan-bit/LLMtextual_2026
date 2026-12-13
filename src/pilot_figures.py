"""Vector figures for E1. Generated from frozen metadata and technical outputs only."""
from .common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages
import os
os.environ['SOURCE_DATE_EPOCH']='1797033600'
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'btc-pilot-e1','pdf.fonttype':42,'font.family':'DejaVu Sans'})
O=RES/'pilot_figures'
navy='#143f62';sea='#006f63';slate='#4a626f';ice='#eaf1f7';mint='#ddf2eb';line='#cbdae2';amber='#994f1b';sand='#fff2dc'
def base(n,title,subtitle,footer):
    f=plt.figure(figsize=(12,7.1))
    f.text(.05,.932,'BITCOIN    /    EXTRACCIÓN DE RIESGO                                         ENTREGABLE 1     •     FIGURA '+str(n),color=sea,weight='bold',fontsize=10.5)
    f.text(.05,.856,title,fontsize=21,weight='bold',color=navy)
    f.text(.05,.807,subtitle,fontsize=12,color=slate)
    f.text(.05,.043,footer,fontsize=10.6,color=slate)
    return f
def workspace(f):
    a=f.add_axes((.04,.10,.92,.66));a.axis('off');a.set(xlim=(0,100),ylim=(0,60));return a
def box(a,x,y,w,h,title,note,color=navy,bg=ice):
    a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.04,rounding_size=1.1',edgecolor='none',facecolor=bg))
    a.text(x+1.7,y+.66*h,title,fontsize=12.6,color=color,weight='bold',va='center')
    a.text(x+1.7,y+.29*h,note,fontsize=10.6,color=slate,va='center')
def arrow(a,x,y,xx,yy):
    a.annotate('',xy=(xx,yy),xytext=(x,y),arrowprops=dict(arrowstyle='-|>',lw=1.3,color='#54788a',shrinkA=0,shrinkB=0))
def save_fig(f,n,pdf):
    for ext,meta in [('svg',{'Date':None}),('pdf',{'CreationDate':None})]:
        f.savefig(O/f'f{n}.{ext}',metadata=meta)
    pdf.savefig(f);plt.close(f)
def plots(technical=True):
    O.mkdir(exist_ok=True,parents=True)
    flow=json.loads((RES/'review/flow.json').read_text())
    with PdfPages(O/'atlas_piloto.pdf',metadata={'CreationDate':None,'Title':'De la búsqueda al piloto técnico · E1'}) as pdf:
        f=base(34,'De registros a estudios únicos','Revisión dirigida de extracción financiera. Diagrama inspirado en PRISMA 2020.','Unidad inicial: registro recuperado. Un mismo trabajo puede aparecer en varias consultas o canales.')
        a=workspace(f)
        rows=[('Identificados','total','64 fichas previas y 127 resultados nuevos','Duplicados','duplicates','Se conserva la primera aparición vinculada'),
        ('Cribados','screened','Título, descripción y disponibilidad de resultados','Excluidos en el cribado','screen_out','Alcance, tarea o diseño sin evidencia pertinente'),
        ('Informes buscados','sought','Búsqueda por título, versión, DOI y editor','Sin texto recuperable','missing','Acceso o formato no disponible al corte'),
        ('Informes evaluados','assessed','Revisión de métodos, tablas y fuentes','Excluidos tras la lectura','excluded','Motivo individual registrado en screening.csv')]
        for i,(t,k,n,t2,k2,n2) in enumerate(rows):
            y=49-12*i
            box(a,1,y,47,9.4,t+'   ·   '+str(flow[k]),n)
            box(a,54,y,45,9.4,t2+'   ·   '+str(flow[k2]),n2,amber,sand)
            arrow(a,48.3,y+4.7,53.6,y+4.7);arrow(a,24.5,y-.15,24.5,y-2.4)
        box(a,1,1,98,9.4,f"{flow['included']} informes incluidos     /     {flow['studies']} estudios     /     {flow['pairs']} combinaciones de estudio y modelo",'Todos son transferibles. Ninguno reproduce las cinco señales de Bitcoin con la misma rúbrica.',sea,mint)
        save_fig(f,34,pdf)
        freq=read(RES/'review'/'frequencies.csv')
        f=base(35,'Qué versiones aparecen en los estudios','Estudios únicos por versión en las celdas extraídas. Los alias incompletos se mantienen separados.','Frecuencia bibliográfica en esta revisión acotada. El eje no mide calidad predictiva ni elegibilidad operativa.')
        subset=['Llama-3-8B-Instruct','Qwen2.5-7B-Instruct','Mistral-7B-Instruct-v0.3','Llama-3.2-3B-Instruct','gemma-2-27b-it','Qwen3-0.6B','Qwen3-1.7B']
        z=freq[freq.model.isin(subset)|freq.code.isin(['B1','B2','B3'])].sort_values(['studies','model'],ascending=[False,True])
        ax=f.add_axes((.35,.155,.54,.595))
        for j,r in enumerate(z.itertuples()):
            col=sea if r.code in ['B1','B2','B3'] else navy
            ax.plot([0,r.studies],[j,j],color=col,lw=2.7);ax.scatter([r.studies],[j],s=65,c=col,zorder=4)
            ax.text(r.studies+.06,j,str(r.studies),va='center',weight='bold',color=col,fontsize=12)
            ax.text(-.09,j,(r.code+'   ' if r.code!='externo' else '')+r.model,ha='right',va='center',color=col,fontsize=11.3)
        ax.set(yticks=[],xticks=[0,1,2],xlim=(-.03,2.26),ylim=(len(z)-.4,-.6));ax.tick_params(colors=slate);ax.grid(axis='x',color=line);ax.set_axisbelow(True)
        for spine in ax.spines.values():spine.set_visible(False)
        save_fig(f,35,pdf)
        models=read(PRO/'tokenizers.csv').iloc[:3]
        for j,(layers,width,q,kv,head,ff,rot) in enumerate([(28,1536,12,2,128,'SwiGLU · rama de 8.960','RoPE y atención causal agrupada'),(16,2048,32,8,64,'SwiGLU · rama de 8.192','RoPE escalada y claves compartidas'),(26,2304,8,4,256,'GeGLU · activación con compuerta','Atención local y global alternada')]):
            m=models.iloc[j];n=36+j
            f=base(n,m.id+'   /   '+m.modelo.split('/')[-1],f'Decodificador causal · {layers} bloques · ancho residual {width:,}'.replace(',','.'),'Dimensiones por secuencia de n tokens. Las proyecciones de claves y valores se comparten entre grupos de consultas.')
            a=workspace(f)
            box(a,1,47,28,11,'01   Documento','Título y oraciones con ID')
            box(a,36,47,28,11,'02   Plantilla','Prompt v2 y chat nativo')
            box(a,71,47,28,11,'03   Embeddings',f'X de tamaño n × {width}')
            arrow(a,29.4,52.5,35.5,52.5);arrow(a,64.5,52.5,70.6,52.5);arrow(a,85,46.7,85,40.6)
            box(a,54,26,45,14,f'04   Atención · {q} consultas y {kv} pares KV',rot,sea,mint)
            box(a,1,26,45,14,'05   Residual y red densa',ff,sea,mint)
            arrow(a,53.6,33,46.4,33);arrow(a,15,25.6,15,17.5)
            a.text(50,21.3,f'{layers} capas   ·   d por cabeza = {head}   ·   ancho Q = {q*head}   ·   ancho K o V = {kv*head}',ha='center',fontsize=11.5,color=sea,weight='bold')
            box(a,1,4,28,13,'06   Proyección','Logits sobre el vocabulario')
            box(a,36,4,28,13,'07   Generación','Voraz · EOS o 1.024 tokens')
            box(a,71,4,28,13,'08   Control','Contrato, citas y revisión')
            arrow(a,29.5,10.5,35.5,10.5);arrow(a,64.5,10.5,70.5,10.5)
            save_fig(f,n,pdf)
        f=base(39,'Del texto disponible a la evaluación','El piloto de validación usa las mismas reglas documentales previstas para los tres referentes.','Las versiones y las ventanas de una historia no crean nuevas réplicas independientes.')
        a=workspace(f)
        for i,(left,right) in enumerate([
            (('01   Fijar la población','17 documentos en validación'),('02   Aplicar el presupuesto','29 ventanas con una oración de solapamiento')),
            (('04   Conservar las salidas','JSONL original y huellas por solicitud'),('03   Generar localmente','B1 disponible. B2 y B3 requieren acceso.')),
            (('05   Inspección automática','Formato, orden y citas literales'),('06   Revisión ciega pendiente','Juicios de referencia y respaldo semántico'))]):
            y=46-16*i
            box(a,1,y,45,12,*left);box(a,54,y,45,12,*right,*( (sea,mint) if i<2 else (amber,sand)))
            if i==1:arrow(a,53.5,y+6,46.4,y+6)
            else:arrow(a,46.4,y+6,53.5,y+6)
            if i<2:arrow(a,76 if i==0 else 24,y-.4,76 if i==0 else 24,y-3.6)
        arrow(a,76,13.6,76,10.5)
        box(a,1,0,98,10,'07   Comparar solo tras la adjudicación','S requiere dos estratos por dimensión. Las reservas de 2025 y 2026 permanecen cerradas.',sea,mint)
        save_fig(f,39,pdf)
        if not technical:return
        docs=read(RES/'pilot/documents.csv').sort_values('date')
        f=base(40,'Tiempo de servicio por documento','B1 en CPU y BF16. Cada punto acumula el tiempo de los lotes en los que participó el documento.','Validación, 17 historias. Un lote puede contener varias ventanas de una historia. Los tiempos no se suman entre historias.')
        a=f.add_axes((.22,.18,.68,.52))
        x=np.sort(docs.service_s.to_numpy());y=np.arange(1,len(x)+1)/len(x)
        a.step(np.r_[0,x],np.r_[0,y],where='post',color=navy,lw=2.2);a.scatter(x,y,color=navy)
        for val,color,name,top in [(.5,sea,'P50',.77),(.95,amber,'P95',.69)]:
            u=np.quantile(x,val)
            a.axvline(u,color=color,ls='--',lw=1.2)
            a.text(.025,top,f'{name}  {u:.1f} s'.replace('.',','),transform=a.transAxes,color=color,weight='bold',fontsize=12)
        a.set_xlabel('Segundos de servicio',color=slate,fontsize=12);a.set_ylabel('Proporción acumulada',color=slate,fontsize=12)
        a.set(xlim=(0,max(x)*1.06),ylim=(-.03,1.06));a.grid(axis='y',color=line);a.tick_params(colors=slate)
        for v in a.spines.values():v.set_visible(False)
        save_fig(f,40,pdf)
        f=base(41,'Extensión, segmentación y parada','Cada fila corresponde a un documento de validación. Los círculos indican las ventanas que agotaron su reserva.','Una parada por límite es un indicador operativo. Una respuesta con EOS también puede fallar el contrato.')
        a=f.add_axes((.23,.145,.69,.586));z=docs.sort_values('words')
        ix=np.arange(len(z))
        a.barh(ix,z.output_tokens,color=navy,height=.55)
        for j,r in enumerate(z.itertuples()):
            a.text(-55,j,f'{r.words} palabras',ha='right',va='center',fontsize=10.7,color=slate)
            a.text(r.output_tokens+34,j,f'{r.output_tokens} tokens',va='center',fontsize=10,color=navy)
            a.scatter([max(z.output_tokens)*1.26+i*80 for i in range(r.windows)],[j]*r.windows,
                s=44,facecolors=[amber if i<r.limit else 'white' for i in range(r.windows)],edgecolors=amber)
        a.set_xlim(0,max(z.output_tokens)*1.45);a.set_ylim(-.7,len(z)-.3);a.axis('off')
        a.text(.87,1.035,'Límite / EOS',color=amber,fontsize=10,weight='bold',transform=a.transAxes)
        save_fig(f,41,pdf)
if __name__=='__main__':plots('--design' not in sys.argv)
