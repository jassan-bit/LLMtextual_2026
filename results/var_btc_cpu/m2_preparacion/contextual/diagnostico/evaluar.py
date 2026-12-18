"""Agregación sin red ni modelos. No exporta observaciones individuales."""
import json,hashlib,math,statistics as st
from pathlib import Path
def check(ok):
    if not ok:raise ValueError('control de consistencia')
def leer(path):
    return [json.loads(x) for x in Path(path).read_text().splitlines()]
def resumen(a):
    n=len(a)
    out={}
    for j,key in enumerate(['AB','BA','AB_inv','BA_inv']):
        m=[row[j] for row in a]
        out[key]=dict(positivas=sum(v>=0 for v in m),empates=m.count(0),
                      margen_medio=st.mean(m),cambios=sum((row[0]>=0)!=(row[j]>=0) for row in a))
    b=[(u-v-w+x)/4 for u,v,w,x in a]
    pos=[(u+v-w-x)/4 for u,v,w,x in a]
    return dict(n=n,mapas=out,si_siempre=sum(min(r)>=0 for r in a),
                no_siempre=sum(max(r)<0 for r in a),cambia_sin_empates=sum(min(r)<0<max(r) for r in a),
                efecto_B=st.mean(b),efecto_segunda=st.mean(pos),
                margen_promedio=st.mean(map(st.mean,a)),promedio_positivo=sum(sum(r)>=0 for r in a))
def evaluar():
    rows=leer('mapas.jsonl')
    old=leer('privado.jsonl')
    keys='MCLRU'
    check(len(rows)==80 and len(old)==16 and {(i,k) for i,k,r in rows}=={(i,k) for i in range(16) for k in keys})
    a=[]
    for i,k,r in rows:
        check(list(r)==['AB','BA','AB_inv','BA_inv'] and r['AB']==old[i]['answers'][k]['original'])
        for s in r.values():
            check(all(map(math.isfinite,s.values())) and s['margin']==s['z1']-s['z0'])
            check(abs(s['q']-1/(1+math.exp(-s['margin'])))<1e-9)
        a.append((i,k,[sign*s['margin'] for sign,s in zip([1,-1,-1,1],r.values())]))
    out={g:resumen([v for i,k,v in a if i in ids]) for g,ids in [('principal',range(12)),('contraste',range(12,16)),('total',range(16))]}
    check(out['total']['mapas']['AB']['positivas']==69)
    out['dimensiones']={d:resumen([v for i,k,v in a if k==d]) for d in keys}
    aux=leer('prueba.jsonl')
    check([r['i'] for r in aux]==list(range(8)))
    labs=['decrease','increase','stable','undetermined']
    matches=[]
    for r in aux:
        check(len(r['d'])==4 and set(r['answers'])==set(keys))
        hits=[]
        for lab,probs in r['d']:
            check(set(probs)==set(labs) and abs(sum(probs.values())-1)<1e-8 and probs[lab]==max(probs.values()))
            hits.append(lab==labs[r['i']//2])
        matches.append(hits)
    out['direccion']={l:dict(coincidencias=sum(map(sum,matches[2*i:2*i+2])),cuatro=sum(map(all,matches[2*i:2*i+2])),
        P3_M=sum(r['answers']['M'][1]>=0 for r in aux[2*i:2*i+2])) for i,l in enumerate(labs)}
    out['por_orden']=[sum(col) for col in zip(*matches)]
    out['empates_direccion']=sum(list(p.values()).count(max(p.values()))>1 for r in aux for _,p in r['d'])
    out['invariantes']=sum(len({v[0] for v in r['d']})==1 for r in aux)
    z=[e for r in aux for e in r['answers'].values()]
    check(len(z)==40 and all(math.isfinite(x+y) and (not same or x==y) for same,x,y in z))
    out['extractor']=dict(iguales=sum(s for s,x,y in z),cambios=sum((x>=0)!=(y>=0) for s,x,y in z),
        directas_si=sum(x>=0 for s,x,y in z),completas_si=sum(y>=0 for s,x,y in z),
        max_delta=max(abs(x-y) for s,x,y in z),segundos=sum(r['seconds'] for r in aux),
        generados=sum(r['generated'] for r in aux))
    out['controles_sin_movimiento']={k:sum(r['answers'][k][1]>=0 for r in aux[6:]) for k in keys}
    out['sha256']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in ['ocho.json','mapas.jsonl','prueba.jsonl']}
    return out
if __name__=='__main__':
    print(json.dumps(evaluar(),indent=2,allow_nan=False))
