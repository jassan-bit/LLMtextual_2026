"""Data contracts and disabled Qwen integration. Never load a model or open a network."""
from pathlib import Path
import json,re,hashlib,math,time
import numpy as np
from scipy.special import logsumexp,expit,xlogy
from jsonschema import Draft202012Validator
D=Path(__file__).resolve().parent
def read(p):return (D/p).read_text(encoding='utf8')
CFG=json.loads(read('config.json')); RUBRIC=json.loads(read('rubric.json'))
KEYS=CFG['dimensions']
def check(b,msg='invalid data'):
    if not b:raise ValueError(msg)
def blocked():
    raise PermissionError('E3.17 locked. Zero model calls and zero budget.')
def digest(x):return hashlib.sha256(x).hexdigest()
def encode(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def strict(raw):
    def pairs(p):
        check(len(dict(p))==len(p),'duplicate field')
        return dict(p)
    return json.loads(raw,object_pairs_hook=pairs)
def schema():
    fields={k:{'type':'string','maxLength':300} for k in 'actor asset event channel consequence time'.split()}
    fields.update(ids=dict(type='array',minItems=1,uniqueItems=True,items={'type':'string','pattern':'^S[0-9]{3,}$'}),
        modality={'enum':'realized proposed alleged conditional resolved unclear'.split()},polarity={'enum':['affirmed','negated','mixed']})
    ep=dict(type='object',required=list(fields),properties=fields,additionalProperties=False)
    return {'$schema':'https://json-schema.org/draft/2020-12/schema','type':'object','required':list(KEYS),
            'additionalProperties':False,'properties':{k:{'type':'array','uniqueItems':True,'items':ep} for k in KEYS}}
def resolve(raw,doc):
    x=strict(raw);Draft202012Validator(schema()).validate(x)
    out={}
    for k,eps in x.items():
        out[k]=[]
        for e in eps:
            ids=e['ids']
            check(all(i in doc and doc[i].strip() for i in ids),'unresolved evidence')
            check(ids==sorted(ids,key=lambda i:int(i[1:])), 'order')
            out[k].append(dict(**e,quotes=[doc[i] for i in ids]))
    return out
def reason(evidence,positive,conflict=False):
    if conflict or any(e['polarity']=='mixed' for e in evidence):return 'review'
    if positive and not any(all(e[f].strip() for f in ['asset','event','channel','consequence']) for e in evidence):return 'review'
    return 'positive' if positive else 'negative'
def request(variant,doc,day,dim=None,items=None,labels=('A','B')):
    check(variant in ['extract','P1','P2','P3','P4'])
    check(isinstance(doc,dict) and doc and len(labels)==2 and labels[0]!=labels[1])
    payload=dict(asset=CFG['asset'],publication=day,text=doc)
    if variant=='extract':payload['dimensions']={k:v['include'] for k,v in RUBRIC.items()}
    else:
        check(dim in list(KEYS));payload['dimension']=dim
        payload['definition']={k:v for k,v in RUBRIC[dim].items() if k in ['include','exclude'] or (variant=='P4' and k=='boundary')}
        if variant!='P1':
            check(isinstance(items,list));payload['evidence']=items
    prompt=read('prompts/'+variant+'.txt').replace('{labels}',f'{labels[0]} = insufficient evidence. {labels[1]} = sufficient evidence.')
    return prompt+'\nDATA\n'+encode(payload)
def token_audit(folder,prefixes):
    """Local pinned tokenizer only. Prefixes must already include the exact chat template."""
    folder=Path(folder)
    for name,key in [('tokenizer.json','tokenizer_sha256'),('tokenizer_config.json','config_sha256')]:
        check(digest((folder/name).read_bytes())==CFG[key],'tokenizer mismatch')
    from tokenizers import Tokenizer
    tok=Tokenizer.from_file(str(folder/'tokenizer.json'))
    ids=lambda s:tok.encode(s,add_special_tokens=False).ids
    result=[]
    for prefix in prefixes:
        base=ids(prefix)
        for a,b in [('A','B'),('0','1'),('NO','YES'),('FALSE','TRUE'),('ABSENT','PRESENT')]:
            for sep in ['', ' ', '\n']:
                full=[ids(prefix+sep+v) for v in (a,b)]
                stable=all(v[:len(base)]==base for v in full)
                result.append((a,b,repr(sep),stable,[len(v)-len(base) for v in full] if stable else None))
    return result
def paths(scores,ids,bias=0.,reverse=False):
    """Each row of scores[label] must be the raw full vocabulary vector for its own prefix."""
    check(len(ids)==len(scores)==2 and np.isfinite(bias))
    a,b=map(tuple,ids)
    check(a and b and a!=b[:len(a)] and b!=a[:len(b)],'overlapping paths')
    logp=[];selected=[];width=None;seen={}
    for path,branch in zip(ids,scores):
        check(len(path)==len(branch))
        vals=[];terms=[]
        for j,(ix,raw) in enumerate(zip(path,branch)):
            r=np.asarray(raw,dtype=np.float64)
            check(r.ndim==1 and isinstance(ix,(int,np.integer)) and 0<=ix<len(r) and np.isfinite(r).all())
            if width is None:width=len(r)
            check(width==len(r))
            key=tuple(path[:j])
            if key in seen:check(np.array_equal(seen[key],r),"inconsistent shared prefix")
            seen[key]=r
            vals.append(float(r[ix]));terms.append(float(r[ix]-logsumexp(r)))
        logp.append(math.fsum(terms));selected.append(vals)
    s=(logp[1]-logp[0])*(-1 if reverse else 1)
    q=float(expit(s-bias))
    return dict(token_ids=[list(a),list(b)],pre_mask_selected_logits=selected,logp=logp,margin=s,bias=bias,q=q,
        entropy=float(-xlogy(q,q)-xlogy(1-q,1-q)),candidate=int(q>=.5),token_evaluations=sum(map(len,ids)))
def record(meta,scored,prefix):
    check(all(k in meta for k in ('doc','family','dimension','variant','seconds','input_tokens','peak_bytes','prompt_hash')))
    body=dict(metadata=meta,revision=CFG['revision'],model=CFG['model'],prefix=prefix,score=scored)
    return dict(body=body,sha256=digest(encode(body).encode()))
def premask(model,tokenizer,prompt,labels=('A','B')):
    blocked()
    import torch
    prefix=tokenizer.apply_chat_template([dict(role='user',content=prompt)],tokenize=False,add_generation_prompt=True)
    def codes(s):return tokenizer.encode(s,add_special_tokens=False)
    base=codes(prefix)
    check(0<len(base)<=CFG['max_input_candidate'])
    routes=[]
    for s in labels:
        full=codes(prefix+s)
        check(full[:len(base)]==base and len(full)>len(base))
        routes.append(full[len(base):])
    cache={}
    def raw(path):
        key=tuple(path)
        if key not in cache:
            x=torch.tensor([base+list(path)],device=model.device)
            with torch.inference_mode():
                z=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False,return_dict=True).logits[0,-1,:]
            cache[key]=z.detach().float().cpu().numpy()
        return cache[key]
    vectors=[[raw(v[:j]) for j in range(len(v))] for v in routes]
    return prefix,paths(vectors,routes),len(cache)
