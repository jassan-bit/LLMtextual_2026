"""Fictional controls. Fixture marks do not stand for human adjudication or model runs."""
import json
from copy import deepcopy
from hashlib import sha256
from .common import RES, DIM, save, js
from . import route63 as ev
from . import pilot_metrics as old

OUT=RES/'route63'
BUY='The company is considering buying 20 BTC.'
BOUGHT='The company confirmed it bought 20 BTC.'
HALT='Atlas suspended all BTC withdrawals.'
L=('Atlas','suspension','BTC withdrawals','L','3')
C=('Delta','overdue repayment to Sol','2 BTC','C','2')
DUE=['Delta owed Sol 2 BTC by Monday.', 'On Tuesday the full balance remained overdue.']
HALT2='After reopening, Atlas suspended all BTC withdrawals again on Friday.'


def buy(actual,proposed,copies,overlap=False):
    """Status-only exercise. Buying alone supplies no risk grade."""
    if actual not in ('plan','hecho') or proposed not in ('plan','hecho') or copies not in (0,1,2):
        raise ValueError('Wrong example')
    if overlap and copies!=2:raise ValueError('Overlap needs two copies')
    key=lambda state:('company','buy','20 BTC',state)
    p=[key(proposed)]*(1 if overlap else copies)
    return ev.multiset(p,[key(actual)])


def wire(samples=()):
    rows=[]
    for d in DIM:
        episodes=[dict(actor=t[0],event=t[1],exposure=t[2],grade=t[4],sentence_ids=ids,quotes=quotes)
                  for t,ids,quotes in samples if d==t[3]]
        rows.append(dict(dimension=d,grade=max((x['grade'] for x in episodes),default='NE'),
            justification='The statement describes the episode.' if episodes else 'The required fact is absent.',
            missing_fact=None if episodes else 'No explicit evidence for '+d,episodes=episodes))
    return json.dumps(rows,ensure_ascii=False)


def window(i,source,items):
    return dict(window=i,id='fixture',text_hash='fixture-v1',source=source,raw=wire(items))


def demo_windows():
    x=(L,['S002'],[HALT]);y=(L,['S003'],[HALT2])
    a={'S001':'Maintenance is planned.','S002':HALT}
    b={'S002':HALT,'S003':HALT2}
    return {'duplicado':[window(1,a,[x,x])],
            'solapamiento':[window(1,a,[x]),window(2,b,[x])],
            'dos_episodios':[window(1,a,[x]),window(2,b,[y])]}


def controls():
    examples=[]
    def case(code,doc,ref,pred,rule,target,actual):
        assert actual==target,(code,target,actual)
        examples.append(dict(id=code,material='ficticio',entrada=doc,referencia=ref,
            prediccion=pred,criterio=rule,esperado=target,obtenido=actual))
    for text,state,want in [(BUY,'plan',0.),(BOUGHT,'hecho',1.)]:
        case('compra_'+state,text,state,'hecho','Se evalúa el estado de la compra y se conserva la cantidad.',want,
             buy(state,'hecho',1)['f1'])
    source={'S001':HALT}
    raw=wire([(L,['S001'],[HALT])])
    v=ev.diagnose(raw,source)
    case('retiros',HALT,'L3 y C=NE','L3 y C=NE','La suspensión total no prueba impago.',
         ['NE','NE','3','NE','NE'],v['grades'])
    wrong=('Boreal',*L[1:])
    src={'S001':HALT,'S002':'Boreal updated its website.'}
    raw2=wire([(wrong,['S001'],[HALT])])
    diag=ev.diagnose(raw2,src)
    case('actor',' '.join(src.values()),'Atlas','Boreal','Cita literal y actor incorrecto según la clave ficticia.',
         [True,0.0,None],[diag['literal'],ev.evaluate([wrong],[L])['f1'],diag['semantic']])
    debt=ev.diagnose(wire([(C,['S001','S002'],DUE)]),dict(zip(['S001','S002'],DUE)))
    case('dos_oraciones',' '.join(DUE),'C2','C2','La segunda oración prueba mora de la misma obligación.',
         ['2',2],[debt['grades'][1],debt['literal_count']])
    neutral='Atlas processed all BTC withdrawals on time.'
    zero=('Atlas','on time','BTC withdrawals','L','0')
    for title,t,answer,ref,expected in [
        ('falta','Atlas changed its logo.',wire(),'NE','NE'),
        ('normal',neutral,wire([(zero,['S001'],[neutral])]),'0','0'),
        ('abstención',neutral,wire(),'0','NE')]:
        case(title,t,ref,expected,'Se exige evidencia positiva para 0. Se verifica la etiqueta y su acierto.',
             [expected,ref==expected],(lambda z:[z,z==ref])(ev.diagnose(answer,{'S001':t})['grades'][2]))
    neg='Atlas did not suspend BTC withdrawals.'
    case('negación',neg,'No hay suspensión acreditada','suspensión','La negación impide afirmar el hecho.',
         0.,ev.evaluate([L],[])['f1'])
    bad=json.loads(raw);bad[2].pop('justification')
    cases=[('bloque',chr(96)*3+'json\n'+raw+'\n'+chr(96)*3,'delimitadores'),('corte',raw[:-1],'fin incompleto'),
           ('clave ausente',json.dumps(bad),'esquema'),('vacía','','vacía'),('json','!','sintaxis')]
    for code,value,expected in cases:
        item=ev.diagnose(value,source)
        case(code,HALT,'arreglo v2',value,'Se conserva la salida sintética sin reparar.',expected,item['reason'])
    for code,windows in demo_windows().items():
        p=ev.consolidate(windows)
        truth=[L]*(2 if code=='dos_episodios' else 1)
        result=ev.evaluate(p['events'],truth)
        target={'duplicado':[1,1,0,2/3],'solapamiento':[1,0,0,1.],'dos_episodios':[2,0,0,1.]}[code]
        case(code,json.dumps([z['source'] for z in windows]),str(truth),str(p['events']),
             'VP, FP, FN y F1 en la prueba de multiplicidad.',target,[result[k] for k in ('tp','fp','fn','f1')])
    e=ev.entities('Banco del Norte',[(10,15,'ORG','Norte')],[(0,15,'ORG','Banco del Norte')])
    case('entidad','Banco del Norte','[0,15) ORG','[10,15) ORG','Subcadena con límite inicial incorrecto.',0.,e['f1'])
    for t,ans,g,exp in [(HALT,'Atlas',['Atlas'],'respuesta respaldada'),(HALT,None,['Atlas'],'rechazo indebido'),
                        ('No actor was named.',None,[],'abstención correcta')]:
        case('qa_'+exp,t,str(g),str(ans),'¿Quién suspendió los retiros?',exp,ev.qa(t,g,ans,t,True))
    return examples


