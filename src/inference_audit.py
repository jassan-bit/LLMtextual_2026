"""Independent checks of public-safe validation derivatives and synthetic examples only."""
import json,csv
from collections import Counter
import numpy as np
from .common import ROOT,PRO,RES,digest
from .inference_power import (sizing,wilcoxon_min,indices,OUT,PAIRS,save)
from .route63_examples import fixtures
from .route63 import SYSTEMS,paired

def rows(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def js(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def sequence(expected,actual):
    if len(set(expected))!=len(expected) or len(set(actual))!=len(actual):raise ValueError('duplicado')
    if set(expected)!=set(actual):raise ValueError('ausente o ajeno')
    if list(expected)!=list(actual):raise ValueError('desordenado')

def audit():
    v=PRO/'splits/validation.csv'
    ref=rows(v)
    assert digest(v)==next(x for x in rows(PRO/'split_manifest.csv') if x['stage']=='validation')['sha256']
    docs=rows(RES/'pilot/documents.csv')
    sequence([r['id_version'] for r in ref],[r['version'] for r in docs])
    full=[json.loads(x) for x in (RES/'pilot/requests.jsonl').read_text().splitlines()]
    main=[r for r in full if r['run']=='main']
    ctr=[r for r in full if r['run']=='control']
    assert len(main)+len(ctr)==len(full)
    models=rows(PRO/'tokenizers.csv')[:3]
    history=rows(RES/'pilot/access.csv')
    freq=rows(RES/'review/frequencies.csv')
    for m,label in zip(models,SYSTEMS):
        assert label==m['id']
        assert {r['revision'] for r in history if r['id']==label}=={m['revision']}
        assert {r['http'] for r in history if r['id']==label}==({'206'} if label=='B1' else {'401'})
        assert [r['studies'] for r in freq if r['code']==label]==['0']
    assert all(r['stage']=='validation' and r['model_id']==models[0]['modelo'] and
               r['revision']==models[0]['revision'] for r in full)
    assert len({r['request_hash'] for r in main})==len(main)
    assert len({r['request_hash'] for r in ctr})==len(ctr)
    assert {r['version'] for r in main}=={r['version'] for r in docs}
    matches=sum(any(all(c[k]==r[k] for k in ('request_hash','version','window','output_hash','text_hash','group'))
                    for r in main) for c in ctr)
    assert matches==len(ctr)
    aligned=[]
    for h,r in zip(ref,docs):
        win=[a for a in main if a['version']==r['version']]
        sequence(list(range(1,1+int(r['windows']))),sorted(t['window'] for t in win))
        assert h['date']==r['date'] and h['group_id']==r['group']
        assert all(t['group']==r['group'] and t['text_hash']==h['sha256_version_textual'] for t in win)
        assert all(t['status']=='JSON o estructura global' and t['grades']==['⊥']*5 for t in win)
        assert all(r[k]=='⊥' for k in 'MCLRU')
        aligned.append(dict(familia='sin adjudicar',grupo_provisional=r['group'],historia=h['id_noticia'],
            version=r['version'],fecha=r['date'],sha256=h['sha256_version_textual'],ventanas=len(win),
            referencia='pendiente',episodios_ref='pendientes',evidencia='sin juicio',B1='inválida',
            **{k:r[k] for k in 'MCLRU'},episodios_B1='sin extracción válida',B2='sin ejecutar',B3='sin ejecutar'))
    result=dict(documents=len(docs),requests=len(main),control=len(ctr),same_raw=matches,
        stories=len(set(r['id_noticia'] for r in ref)),families=None,
        invalid_dimensions=sum(int(r['n_invalid']) for r in docs),bad_windows=sum(x['errors']==['global']*5 for x in main),
        at_limit=sum(x['stop']=='límite' for x in main),eos=sum(x['stop']=='EOS' for x in main),
        affected_documents=len(set(x['version'] for x in main if x['stop']=='límite')),
        tokens_in=sum(x['input_tokens'] for x in main),tokens_out=sum(x['output_tokens'] for x in main),
        seconds=round(sum({x['batch']:x['batch_sec'] for x in main}.values()),3),
        S=None,events_f1=None,semantic_support=None)
    old=json.loads((RES/'route63/audit.json').read_text())['pilot']
    assert all(old[k]==result[k] for k in old.keys() & result.keys())
    return result,aligned

def crosscheck(block):
    """Independent sums from the fixture's closed form, no call to group_rows or holm here."""
    j=indices(16,block)
    a=(j%4==0).mean(axis=1)
    c=(j%2==0).mean(axis=1)
    S=np.column_stack([.5+.5*a,np.full(len(a),.9),.5+.5*c])
    F=np.column_stack([np.ones(len(a)),np.full(len(a),8/9),2*c/(1+c)])
    return S,F

def practice():
    gold,systems=fixtures()
    for m in SYSTEMS:sequence([x['id'] for x in gold],[x['id'] for x in systems[m]])
    old=json.loads((RES/'route63/synthetic_bootstrap.json').read_text())['reports']
    summary=[]
    for b in (1,4,2,8):
        result=paired(gold,systems,block=b)
        result.pop('documents')
        assert result==old[str(b)]
        for tag,matrix in zip(['S','F1'],crosscheck(b)):
            orig=result[tag]
            p=[]
            for i,j in PAIRS:
                key=SYSTEMS[i]+'-'+SYSTEMS[j]
                dif=matrix[:,i]-matrix[:,j]
                v=orig['pairs'][key]
                np.testing.assert_allclose(np.quantile(dif,[.025,.975]),v['ci95'],atol=1e-12)
                if tag=='S':
                    # The two variable-constant contrasts can have exact ties at the rejection boundary.
                    p.append((1+np.sum(abs(dif-v['value'])>=abs(v['value'])))/10001)
                summary.append(dict(datos='ficticios',bloque=b,metrica=tag,par='ABC'[i]+'−'+'ABC'[j],
                    efecto=v['value'],inferior=v['ci95'][0],superior=v['ci95'][1],p=v.get('p_boot'),
                    holm=v.get('p_holm'),sin_soporte=v['unsupported']))
            if tag=='S':
                from statsmodels.stats.multitest import multipletests
                np.testing.assert_allclose(p,[v['p_boot'] for v in orig['pairs'].values()])
                np.testing.assert_allclose(multipletests(p,method='holm')[1],[v['p_holm'] for v in orig['pairs'].values()])
    return summary,[dict(referencia=g,**{k:p[i] for k,p in zip('ABC',systems.values())}) for i,g in enumerate(gold)]

def main():
    OUT.mkdir(exist_ok=True,parents=True)
    obs,aligned=audit()
    contrasts,fake=practice()
    save(OUT/'alignment.csv',aligned)
    save(OUT/'contrasts_artificial.csv',contrasts)
    js(OUT/'alignment_artificial.json',fake)
    save(OUT/'contrasts_observed.csv',[dict(par=p,efecto=None,IC95=None,p=None,Holm=None,
          sin_soporte=None,delta='sin comparación',conclusion='NEst. Faltan familias, referencias y ejecuciones comunes.')
          for p in ('B1−B2','B1−B3','B2−B3')])
    examples=[dict(alpha=a,sd=.15,delta=d,power=.8,n=sizing(delta=d,alpha=a)[0],
                   DMD100=sizing(delta=d,alpha=a)[1]) for a in (.05,.05/3) for d in (.01,.02,.03,.05)]
    js(OUT/'diagnosis.json',dict(observed=obs,illustrative=examples,
       wilcoxon={str(n):float(wilcoxon_min(n)) for n in (5,6,7)},baseline=None,empirical_DMD=None))
    print(obs)

if __name__=='__main__':main()