def extraction(model,tokenizer,doc,day):
    blocked()
    import torch
    msg=request('extract',doc,day)
    prefix=tokenizer.apply_chat_template([dict(role='user',content=msg)],tokenize=False,add_generation_prompt=True)
    x=tokenizer(prefix,return_tensors='pt',add_special_tokens=False).to(model.device)
    n=x.input_ids.shape[1];check(n<=CFG['max_input_candidate'])
    with torch.inference_mode():
        out=model.generate(**x,do_sample=False,num_beams=1,max_new_tokens=CFG['max_generated_candidate'],use_cache=True)
    tail=out[0,n:]
    check(len(tail)<CFG['max_generated_candidate'],'possible truncation')
    return resolve(tokenizer.decode(tail,skip_special_tokens=True),doc)
def pilot(*args,**kwargs):
    blocked()
if __name__=='__main__':
    (D/'evidence.schema.json').write_text(json.dumps(schema(),indent=2)+'\n')

def evaluate_document(model,tokenizer,doc,day,metadata):
    """Private orchestration contract. Never transmits or stores individual data."""
    blocked()
    import torch
    check(metadata['revision']==CFG['revision'] and not model.training)
    def sync():
        if model.device.type=='cuda':torch.cuda.synchronize(model.device)
    sync();start=time.perf_counter()
    evidence=extraction(model,tokenizer,doc,day)
    sync();extract_s=time.perf_counter()-start
    records=[]
    for k in KEYS:
        msg=request('P3',doc,day,k,evidence[k])
        if model.device.type=='cuda':torch.cuda.reset_peak_memory_stats(model.device)
        sync();start=time.perf_counter()
        prefix,scored,calls=premask(model,tokenizer,msg,CFG['labels_provisional'])
        sync()
        check(all(len(v)==1 for v in scored['token_ids']),'technical pilot requires single tokens')
        meta=dict(metadata,dimension=k,variant='P3',seconds=time.perf_counter()-start,
            extraction_s_shared=extract_s,input_tokens=len(tokenizer.encode(prefix,add_special_tokens=False)),
            peak_bytes=torch.cuda.max_memory_allocated(model.device) if model.device.type=='cuda' else None,
            prompt_hash=digest(msg.encode()),n_forward=calls,status=reason(evidence[k],scored['candidate']),
            evidence=evidence[k],semantic_support=None)
        records.append(record(meta,scored,prefix))
    return records