def fixtures():
    """Two fictional versions per family, covering the 10 S denominators in each family."""
    g=[];systems={m:[] for m in ev.SYSTEMS}
    for j in range(16):
        for num in range(2):
            vid=f'ART-{j:02}-{num}'
            base=dict(id=vid,group=f'ART-{j:02}',date=f'2024-02-{j+1:02}',text_hash=sha256(vid.encode()).hexdigest(),stage='validation')
            grades=[str((j+i)%4) if num else 'NE' for i in range(5)]
            facts=[['actor'+str(i),'evento'+str(j),'BTC',d,grades[i]] for i,d in enumerate(DIM)] if num else []
            row=dict(base,grades=grades,events=facts)
            g.append(row)
            for m in ev.SYSTEMS:
                p=deepcopy(row)
                p['support']=[bool(m!='B1' or j%4==0) if num else None]*5
                if num and m=='B2':
                    p['grades'][0]='NE';p['events'].pop(0);p['support'][0]=None
                if num and m=='B3' and j%2:
                    p['grades']=['NE']*5;p['events']=[];p['support']=[None]*5
                systems[m].append(p)
    return g,systems


def run():
    OUT.mkdir(parents=True,exist_ok=True)
    examples=controls()
    js(OUT/'synthetic.json',examples)
    rows=[]
    for name,ws in demo_windows().items():
        orig=old.merge([old.audit_window(w['raw'],w['source']) for w in ws])
        v=ev.consolidate(ws)
        truth=[L]*(2 if name=='dos_episodios' else 1)
        tp,n,m=old.one_to_one(orig['events'],truth)
        new=ev.evaluate(v['events'],truth)
        rows.append(dict(case=name,old_vp=tp,old_f1=2*tp/(n+m),overlap=v['overlap'],
                    copies=v['local_copies'],**{k:new[k] for k in ('tp','fp','fn','precision','recall','f1')}))
    save(rows,OUT/'multiplicity.csv')
    g,systems=fixtures()
    reports={}
    for b in (1,4,2,8):
        r=ev.paired(g,systems,block=b)
        r.pop('documents')
        reports[str(b)]=r
    for k,p in systems.items():
        score=old.score(g,p)
        assert np.isclose(reports['1']['S']['models'][k]['value'],score['S'])
        assert np.isclose(reports['1']['F1']['models'][k]['value'],score['events_f1'])
    js(OUT/'synthetic_bootstrap.json',{'kind':'aritmética artificial, B1/B2/B3 son posiciones ficticias','reports':reports})
    return rows


import numpy as np
if __name__=='__main__':print(run())
