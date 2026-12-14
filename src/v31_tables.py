"""Public tables from the authenticated aggregate report. No model or Hub access."""
from pathlib import Path
import csv
import json
from math import isfinite

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/diagnostics/v31'
MODELS=('B1','B2','B3')
ARMS=('V1_original','V1_compact','V2','V3.1')
DIMS='MCLRU'
LABELS=('NE','0','1','2','3')


def div(n,d):
    return n/d if n is not None and d else None


def report():
    x=json.loads((OUT/'report.json').read_text())
    if not (x['archive']['verified'] and x['archive']['members']==176 and
            x['replicates']==10000 and x['seed']==1701 and not x['adjudicated']
            and x['baseline']['prior_attempts']==261 and set(x['models'])==set(MODELS)):
        raise ValueError('No closed journal for this analysis')
    return x


def write(filename,rows,folder=OUT):
    rows=list(rows)
    with (folder/filename).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:
            if any(isinstance(x,float) and not isfinite(x) for x in r.values()):
                raise ValueError('Unexpected non-finite number')
            w.writerow({k:round(x,9) if type(x)==float else x for k,x in r.items()})


def performance(x):
    old={(r['model'],r['version']):r for r in x['baseline']['comparisons']}
    for m in MODELS:
        z=x['models'][m]
        for v in ARMS:
            if v=='V3.1':
                r=dict(**z['operating'],tokens_in=z['input_tokens'],peak_bytes=z['peak_bytes'],
                       syntax=z['syntax'],schema=z['schema'],valid_windows=z['windows'],
                       valid_documents=z['documents'],limit=z['limit_hits'],truncated=z['truncated'])
                extra=z['v31_aggregates']
            else:
                r=old[m,v]
                extra=z['v2_aggregates'] if v=='V2' else z['v1_diagnostics'][v[3:]]
            lex=extra.get('lexical_checks',{})
            yield dict(model=m,version=v,attempts=29,documents=17,readable_json=r['syntax'],
                json_rate=r['syntax']/29,schema=r['schema'],schema_rate=r['schema']/29,
                valid_windows=r['valid_windows'],valid_documents=r['valid_documents'],
                document_rate=r['valid_documents']/17,window_rate=r['valid_windows']/29,
                limit=r['limit'],limit_rate=r['limit']/29,truncated=r['truncated'],truncation_rate=div(r['truncated'],29),
                exceptions=z['exceptions'] if v=='V3.1' else None,
                input_tokens=r['tokens_in'],output_tokens=r['output_tokens'],
                output_tokens_per_submitted=r['output_tokens']/17,seconds=r['generation_s'],
                mean_s=r['per_window_s'],p95_s=extra['p95_s'],
                output_tokens_per_s=r['tokens_per_s'],peak_GiB=r['peak_bytes']/2**30,
                seconds_per_complete=r['s_per_document'],reference_units=r['units_at_reference_rate'],
                reference_units_per_complete=r['units_per_document'],
                grammar_share=extra.get('grammar_share'),
                pressure_windows=z['pressure_windows'] if v=='V3.1' else None,
                pressure_steps=z['pressure_steps'] if v=='V3.1' else None,
                pressure_window_rate=z['pressure_windows']/29 if v=='V3.1' else None,
                repeated_window_rate=z['alerts']['repeated_episode']/29 if v=='V3.1' else None,
                valid_unflagged=z['no_flags'] if v=='V3.1' else None,
                literal_hits=lex.get('literal',0) if lex else None,
                citations=lex.get('citations',0) if lex else None,
                literal_rate=lex.get('literal_fidelity'),economic_support=None)


def get_metric(z,arm,role,d):
    if arm in ('V2','V3.1'):
        return z['readings'][role][d]['v2' if arm=='V2' else 'v31']
    if d=='all':
        return z['v1'][arm[3:]][role]
    return z['v1_diagnostics'][arm[3:]]['by_reference'][role][d]


def class_tables(x):
    sem,classes,confusion=[],[],[]
    for m in MODELS:
        for v in ARMS:
            for role in 'AB':
                for d in ['all',*DIMS]:
                    z=get_metric(x['models'][m],v,role,d)
                    tag=dict(model=m,version=v,reading=role,dimension=d)
                    det=z['details']
                    row={**tag,**{k:val for k,val in det.items() if not isinstance(val,(list,dict))}}
                    for k in ('numeric_coverage','abstention','precision_numeric','recall_numeric','specificity_numeric',
                              'f1_numeric','micro_f1_label','macro_f1_all_five','macro_f1_union',
                              'kappa_nominal','kappa_evaluable','mutually_numeric','mae_ordinal',
                              'kappa_linear','over','under'):
                        row[k]=z[k]
                    sem.append(row)
                    assert det['opportunities']==(85 if d=='all' else 17)
                    assert det['valid']+det['invalid']==det['opportunities']
                    for i,l in enumerate(LABELS):
                        classes.append(dict(**tag,label=l,support_valid=sum(z['matrix'][i][:5]),
                            precision=det['precision'][i],recall=det['recall'][i],
                            specificity=det['specificity'][i],f1=z['f1_by_label'][i]))
                        confusion.append(dict(**tag,reference=l,**dict(zip(
                            (*['pred_'+k for k in LABELS],'invalid'),z['matrix'][i],strict=True))))
    return sem,classes,confusion


