"""No annotations. The map records editorial judgements (AI), not outputs from a semantic oracle."""
from pathlib import Path
import sys,re,json,hashlib
import numpy as np,pandas as pd
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
from sklearn.feature_extraction.text import TfidfVectorizer
from src.e2.panel import comparisons
OUT=Path('results/e21')
notes="""1 321 C 23 56 LDK pago asíncrono, ampliación posterior de invoice requests
2 315 C 35 95 RBF por defecto, seguimiento de la configuración
2 324 C 39 63 LDK BIP353, resolución DNS tras soporte de mensajes
3 316 D 37 85 xpay usa askrene como antecedente
3 323 C 36 46 ofertas habilitadas tras incorporación al estándar
3 1 C 32 9 aceptación de ephemeral dust tras propuesta
4 316 C 48 85 mejora del solver askrene
4 3 D 24 19 consulta sobre ColliderScript ya descrito
5 316 C 26 4 corrección propuesta de timewarp Zawy-Murch
6 323 D 96 23 IPC minero como ejemplo de interfaz
35 32 F 5 6 CFTC, Giri y Cryptobravos son expedientes distintos
42 21 F 11 14 cautela de CFTC, Hunt y Hecroft frente a Levine y Reichenthal
45 44 F 5 9 registro SEC, 1Broker y XBT son entidades distintas
7 1 B 374 17 libsecp256k1 versión 0.6.0
7 2 B 385 4 John Law y protocolo OPR
7 3 B 322 14 Strnad, sitio de transacciones signet
7 4 B 306 16 lenguaje symbll y marcas de monedas
7 5 B 125 26 propuesta de corrección de timewarp
7 6 B 100 19 divulgación de Wasabi
7 310 B 68 25 vulnerabilidad Newbery y Uttarwar
7 312 B 235 4 ChillDKG Ruffing y Nick
7 314 B 246 43 Hyperion de Delgado
7 315 B 250 52 reconstrucción de bloques compactos y estudio de propagación
7 316 B 87 4 descubrimiento de timewarp en testnet4
7 317 H 30 38 ASMap, generación reproducible frente a comparación de mapas
7 319 B 319 9 Kolobov, fondo OP_CAT de un millón
7 321 B 344 9 pagos desconectados de Schroder
7 322 B 339 30 presentación de Shielded CSV
7 323 B 372 12 parámetros de assumeUTXO
7 324 B 92 28 vulnerabilidad de consenso btcd
27 8 H 6 7 pérdidas agregadas en cajeros y denuncia individual, inclusión desconocida"""
def uid(i):return f'D1-{i:03}' if i<310 else f'OP-{i}'
def reuse(full,members):
    if full.duplicated(['doc','model','arm','w']).any():raise ValueError('duplicate')
    return full[full.doc.isin(members)].copy()
