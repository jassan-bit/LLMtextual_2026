"""Regenerate 25 vector figures solely from versioned derived data."""
from .common import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages
from scipy.stats import gaussian_kde
import seaborn as sns
import os,zipfile
os.environ['SOURCE_DATE_EPOCH']='1797033600'
sns.set_theme(style='whitegrid',font='DejaVu Sans')
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'e1v3','pdf.fonttype':42,
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,
    'axes.labelcolor':'#245269','axes.titlecolor':'#123e61','text.color':'#17394e','axes.grid.axis':'y',
    'axes.grid.which':'major','grid.color':'#e2ebef','xtick.labelsize':10,'ytick.labelsize':10,'axes.labelsize':11,
    'axes.titleweight':'bold','legend.frameon':False,'legend.fontsize':10})
navy,blue,teal,mint,grey='#103e64','#3679ac','#087767','#6bc6ad','#a6bcca'
colors=[grey,mint,teal,blue,navy]
titles=['Del inventario a la muestra documental','Versiones por colección','Primeras versiones frente a revisiones',
        'Cobertura de cuerpos en inglés','Idiomas del inventario','Disponibilidad de campos',
        'Longitud de los boletines en inglés','Extensión por fuente e idioma','Longitud de los pasajes con etiqueta',
        'Tokens por solicitud completa','Percentiles superiores de longitud','Frecuencias léxicas',
        'Rango y frecuencia de las palabras','Crecimiento del vocabulario','Términos que coinciden en un boletín',
        'Distribución de las etiquetas históricas','Severidad en los casos evaluables','Soporte conjunto y asociación nominal',
        'Similitud entre versiones candidatas','Coincidencia de versiones y familias','Entrada y capacidad disponible',
        'Desbordamiento de la ventana de contexto','Particiones por primera disponibilidad','Intersecciones de las particiones',
        'Lectura conjunta del corpus']
def canvas(title,subtitle,h=4.65,cols=1):
    f,axes=plt.subplots(1,cols,figsize=(10.6,h),squeeze=False)
    f.text(.036,.936,f'{title+8:02}   /   '+titles[title-1],color=navy,size=16,weight='bold')
    f.text(.036,.866,subtitle,size=10,color='#425f70')
    f.subplots_adjust(left=.09,right=.97,top=.785,bottom=.16,wspace=.28)
    return (f,axes[0][0]) if cols==1 else (f,axes[0])
def finish(f,i):
    f.savefig(FIG/f'f{i+8:02}.svg',metadata={'Date':None})
    f.savefig(FIG/f'f{i+8:02}.pdf',metadata={'CreationDate':None})
    pdf.savefig(f)
    plt.close(f)
def horiz(ax,keys,values,log=False):
    v=np.asarray(values)
    if log:ax.set_xscale('log')
    h=ax.barh(list(keys),v,color=[teal if i%2==0 else blue for i in range(len(v))],height=.65)
    ax.invert_yaxis()
    if log:ax.set_xlim(.65,max(v)*5)
    else:ax.set_xlim(0,max(v)*1.2)
    ax.bar_label(h,fmt=lambda v:f'{int(v):,}'.replace(',','.'),padding=4,fontsize=10)
    ax.grid(False);ax.grid(axis='x',alpha=.6)
def horizontal_stack(ax,df,palette,legend):
    y=np.arange(df.shape[0]);left=np.zeros(len(y))
    for col,cc in zip(df.columns,palette):
        b=ax.barh(y,df[col],left=left,label=col,color=cc,height=.6)
        for patch,val in zip(b,df[col]):
            if val:ax.text(patch.get_x()+val/2,patch.get_y()+.3,str(int(val)),ha='center',va='center',fontsize=10,
                color=navy if cc in [mint,grey] else 'white',weight='bold')
        left+=df[col].to_numpy()
    ax.set_yticks(y,df.index);ax.invert_yaxis();ax.set_xlim(0,max(left)*1.04)
    ax.legend(ncol=len(df.columns),loc='upper right',bbox_to_anchor=(1,1.14))
    ax.set_xlabel(legend)
