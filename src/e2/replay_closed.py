"""In-memory diagnostics on authenticated E2 records. Never print or save individual rows."""
import json
import pandas as pd
from src.e2.audit_sealed import PIN,sha,check,MODELS,ARMS
from src.v4b import verify,prompt
from src.e2.stats import fidelity
from src.baselines.closeout import panel

def fragment(doc,a,b):
    return {k:doc[k] for k in ['T000',*list(doc)[a:b+1]]}

def recover(docs,rows):
    """Locate spans by the original Qwen request digest. Reject unless the entire input matches."""
    check(len(rows)==354 and len(docs)==50)
    tasks=[];last={}
    for item in rows[:59]:
        r=item['id'];d=r['doc'];doc=docs[d];a=last.get(d,1)
        for b in range(len(doc)-1,a-1,-1):
            src=fragment(doc,a,b)
            msg=prompt(src,ARMS[0])
            prefix='<|im_start|>system\nYou are Qwen, created by Alibaba Cloud. You are a helpful assistant.<|im_end|>\n'
            suffix='<|im_start|>user\n'+msg+'<|im_end|>\n<|im_start|>assistant\n'
            if sha((prefix+suffix).encode())==r['request']:
                tasks.append(dict(doc=d,w=r['w'],a=a,b=b));last[d]=b;break
        else:raise ValueError('Use the original verified bundle')
    check(sha(json.dumps([docs,tasks],ensure_ascii=False,separators=(',',':')).encode())==PIN)
    return tasks

def replay(docs,tasks,rows,human,reading='ADJ'):
    check(sha(json.dumps([docs,tasks],ensure_ascii=False,separators=(',',':')).encode())==PIN)
    check(set(docs)==set(human) and len(tasks)==59 and len(rows)==354)
    batches={};windows=[]
    for j,r in enumerate(rows):
        k=r['id'];v=r['value'];t=tasks[j%59]
        m,arm,d=MODELS[j//118],ARMS[(j//59)%2],t['doc']
        check((k['model'],k['arm'],k['doc'],k['w'])==(m,arm,d,t['w']))
        src=fragment(docs[d],t['a'],t['b'])
        if v['complete'] and v['schema']:
            check(verify(v['raw'],src,arm)['verified']==v['verified'])
        batches.setdefault((m,arm,d),[]).append(v)
        windows.append(dict(model=m,arm=arm,doc=d,w=t['w'],**{x:v[x] for x in
            ('syntax','schema','complete','stop','seconds','input_tokens','output_tokens','peak_bytes','utc')}))
    cells=[]
    for (m,arm,d),batch in batches.items():
        good=all(v['complete'] and v['schema'] for v in batch)
        for i,dim in enumerate('MCLRU'):
            h=human[d][dim]
            truth,refs={'ADJ':h[:2],'A':h[2],'B':h[3]}[reading]
            check(truth in range(-1,4) and set(refs)<=set(docs[d]))
            answers=[v['verified'][i] for v in batch] if good else []
            pred=max((a['grade'] for a in answers),default=None)
            episodes=[e for a in answers if a['grade']==pred for e in a['episodes'] if e['grade']==pred]
            ids={s for e in episodes for s in e['sentence_ids']}
            literal=all(fidelity(docs[d],e,refs,None)['literal'] for e in episodes) if episodes else None
            cells.append(dict(model=m,arm=arm,doc=d,dim=dim,reading=reading,truth=truth,pred=pred,
                valid=good,review=False,windows=len(batch),answers=answers,references=refs,
                literal=literal,segment_exact=ids==set(refs) if episodes else None,
                supported=None,reason_valid=None))
    frame=panel(pd.DataFrame(cells),'FULL')
    return frame,pd.DataFrame(windows)
