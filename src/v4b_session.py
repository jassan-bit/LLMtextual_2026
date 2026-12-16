"""Prospective campaign. Requires an approved release and isolated encryption key."""
from pathlib import Path
from datetime import datetime,timezone
import time,json
from .v3_session import (tasks_for,sha,require,require_a100,canonical,file_hash,
                         verify_release,Vocabulary,VALIDATION)
from .v4b_budget import Budget
from .v4b import DIR,ARMS,Guard,prompt,tokenizer_check
from .v4b_custody import Journal,GitHubVault,names,PLAN,SLOTS
from .structured_audit import schedule

CFG=json.loads((DIR/'launch.json').read_text())

def plan(mid,tok,folder):
    source=list(tasks_for(tok,mid,folder))
    require(sha(''.join(t['request_hash'] for t in source))==CFG['assets'][mid]['v31_input_digest'],'Baseline input')
    require([(t['document'],t['window'],t['span']) for t in source]==schedule()[1],'Window mismatch')
    for arm in ARMS:
        tokenizer_check(tok,arm)
        for t in source:
            opts={'date_string':'13 Dec 2026'} if mid=='B2' else {}
            msg=tok.apply_chat_template([dict(role='user',content=prompt(t['source'],arm))],
                tokenize=False,add_generation_prompt=True,**opts)
            ids=tok.encode(msg,add_special_tokens=False)
            require(len(ids)+2048<={'B1':32768,'B2':131072,'B3':8192}[mid],'Context overflow')
            yield dict(t,arm=arm,ids=ids,request_hash=sha(msg))

def prepare(folder,cache):
    from transformers import AutoTokenizer
    checked=verify_release(folder,cache)
    tasks=[]
    vocabs={}
    for m in CFG['models']:
        tok=AutoTokenizer.from_pretrained(str(Path(cache)/m),local_files_only=True,trust_remote_code=False,use_fast=True)
        vocabs[m]=Vocabulary(tok,m)
        tasks.extend(plan(m,tok,folder))
    require(len(tasks)==SLOTS==len(set((t['model'],t['arm'],t['document'],t['window']) for t in tasks)),'Panel size')
    return tasks,vocabs,checked

def generate_one(model,vocab,t,limit):
    import torch
    from transformers import GenerationConfig
    stop=model.generation_config.eos_token_id
    stops=stop if isinstance(stop,list) else [stop]
    guard=Guard(vocab,t['source'],len(t['ids']),stops,t['arm'])
    pad=vocab.tok.pad_token_id
    cfg=GenerationConfig(do_sample=False,num_beams=1,max_new_tokens=limit,eos_token_id=stops,
                         pad_token_id=stops[0] if pad is None else pad,use_cache=True)
    x=torch.tensor([t['ids']],device='cuda')
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    start=time.perf_counter()
    error=None
    try:
        with torch.inference_mode():
            ids=model.generate(input_ids=x,attention_mask=torch.ones_like(x),
                               generation_config=cfg,logits_processor=[guard])[0,len(t['ids']):].tolist()
    except (Exception,KeyboardInterrupt) as exc:
        # Last accepted tokens are a processor trace only on error.
        ids=list(guard.selected)
        error=type(exc).__name__
    elapsed=time.perf_counter()-start
    eos=bool(ids and ids[-1] in stops)
    raw=vocab.native(ids[:-1] if eos else ids)
    try:
        json.loads(raw)
        syntax=True
    except ValueError: syntax=False
    try:
        out=guard.result(ids) if not error else {}
    except (TypeError,ValueError,UnicodeError):
        out={}
    ok=bool(out.get('complete') and eos and out.get('verified'))
    out.update(raw=raw,token_ids=ids,output_tokens=len(ids),syntax=syntax,schema=ok,complete=ok,
        stop='exception' if error else 'EOS' if eos else 'limit',error=error,
        seconds=elapsed,peak_bytes=torch.cuda.max_memory_allocated(),utc=datetime.now(timezone.utc).isoformat(),
        pressure=len(guard.state.alarms),output_sha256=sha(raw),retries=0)
    return out

def fingerprint():
    files=[DIR/'launch.json',*DIR.glob('*.txt'),*DIR.glob('*.schema.json'),*DIR.glob('*.md'),
           *Path(__file__).parent.glob('v4b*.py')]
    return sha(canonical({p.name:file_hash(p) for p in files}))

def run(folder,cache,store,registry,*,execute=False,permit=None,budget=None):
    if type(budget) is not Budget or execute is not True or CFG.get('approved') is not True or CFG['authorized_requests']!=SLOTS:
        raise PermissionError('V4-B requires measured budget and explicit launch.')
    require(permit==fingerprint() and type(store) is GitHubVault and CFG['id']==PLAN,'Release mismatch')
    import torch
    from transformers import AutoModelForCausalLM
    budget.check()
    hw=require_a100(torch.cuda)
    tasks,vocabs,checked=prepare(folder,cache)
    journal=Journal(store,registry)
    keys=[dict(model=t['model'],arm=t['arm'],doc=t['document'],window=t['window'],span=t['span'],
         revision=CFG['assets'][t['model']]['revision'],text_hash=t['text_hash'],input_tokens=len(t['ids']),
         message=t['request_hash'],input_digest=sha(canonical(t['ids']))) for t in tasks]
    journal.bind(dict(plan=PLAN,hardware=hw,protocol=permit,keys=keys,validation=VALIDATION,
                      runtime=checked['runtime'],snapshots=checked['snapshots']))
    torch.manual_seed(1701)
    active=model=None
    for i,t in enumerate(tasks):
        m=t['model']
        pending=names(i)[1] not in journal.inventory
        if pending: budget.check()
        if pending and m!=active:
            del model
            torch.cuda.empty_cache()
            model=AutoModelForCausalLM.from_pretrained(str(Path(cache)/m),local_files_only=True,
                trust_remote_code=False,use_safetensors=True,dtype=torch.bfloat16,
                attn_implementation=CFG['decoder']['attention'][m]).to('cuda').eval()
            require(model.dtype==torch.bfloat16,'Precision changed')
            active=m
        if pending: budget.check()
        out=journal.once(i,keys[i],lambda:budget.record(generate_one(model,vocabs[m],t,2048)))
        require(out['stop']!='exception','Review interrupted attempt')
        print(m,t['arm'],i+1,SLOTS,out['stop'])
    return journal
