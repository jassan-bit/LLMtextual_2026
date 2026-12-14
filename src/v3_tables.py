"""Public technical outputs from aggregates. No predictions, forms or network."""
import csv
import json
from pathlib import Path
from zipfile import ZipFile

BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'results/diagnostics/e1_v3'


def write(name, rows):
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def serializations(archive,mid,tokenizer):
    """Counterfactual length on completed V2 outputs, without semantic filtering."""
    from .structured_v3 import compact
    totals=[0,0,0]
    n=0
    with ZipFile(archive) as z:
        for f in sorted(z.namelist()):
            if not f.startswith(mid+'/') or not f.endswith('.json'): continue
            x=json.loads(z.read(f))['payload']
            if not x['complete']: continue
            doc=json.loads(x['raw'])
            def encode():return json.dumps(doc,separators=(',',':'),ensure_ascii=False)
            full=encode()
            for record in doc:
                for ep in record['episodes']:
                    del ep['quotes']
            for i,s in enumerate([full,encode(),compact(doc)]):
                totals[i]+=len(tokenizer.encode(s,add_special_tokens=False).ids)
            n+=1
    return n,totals


def pricing(runs,cap):
    # Sensitivity at the prior measured output speed, not a billing forecast.
    seconds=sum(29*cap*r['generation_s']/r['lengths']['all'][0]['tokens'] for r in runs.values())
    return dict(max_new_tokens=cap,joint_requests=87,separate_requests=435,
                full_length_minutes=round(seconds/60,2),historical_rate_per_hour=13.1,
                full_length_units=round(13.1*seconds/3600,2),billed=None)


def tables():
    stats=json.loads((OUT/'diagnostic.json').read_text())
    rows,quality,confusion=[],[],[]
    for m,run in stats['models'].items():
        for group,tab in run['lengths'].items():
            for data in tab:
                flat=dict(model=m,subset=group)
                for k,v in data.items():
                    if isinstance(v,dict):
                        flat.update({k+'_'+metric:val for metric,val in v.items()})
                    else:flat[k]=v
                rows.append(flat)
        for role,measures in run['comparisons'].items():
            for d,x in measures.items():
                line=dict(model=m,reference=role,dimension=d)
                line.update({k:v for k,v in x.items() if not isinstance(v,(list,dict))})
                for kind in ['agreement_bootstrap','penalized_bootstrap']:
                    ci=x[kind]
                    line[kind+'_undefined']=ci['undefined']
                    line[kind+'_lower'],line[kind+'_upper']=ci['ci95'] or [None,None]
                quality.append(line)
                for label,counts in zip(stats['labels'],x['matrix'],strict=True):
                    confusion.append(dict(model=m,reference=role,dimension=d,ref_label=label,
                        **dict(zip(['pred_'+i for i in stats['labels']]+['invalid'],counts,strict=True))))
    write('by_dimension.csv',rows)
    write('agreement.csv',quality)
    write('confusion.csv',confusion)
    write('scenarios.csv',[pricing(stats['models'],k) for k in [1024,2048,4096]])


if __name__=='__main__':tables()