def run():
    inv=json.loads((STA/'inventory.json').read_text())
    tab=read(TAB/'inventory_by_group.csv')
    docs=read(TAB/'documents.csv')
    eng=docs.query("source=='OP' and lang=='en'")
    mo=read(TAB/'periods.csv').query("unit=='month'")
    ts=read(TAB/'token_summary.csv')
    rawtok=read(TAB/'token_counts.csv')
    historical=read(TAB/'archive.csv')
    g=read(TAB/'grade_support.csv').query("by=='all'").set_index('d').reindex(DIM)[['NE','0','1','2','3']]
    parts=read(PRO/'split_manifest.csv')
    dev='Desarrollo · Bitcoin Optech · 100 primeras versiones inglesas · 2023–2024'
    hist='Archivo retrospectivo · 36 pasajes en inglés · 180 etiquetas provisionales de IA'
    training='Ajuste · 76 boletines de Bitcoin Optech en inglés · 124.585 unidades léxicas'
    f,a=canvas(1,'Inventario v1 · embudo de selección · cambia la unidad al conservar la primera versión')
    a.set_axis_off()
    ns=[inv['versions'],inv['allowed'],inv['body'],inv['timed_body'],int(tab.query("group=='fuente_id' and value=='OP'").versions.iloc[0]),parts.documents.sum()]
    ns[4]=int((read(SPL/'lineage.csv').idioma=='en').sum())
    for i,(v,k,s) in enumerate(zip(ns,['Versiones inventariadas','Uso académico de texto','Cuerpos completos','Cuerpo con traza UTC','Versiones en inglés','Documentos primarios'],
        ['11 colecciones','incluye titulares','sin titulares aislados','solo Optech','sin traducciones','una versión por historia'])):
        x=(i if i<3 else 5-i)*.346+.005;y=.6 if i<3 else .04
        a.add_patch(FancyBboxPatch((x,y),.287,.34,boxstyle='round,pad=0.009,rounding_size=.02',color='#e1f5ee' if i>=3 else '#e9f2fa'))
        for dy,z,fs,bold in [(.23,k,10,True),(.122,f'{v:,}'.replace(',','.'),17,True),(.027,s,9,False)]:
            a.text(x+.143,y+dy,z,ha='center',fontsize=fs,color=teal if i>=3 else navy,weight='bold' if bold else 'normal')
    for x in [.316,.662]:
        for y,s in [(.77,1),(.21,-1)]:a.annotate('',(x+.024*s,y),(x-.024*s,y),arrowprops=dict(arrowstyle='->',color=navy))
    a.annotate('',(.84,.4),(.84,.57),arrowprops=dict(arrowstyle='->',color=navy))
    finish(f,1)
    for idx,k in [(2,'fuente_id')]:
        tmp=tab[tab.group==k].sort_values('versions',ascending=False)
        f,a=canvas(idx,'Inventario v1 · 135.940 versiones · frecuencias absolutas en escala logarítmica',5.2)
        horiz(a,tmp.value,tmp.versions,True);a.set_xlabel('Versiones · escala log₁₀');finish(f,idx)
    f,a=canvas(3,'Desarrollo · 708 fechas objetivo · 486 versiones OP · por ventana de disponibilidad UTC')
    x=np.arange(len(mo));a.bar(x,mo.versions,color=blue,label='Versiones EN + FR')
    a.plot(x,mo.first_en,color=teal,marker='o',ms=4,lw=2,label='Primeras en inglés')
    a.set_xticks(x[::3],mo.period.iloc[::3]);a.set_ylabel('Versiones por mes');a.legend();finish(f,3)
    day=read(TAB/'days.csv');day['month']=day.fecha_objetivo_utc.str[5:7]
    f,a=canvas(4,'Desarrollo · porcentaje de días elegibles con al menos un cuerpo inglés · n = 708 días',3.85)
    heat=day.english.gt(0).groupby([day.fecha_objetivo_utc.str[:4],day.month]).mean().unstack()*100
    sns.heatmap(heat,cmap='GnBu',annot=True,fmt='.0f',ax=a,cbar_kws={'label':'% de días'},annot_kws={'size':10},linewidths=1)
    a.set_xlabel('Mes del corte UTC');a.set_ylabel('');a.tick_params(axis='y',rotation=0);finish(f,4)
    for idx,k in [(5,'idioma')]:
        tmp=tab[tab.group==k].sort_values('versions',ascending=False)
        f,a=canvas(idx,'Inventario v1 · 135.940 versiones · frecuencias absolutas en escala logarítmica',5.2)
        horiz(a,tmp.value,tmp.versions,True);a.set_xlabel('Versiones · escala log₁₀');finish(f,idx)
    m=read(TAB/'missing.csv').groupby('field').missing.sum().nlargest(8)
    f,a=canvas(6,'Inventario v1 · vacíos por campo entre 135.940 versiones · los campos opcionales pueden no aplicar',5.3)
    f.subplots_adjust(left=.38)
    horiz(a,[k.replace('_',' ') for k in m.index],m);a.set_xlabel('Celdas vacías');finish(f,6)
    f,axes=canvas(7,dev,cols=2);a,b=axes
    v=eng.words.to_numpy();a.hist(v,bins=18,density=True,color=mint,edgecolor='white')
    x=np.linspace(0,max(v),250);a.plot(x,gaussian_kde(v)(x),color=navy,lw=2)
    a.set_xlabel('Palabras por cuerpo');a.set_ylabel('Densidad');a.ticklabel_format(axis='y',style='sci',scilimits=(0,0))
    b.boxplot(v,vert=False,patch_artist=True,boxprops={'facecolor':mint},medianprops={'color':navy})
    b.set_yticks([]);b.set_xlabel('Palabras · bigotes de 1,5 RIC')
    finish(f,7)
    f,a=canvas(8,'Desarrollo y archivo auxiliar · 223 cuerpos · versiones iniciales por idioma y comunicados separados')
    f.subplots_adjust(left=.17)
    a.boxplot([d.words for _,d in docs.groupby(['source','lang'])],vert=False,tick_labels=['DOJ EN · 24','OP EN · 100','OP FR · 99'],patch_artist=True,boxprops={'facecolor':mint},medianprops={'color':navy})
    a.set_xlabel('Palabras por cuerpo');finish(f,8)
    f,a=canvas(9,hist)
    lengths=historical.melt(id_vars=['length'],value_vars=DIM)
    for j,k in enumerate(['NE','0','1','2','3']):
        v=lengths[lengths.value==k].length.to_numpy()
        a.scatter(j+np.random.default_rng(SEED).uniform(-.18,.18,len(v)),v,color=colors[j],s=21,alpha=.72)
        a.hlines(np.median(v),j-.26,j+.26,color=navy,lw=3)
    a.set_xticks(range(5),[k+' · '+str(g[k].sum()) for k in g]);a.set_xlabel('Grado y número de juicios · barra horizontal = mediana')
    a.set_ylabel('Palabras del pasaje');finish(f,9)
    f,a=canvas(10,dev+' · 8 tokenizadores')
    a.boxplot([rawtok[rawtok.id==k].tokens for k in ts.id],tick_labels=ts.id,patch_artist=True,boxprops={'facecolor':mint},medianprops={'color':navy})
    a.set_ylabel('Tokens de entrada');a.set_xlabel('Modelo · instrucción, documento y plantilla nativa');finish(f,10)
    f,a=canvas(11,dev+' · 8 tokenizadores')
    for k in ts.id:
        q=np.arange(75,101)
        a.plot(q,np.percentile(rawtok[rawtok.id==k].tokens,q),label=k,lw=1.8)
    a.legend(ncol=2,loc='upper left');a.set_xlabel('Percentil de la entrada completa');a.set_ylabel('Tokens')
    finish(f,11)
    f,axs=canvas(12,training,cols=3)
    f.subplots_adjust(left=.04,wspace=.12)
    gram=read(TAB/'ngrams.csv')
    for k,a in enumerate(axs,1):
        w=gram[gram.n==k].head(5)
        for n,r in enumerate(w.itertuples()):
            a.text(0,n-.24,r.term,fontsize=10);a.barh(n,r.count,color=[blue,teal,navy][k-1],height=.23)
            a.text(r.count+max(w['count'])*.025,n,str(r.count),va='center',size=9)
        a.set_ylim(4.5,-.65);a.set_xlim(0,1.25*w['count'].max());a.set_yticks([]);a.set_xticks([]);a.set_xlabel(['Unigramas','Bigramas','Trigramas'][k-1]+' · conteo')
    finish(f,12)
    params=json.loads((STA/'lexical.json').read_text())
    for idx in [13,14]:
        f,a=canvas(idx,training)
        if idx==13:
            zz=read(STA/'zipf.csv');y=np.repeat(zz.freq.to_numpy(),zz['max']-zz['min']+1)[::-1];x=np.arange(1,len(y)+1)
            a.set_xlabel('Rango · escala log');a.set_ylabel('Frecuencia · escala log')
        else:
            x,y=read(STA/'heaps.csv').values.T;a.set_xlabel('Palabras acumuladas · escala log');a.set_ylabel('Tipos únicos · escala log')
        slope,bias=np.polyfit(np.log(x),np.log(y),1)
        a.loglog(x,y,color=teal,lw=2.8,label='Datos')
        a.loglog(x,np.exp(bias)*x**slope,'--',color=navy,label=f'Pendiente log–log {slope:.3f}')
        a.legend();finish(f,idx)
    f,a=canvas(15,'Ajuste · 76 boletines EN · grosor proporcional al número de documentos compartidos · mínimo 7',5.4)
    edges=read(TAB/'cooccurrence.csv');names=list(dict.fromkeys([*edges.A,*edges.B]))
    names=[k for k in names if k in set(edges.loc[edges.nij>=7,'A'])|set(edges.loc[edges.nij>=7,'B'])]
    ang=np.linspace(.1,2*np.pi+.1,len(names),endpoint=False);pts=dict(zip(names,np.c_[np.cos(ang),np.sin(ang)]))
    a.set_axis_off()
    for r in edges[edges.nij>=7].itertuples():
        a.plot(*np.array([pts[r.A],pts[r.B]]).T,color=blue,alpha=.45,lw=r.nij/5)
    for k,(x,y) in pts.items():
        a.scatter(x,y,color=teal,s=90,zorder=4)
        a.text(x*1.14,y*1.16,k,va='center',ha='center',weight='bold',size=10)
    a.set_xlim(-1.39,1.39);a.set_ylim(-1.32,1.32);finish(f,15)
    f,a=canvas(16,hist);horizontal_stack(a,g,colors,'Juicios por dimensión · NE en gris');finish(f,16)
    f,a=canvas(17,hist+' · 44 juicios numéricos');horizontal_stack(a,g.iloc[:,1:],colors[1:],'Grados observados · se excluyen 136 NE');finish(f,17)
    f,axs=canvas(18,hist,cols=2)
    for a,k,title in zip(axs,['joint','V'],['Casos numéricos compartidos','V de Cramér · incluye NE']):
        matrix=pd.DataFrame(np.nan,index=DIM,columns=DIM)
        for r in read(STA/'associations.csv').itertuples():matrix.loc[r.A,r.B]=matrix.loc[r.B,r.A]=getattr(r,k)
        sns.heatmap(matrix,annot=True,cmap='GnBu',fmt='.0f' if k=='joint' else '.2f',ax=a,cbar=False,square=True,vmin=0,vmax=3 if k=='joint' else .6)
        a.set_title(title,fontsize=11)
    finish(f,18)
    f,a=canvas(19,'Desarrollo · 831 pares candidatos de 303 versiones inglesas · intervalos de 0,05')
    histo=read(DIA/'pairs_hist.csv')
    for k,cc,label in [(0,blue,'Historias distintas'),(1,teal,'Misma historia')]:
        a.bar(np.arange(.025,1,.05),histo[histo.same_story==k]['count'],width=.046,color=cc,label=label)
    a.set_xlabel('Jaccard de secuencias de cinco palabras');a.set_ylabel('Pares candidatos');a.legend(loc='upper center');finish(f,19)
    f,a=canvas(20,'Desarrollo · 303 versiones EN · las categorías están anidadas y no se suman')
    f.subplots_adjust(left=.25)
    dup=json.loads((DIA/'duplication.json').read_text())
    horiz(a,['Pares candidatos','Mismo ID de historia','Cuerpo normalizado igual'],[dup[k] for k in ['n_candidates','same','exact']]);a.set_xlabel('Pares de versiones');finish(f,20)
    f,a=canvas(21,dev+' · salida reservada de 1.024')
    a.scatter(ts.id,ts.ventana-ts.reserva,label='Capacidad útil',color=navy,s=68,marker='D')
    a.scatter(ts.id,ts.p95,label='P95 observado',color=teal,s=58)
    a.set_yscale('log');a.set_ylim(1700,600000);a.set_ylabel('Tokens · escala log');a.legend(loc='upper right',ncol=2,bbox_to_anchor=(1,1.08));finish(f,21)
    f,a=canvas(22,dev+' · solo mediciones nativas')
    b=a.bar(ts.id,ts.porcentaje,color=[teal if x==0 else blue for x in ts.porcentaje])
    a.bar_label(b,fmt='%.0f%%',padding=4);a.set_ylim(0,70);a.set_ylabel('% de entradas que exceden el límite')
    a.set_xlabel('Modelo · sin segmentación');finish(f,22)
    labels=['Ajuste','Validación','Calibración','Prueba 2025','Prueba 2026']
    f,a=canvas(23,'Primeras versiones EN · n = 186 historias · barras desde el primer caso hasta el último')
    import matplotlib.dates as mdates
    f.subplots_adjust(left=.17)
    for i,r in enumerate(parts.itertuples()):
        x=mdates.date2num(pd.Timestamp(r.first));y=mdates.date2num(pd.Timestamp(r.last))
        a.barh(i,y-x,left=x,color=[navy,blue,grey,teal,mint][i],height=.56);a.text(y+10,i,str(r.documents),va='center')
    a.set_yticks(range(5),labels);a.invert_yaxis();a.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    a.xaxis.set_major_locator(mdates.MonthLocator(interval=6));a.set_xlabel('Fecha objetivo UTC · número de historias al final de cada barra');finish(f,23)
    f,a=canvas(24,'186 historias · coincidencias entre listas primarias · la diagonal indica tamaño, no solapamiento',5.1)
    mat=read(DIA/'intersections.csv').group_id.to_numpy().reshape(5,5)
    sns.heatmap(mat,annot=True,fmt='d',cmap='GnBu',ax=a,xticklabels=labels,yticklabels=labels,cbar=False,linewidths=1)
    f.subplots_adjust(left=.2);a.tick_params(axis='y',rotation=0);finish(f,24)
    f,axs=canvas(25,'Tres denominadores distintos · inventario, desarrollo y diagnóstico histórico',cols=3)
    f.subplots_adjust(left=.067,wspace=.42)
    for a,v,k,t in zip(axs,[[inv['restricted'],inv['allowed']],[76,17,7],[136,44]],
                         [['Metadatos','Texto'],['Ajuste','Val.','Cal.'],['NE','Grado']],
                         ['135.940 versiones','100 historias EN','180 juicios IA']):
        b=a.bar(k,v,color=[blue,teal,mint][:len(k)]);a.bar_label(b,padding=3);a.set_ylim(0,max(v)*1.22)
        a.set_title(t,fontsize=11);a.tick_params(axis='x',labelsize=9);a.tick_params(axis='y',labelsize=8)
    finish(f,25)
if __name__=='__main__':
    with PdfPages(FIG/'figuras_eda.pdf',metadata={'CreationDate':None,'Title':'Bitcoin · Análisis exploratorio','Author':'Jassan Alberto Arteta Chavarro'}) as pdf:run()