def run(folder):
    ref=json.load(open(folder/'validation_17.json'));panel=json.load(open(folder/'panel.json'))
    d={int(x['T000'][-3:]):x for x in ref.values()}|{int(k[-3:]):v for k,v in panel.items()}
    assert list(d)==list(range(310,327))+list(range(1,51))
    days=pd.read_csv('protocol/splits/validation.csv').date.tolist()
    a=pd.read_csv(folder/'audit.csv').set_index('doc')
    for i in a.index:
        assert hashlib.sha256((folder/(uid(i)+'.pdf')).read_bytes()).hexdigest()==a.pdf[i]
    day=lambda i:days[i-310] if i>300 else a.day[i]
    source=lambda i:'OP' if i>300 else a.source[i]
    pairs=comparisons(list(ref.values()),list(panel.values()))
    flagged={(x.doc,x.other+309*(x.panel=='E1')) for x in pairs.query('flag').itertuples()}
    assert len(flagged)==84 and len(pairs)==2075 and not pairs.exact.any()
    labels={}
    for row in notes.splitlines():
        i,j,t,x,y,reason=row.split(' ',5)
        labels[int(i),int(j)]=t,'S%03d'%int(x),'S%03d'%int(y),reason
    keys=[(i,k) for i in d for k in d[i] if k!='T000']
    v=TfidfVectorizer(stop_words='english',ngram_range=(1,2)).fit_transform([d[i][k] for i,k in keys])
    index={i:[l for l,(m,k) in enumerate(keys) if m==i] for i in d}
    rows=[];events=[]
    for i,j in sorted(flagged|set(labels)|{(7,j) for j in range(310,327)}):
        block=(v[index[i]]@v[index[j]].T).toarray()
        x,y=np.unravel_index(block.argmax(),block.shape)
        k,l=keys[index[i][x]][1],keys[index[j][y]][1]
        t,h,g,reason=labels.get((i,j),('F',k,l,'secciones recurrentes de Optech') if block.max()>.85 else ('E',k,l,'similitud temática sin identidad acreditada'))
        decision={'H':'revisar','B':'agrupar','C':'agrupar','D':'sensibilidad'}.get(t,'sin unión')
        def match(pattern):
            tokens=lambda m:set(re.findall(pattern,' '.join(d[m].values())))
            return len(tokens(i)&tokens(j))
        body=d[i][h]+'\n'+d[j][g]
        rows.append([uid(i),uid(j),day(i),day(j),source(i),source(j),(i,j) in flagged,t,h,g,k,l,round(block.max(),3),
            match(r'\$[\d,.]+'),match(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b'),day(i)==day(j),reason,
            'baja' if t=='H' else 'media' if t in 'DEC' else 'alta',
            'alto' if t in 'BC' else 'incierto' if t=='H' else 'parcial' if t=='D' else 'bajo',decision,hashlib.sha256(body.encode()).hexdigest()])
        if t in 'BCD':
            for m,s in [(i,h),(j,g)]:events.append([uid(m),s,reason,t])
    r=pd.DataFrame(rows,columns='doc other date1 date2 source1 source2 original type span1 span2 peak1 peak2 cosine money_hits name_hits same_day evidence confidence risk action sha256'.split())
    r.to_csv(OUT/'relations.csv',index=False)
    pd.DataFrame(events,columns=['doc','span','episode','role']).to_csv(OUT/'incidence.csv',index=False)
    mat=np.eye(50)
    for (i,j),(t,*_) in labels.items():
        if j<=50 and t in 'BC':mat[i-1,j-1]=mat[j-1,i-1]=1
    diff=squareform(1-mat)
    pd.DataFrame({name:fcluster(linkage(diff,name),.25,criterion='distance') for name in ('single','complete','average')},index=list(panel)).to_csv(OUT/'clusters.csv')
    w=pd.read_csv(folder/'windows.csv').query("arm!='V3.1'")
    hist=pd.read_csv('results/diagnostics/v4b/closed/performance.csv').set_index(['model','version'])
    summary=[];cost=[];membership=[]
    for name,sub in [('FULL',a),('CLEAN',a.drop([*range(1,9),27])),('TEMPORAL',a[a.day>max(days)]),('DOMAIN',a[a.source!='OP']),('ROBUST',a)]:
        fam=[1 if i<=7 else 8 if i==27 else i for i in sub.index]
        sizes=pd.Series(fam).value_counts();n=len(sub);work=reuse(w,list(map(uid,sub.index)))
        for i,f in zip(sub.index,fam):membership.append([name,uid(i),f,day(i),source(i),sub.segments[i]])
        summary.append([name,n,len(sizes),n*n/(sizes@sizes),sub.segments.sum(),len(work)//6,n*30,len(work)])
        for (model,arm),z in work.groupby(['model','arm']):
            h=hist.loc[model,arm];base=h.seconds*max(len(z)/29,z.tokens.sum()/h.input_tokens)
            for gpu,factor,rate in [('A100',1,9.59),('L4',2.5,2.73)]:
                for case,mul in [('ref',1),('long',2048*29/h.output_tokens)]:
                    for blocks in [1,3]:
                        hrs=(factor*base*mul+150*blocks)*1.25/3600
                        cost.append([name,model,arm,gpu,case,blocks,hrs,rate*hrs])
    pd.DataFrame(summary,columns='panel n groups neff segments windows decisions calls'.split()).to_csv(OUT/'panels.csv',index=False)
    pd.DataFrame(membership,columns='panel doc cluster day source segments'.split()).to_csv(OUT/'membership.csv',index=False)
    z=pd.DataFrame(cost,columns='panel model arm gpu case blocks hours units'.split());z.to_csv(OUT/'cost.csv',index=False)
    z.groupby(['panel','gpu','case','blocks'])[['hours','units']].sum().round(3).to_csv(OUT/'budget.csv')
if __name__=='__main__':run(Path(sys.argv[1]))