def coverage(x):
    for m in MODELS:
        z=x['models'][m]
        for v in ARMS:
            a=z['v1_diagnostics'][v[3:]] if v.startswith('V1') else z['v2_aggregates' if v=='V2' else 'v31_aggregates']
            all_tokens=sum(a.get('token_counts',{}).values())
            for d in DIMS:
                t=a.get('token_counts',{}).get(d)
                yield dict(model=m,version=v,dimension=d,windows=29,
                           started=a.get('started',{}).get(d),window_valid=a['valid_per_dimension'][d],
                           tokens=t,token_share=div(t,all_tokens),
                           valid_documents=get_metric(z,v,'A',d)['valid'])


def effects(x):
    for m in MODELS:
        z=x['models'][m]
        table=z['structural_effects']
        def unpack(h,label,obj,d='all',reader='both'):
            scale=1 if label=='seconds_per_complete' else 100
            for block,stat in obj.items():
                lo,hi=stat['ci95'] or (None,None)
                scaled=lambda t:t*scale if t is not None else None
                yield dict(hypothesis=h,model=m,reading=reader,dimension=d,measure=label,block=int(block),
                    unit='seconds' if scale==1 else 'percentage_points',v2=scaled(stat['v2']),
                    v31=scaled(stat['v31']),delta=scaled(stat['delta']),
                    relative_percent=None if stat['relative_delta'] is None else stat['relative_delta']*100,
                    lower95=scaled(lo),upper95=scaled(hi),undefined=stat['undefined'])
        doc=x['completion'][m]
        docs={'1':doc,**{b:{**doc,'ci95':interval} for b,interval in doc['circular_block_intervals'].items()}}
        yield from unpack('H1','complete_documents',docs)
        yield from unpack('H2','confirmed_truncation',table['truncation'])
        yield from unpack('H3','whole_window',table['valid_window'])
        yield from unpack('H6','seconds_per_complete',table['cost_seconds'])
        for d in DIMS:
            for key,measures in table['dimensions'][d].items():
                yield from unpack('H3',key,measures,d)
        for r in 'AB':
            for d,t in z['readings'][r].items():
                for key in ['numeric_f1','zero_given_ne','ne_given_zero','exact','common']:
                    yield from unpack('H5' if key in ('exact','common') else 'H4',key,t[key],d,r)


def joint(x):
    for m,z in x['models'].items():
        for r in 'AB':
            for d,t in z['readings'][r].items():
                for k in ('shared','recovered','lost'):
                    s=t[k]
                    yield dict(model=m,reading=r,dimension=d,set=k,opportunities=s['decisions'],
                        v2_hits=s['v2_hits'],v31_hits=s['v31_hits'],v2_errors=s['decisions']-s['v2_hits'],
                        v31_errors=s['decisions']-s['v31_hits'])


def changes(perf):
    """Contrasts to each earlier arm. Rates use percentage points, other values natural units."""
    by={(t['model'],t['version']):t for t in perf}
    for m in MODELS:
        new=by[m,'V3.1']
        for arm in ARMS[:-1]:
            for k,before in by[m,arm].items():
                if k in ('model','version','attempts','documents','limit'):continue
                after=new[k]
                scale=100 if k.endswith('_rate') or k=='grammar_share' else 1
                delta=None if before is None or after is None else after-before
                yield dict(model=m,baseline=arm,measure=k,baseline_value=before,v31_value=after,
                    delta_unit='percentage_points' if scale==100 else 'native',
                    delta=None if delta is None else delta*scale,
                    relative_percent=None if delta is None or not before else delta/before*100)


def build(x,folder=OUT):
    folder.mkdir(exist_ok=True,parents=True)
    perf=list(performance(x))
    sem,cls,conf=class_tables(x)
    for file,rows in [('performance',perf),('changes',changes(perf)),('dimension_coverage',coverage(x)),
                      ('semantic',sem),('by_class',cls),('confusion',conf),
                      ('paired',effects(x)),('joint_errors',joint(x))]:
        write(file+'.csv',rows,folder)
    write('primary.csv',[dict(model=m,gains=t['gained'],losses=t['lost'],
        ties=17-t['gained']-t['lost'],delta_pp=100*t['delta'],lower95=100*t['ci95'][0],
        upper95=100*t['ci95'][1],p_exact=t['p_exact'],p_holm=t['p_holm'])
        for m,t in x['completion'].items()],folder)
    write('alerts.csv',[dict(model=m,**t['alerts']) for m,t in x['models'].items()],folder)


if __name__=='__main__':
    build(report())
