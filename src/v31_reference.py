"""Aggregate V1 and V2 controls for V3.1. Never loads model weights or credentials."""
import csv
import hashlib
import json
from pathlib import Path
from math import isfinite

from .v31_contrasts import MODELS, V2, ROOT, N
from .v31_preflight import release, require

DIAGNOSTIC = ROOT/'results/diagnostics/e1_v3/diagnostic.json'
EXPECTED = '4f9d8ddd6989bcfdda8b625dee27f3cd9c149ca43f7b764d11921250a72190eb'
COMPARISON = '882db5e4a6a8ff89cf49224437d52a6c754935d65cdd4c2be4298be7cb3fabe6'
RATE = 13.1


def ratio(a,b):
    return round(a / b, 8) if b else None


def costs(seconds, complete, tokens, windows=29):
    """All attempts contribute to time. Constant reference tariff excludes overhead."""
    require(isfinite(seconds) and seconds > 0 and 0 <= complete <= N and windows == 29 and tokens >= 0, 'Counters')
    units = RATE * seconds / 3600
    return dict(generation_s=seconds,output_tokens=tokens,per_window_s=ratio(seconds,windows),
                tokens_per_s=ratio(tokens,seconds),s_per_document=ratio(seconds,complete),
                units_at_reference_rate=round(units,8),units_per_document=ratio(units,complete))


def semantic_counts(matrix):
    """Gold labels in rows, columns NE, 0, 1, 2, 3, invalid. Conditional = valid only."""
    require(len(matrix)==5 and all(len(row)==6 and all(isinstance(x,int) and x>=0 for x in row)
        for row in matrix),'Confusion counts')
    total=sum(map(sum,matrix))
    valid=total-sum(r[-1] for r in matrix)
    correct=sum(matrix[i][i] for i in range(5))
    zeros=sum(row[1] for row in matrix)
    ne=sum(matrix[0])
    z=matrix[0][1]
    prec,recall=[],[]
    for i,r in enumerate(matrix):
        prec.append(ratio(r[i],sum(row[i] for row in matrix)))
        recall.append(ratio(r[i],sum(r[:5])))
    recalls=[x for x in recall if x is not None]
    return dict(opportunities=total,valid=valid,hits=correct,invalid=total-valid,
                valid_accuracy=ratio(correct,valid),penalized_accuracy=ratio(correct,total),
                supported_classes=len(recalls),precision=prec,recall=recall,
                balanced_supported=sum(recalls)/len(recalls) if len(recalls)>=2 else None,
                balanced_all_five=sum(recalls)/5 if len(recalls)==5 else None,
                predicted_zero=zeros,reference_NE=ne,zero_and_NE=z,
                NE_among_zeros=ratio(z,zeros),zeros_among_all_NE=ratio(z,ne))


def historical(diagnostic=DIAGNOSTIC):
    release()
    raw=Path(diagnostic).read_bytes()
    require(hashlib.sha256(raw).hexdigest()==EXPECTED,'V2 diagnostic differs from frozen baseline')
    diag=json.loads(raw)
    require(diag['labels']==['NE','0','1','2','3'] and not diag['adjudicated'],'Unexpected reference')
    require(hashlib.sha256(V2.read_bytes()).hexdigest()==COMPARISON,'Historical comparison changed')
    with V2.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    arms=dict(original='V1_original',compact='V1_compact',structured='V2')
    require(len(rows)==9 and {(x['model'],x['arm']) for x in rows}
            =={(m,a) for m in MODELS for a in arms},'Incomplete baseline')
    out=[]
    for row in rows:
        m=row['model']
        arm=arms[row['arm']]
        require(int(row['documents'])==N and int(row['windows'])==29,'Denominators')
        record=dict(model=m,version=arm,**{k:int(row[k]) for k in
                ('windows','documents','syntax','schema','valid_windows','valid_documents',
                 'limit','tokens_in','peak_bytes')},
                truncated=int(row['truncated']) if row['truncated'] else None,
                **costs(float(row['generation_s']),int(row['valid_documents']),int(row['tokens_out'])))
        if arm=='V2':
            cmp=diag['models'][m]['comparisons']
            record['readings']={}
            for name in 'AB':
                previous=cmp[name]['all']
                counts=semantic_counts(previous['matrix'])
                require(counts['opportunities']==N*5 and counts['valid']==5*record['valid_documents']
                        and round(counts['penalized_accuracy'],6)==previous['penalized_exact'],
                        'V2 denominator mismatch')
                record['readings'][name]=counts
        else:
            require(record['truncated'] is None and not record['valid_documents'],'Unexpected V1 data')
        out.append(record)
    return dict(stage='historical_control',prior_attempts=sum(r['windows'] for r in out),
                reference_units_per_hour=RATE,labels=diag['labels'],replay_sha256=EXPECTED,
                comparisons=out)


if __name__=='__main__':
    print(json.dumps(historical(),ensure_ascii=False,allow_nan=False,indent=2))
