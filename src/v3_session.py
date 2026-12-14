"""V3 CPU probes, prospective execution and a durable create-only ledger.

Importing this module never loads weights, opens a network connection or starts
inference. A caller must supply the registered local inputs and a private ledger.
"""
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time

from .common import PRO, ROOT
from .colab_session import SCOPE, VALIDATION, data, require_a100
from .route63_colab import file_hash, SPECS, sha
from .structured_session import compact_inputs
from .structured_v2 import Vocabulary
from .structured_v3 import CAPS, ORDER, Guard, Wire, compact, expand, prompt

PLAN = 'E1-ESTRUCTURA-V3-01'
SETTINGS = PRO/'route63/structured_v3.json'
CONFIG = json.loads(SETTINGS.read_text())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)


def tasks_for(tok, mid, folder, independent=False):
    """Hold source spans fixed. A separate condition can cost 5x as many calls."""
    if mid not in SCOPE: raise ValueError('Unknown reference')
    refs,docs=data(folder)
    old=compact_inputs(mid,tok,refs,docs)
    for t in old:
        for order in (list(ORDER) if independent else [ORDER]):
            args={'date_string':'13 Dec 2026'} if mid=='B2' else {}
            message=tok.apply_chat_template([dict(role='user',content=prompt(t['source'],order))],
                        tokenize=False,add_generation_prompt=True,**args)
            ids=tok.encode(message,add_special_tokens=False)
            yield dict(model=mid, order=order, window=t['window'], document=t['id'],
                       source=t['source'], ids=ids,request_hash=sha(message),
                       old_hash=t['request_hash'], text_hash=t['text_hash'], span=t['span'])


def fixture(src):
    """Scripted control unrelated to source meaning. Never used at inference."""
    rec=json.loads((PRO/'demo.response.json').read_text())
    for r in rec:
        for ep in r['episodes']:
            ep['sentence_ids']=[next(k for k in src if k!='T000')]
    return compact(rec)


def stress(src, repeats=260):
    """Known, long control that is deliberately uninformative."""
    sid=next(k for k in src if k!='T000')
    return json.dumps([[d,'1','signal '*repeats,None,[['issuer','event','BTC','1',[sid]]]]
                       for d in ORDER],separators=(',',':'))


def accepts(vocab,ids,src,cap):
    state=Wire(src,cap)
    for token in ids:
        state=state.feed(vocab.pieces.get(token))
        if state is None: return False
    return state.action=='complete' and len(ids)+1<=cap


def cpu_check(mid,tok,private):
    """Test native message lengths and two scripted responses on the fixed spans."""
    vocab=Vocabulary(tok,mid)
    tasks=list(tasks_for(tok,mid,private))
    require(len(tasks)==29,'Panel')
    context=min(int(SPECS.at[mid,'contexto']),int(tok.model_max_length))
    sums=Counter()
    for t in tasks:
        src=t['source']
        for tag,raw in [('demo',fixture(src)),('stress',stress(src)),('extreme',stress(src,480))]:
            ids=tok.encode(raw,add_special_tokens=False)
            require(vocab.native(ids)==raw,'Tokenizer drift')
            expand(raw,src)
            sums[tag+'_tokens']+=len(ids)
            for cap in CAPS:
                sums[f'{tag}_{cap}']+=int(accepts(vocab,ids,src,cap))
        for cap in CAPS:
            sums[f'fits_{cap}']+=int(len(t['ids'])+cap<=context)
    separated=list(tasks_for(tok,mid,private,True))
    require(len(separated)==145 and sums['demo_2048']==29,'Probe mismatch')
    return dict(model=mid,revision=SPECS.at[mid,'revision'],windows=len(tasks),
                input_digest=sha(''.join(t['request_hash'] for t in tasks)),
                input_tokens=sum(len(t['ids']) for t in tasks),
                max_input=max(len(t['ids']) for t in tasks),
                separate_input=sum(len(t['ids']) for t in separated),
                independent_windows=len(separated),calls=0,**sums)


def preflight(private,cache,token=None,fetch=False):
    """Optional download of tokenizer files only. No model code or weights."""
    from transformers import AutoTokenizer
    cache=Path(cache)
    data(private)
    if fetch:
        from .colab_session import access,snapshot
        info=access(SCOPE,token)
        require(set(info)==set(SCOPE),'Access incomplete')
        for mid in SCOPE:
            snapshot(mid,info[mid],token,cache,weights=False)
    out={}
    for mid in SCOPE:
        folder=cache/mid
        if (folder/'manifest.json').exists():
            meta=json.loads((folder/'manifest.json').read_text())
            require(meta['model_id']==SPECS.at[mid,'modelo'] and meta['revision']==SPECS.at[mid,'revision'],
                    'Snapshot identity')
            for name in ['tokenizer.json','tokenizer_config.json']:
                require(meta['sha256'][name]==file_hash(folder/name),'Tokenizer hash')
        elif not fetch:
            raise ValueError('Local tokenizers require their original verified manifests')
        tok=AutoTokenizer.from_pretrained(str(folder),local_files_only=True,trust_remote_code=False,use_fast=True)
        out[mid]=cpu_check(mid,tok,private)
        print('CPU',json.dumps(out[mid],sort_keys=True),flush=True)
    return out


def write_once(path,obj):
    with Path(path).open('x',encoding='utf8') as f:
        f.write(canonical(obj))
        f.flush()
        os.fsync(f.fileno())


class Ledger:
    """Private folder on a single persistent filesystem, never a new folder on restart.

    One immutable slot per model and window. Uncertain attempts block the campaign.
    """
    def __init__(self,folder):
        base=Path(folder).resolve()
        require(not base.is_relative_to(ROOT) and (base/'PRIVATE_PERSISTENT').is_file(),
                'A private persistent directory outside the checkout is required')
        self.base=base/PLAN
        self.base.mkdir(mode=0o700,exist_ok=True)

    def bind(self,plan):
        f=self.base/'manifest.json'
        if not f.exists(): write_once(f,plan)
        require(f.read_text()==canonical(plan),'Changed manifest')

    def once(self,slot,key,generate):
        if slot not in range(87): raise ValueError('Scope')
        locked=json.loads((self.base/'manifest.json').read_bytes())['keys']
        require(len(locked)==87 and locked[slot]==key,'Slot identity mismatch')
        f=self.base/f'{slot:02d}.json'
        claim=f.with_suffix('.attempt')
        if f.exists():
            obj=json.loads(f.read_bytes())
            require(claim.is_file() and json.loads(claim.read_text())['key']==key and
                    obj['key']==key and obj['sha256']==sha(canonical(obj['payload'])),
                    'Corrupt or mismatched checkpoint')
            return obj['payload']
        if claim.exists() or f.with_suffix('.partial').exists():
            raise RuntimeError('Attempt interrupted. Manual audit required. Never retry automatically.')
        write_once(claim,dict(key=key,utc=datetime.now(timezone.utc).isoformat()))
        payload=generate()
        tmp=f.with_suffix('.partial')
        write_once(tmp,dict(key=key,sha256=sha(canonical(payload)),payload=payload))
        os.link(tmp,f)
        tmp.unlink()
        return payload

    def export(self,dest):
        """Only aggregate counts leave the private registry."""
        manifest=json.loads((self.base/'manifest.json').read_bytes())
        require(len(manifest['keys'])==87,'Incomplete panel')
        public=dict(plan=PLAN,manifest_digest=sha(canonical(manifest)),models={})
        for i,mid in enumerate(SCOPE):
            counts=Counter()
            for slot in range(29*i,29*i+29):
                require((self.base/f'{slot:02d}.json').is_file(),'Incomplete run')
                r=self.once(slot,manifest['keys'][slot],None)
                counts.update(attempts=1,complete=int(r['complete']),eligible=int(r['automatic_pass']),
                              flagged=int(bool(r['flags'])),tokens=r['output_tokens'])
            public['models'][mid]=dict(counts)
        write_once(dest,public)


def generate_one(model,vocab,t,limit):
    import torch
    from transformers import GenerationConfig
    stop=model.generation_config.eos_token_id
    stops=stop if isinstance(stop,list) else [stop]
    guard=Guard(vocab,t['source'],len(t['ids']),stops,limit,t['order'])
    pad=vocab.tok.pad_token_id
    cfg=GenerationConfig(do_sample=False,num_beams=1,max_new_tokens=limit,eos_token_id=stops,
                         pad_token_id=stops[0] if pad is None else pad,use_cache=True)
    x=torch.tensor([t['ids']],device='cuda')
    torch.cuda.reset_peak_memory_stats()
    start=time.perf_counter()
    with torch.inference_mode():
        ids=model.generate(input_ids=x,attention_mask=torch.ones_like(x),
                           generation_config=cfg,logits_processor=[guard])[0,len(t['ids']):].tolist()
    elapsed=time.perf_counter()-start
    try:
        output=guard.result(ids)
    except (ValueError,UnicodeError):
        output=dict(raw=vocab.native(ids[:-1] if ids and ids[-1] in stops else ids),
                    token_ids=ids,output_tokens=len(ids),complete=False,automatic_pass=False,
                    records=None,flags=['decoder_failure'])
    return dict(**output,seconds=elapsed,peak_bytes=torch.cuda.max_memory_allocated(),
                stop_ids=stops,utc=datetime.now(timezone.utc).isoformat(),retries=0)


def run(private, cache, persistent, *, execute=False, permit=None):
    """Future joint condition only. This release is locked even with a permit."""
    if not execute: return preflight(private,cache)
    if (execute is not True or CONFIG.get('approved') is not True or
        permit!=f'AUTORIZO {PLAN} A100 87' or CONFIG.get('id')!=PLAN):
        raise PermissionError('A new approval and locked release are required.')
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer
    from .route63_colab import local_snapshot
    from . import structured_v3
    require_a100(torch.cuda)
    cap=CONFIG['max_new_tokens']
    require(cap==2048 and CONFIG['max_requests']==87,'Unapproved budget')
    checks=preflight(private,cache)
    require(all(s['fits_2048']==29 for s in checks.values()),'Context overflow')
    vocab,folders,tasks={},{},[]
    for mid in SCOPE:
        folder=local_snapshot(Path(cache),mid)
        folders[mid]=folder
        tok=AutoTokenizer.from_pretrained(str(folder),local_files_only=True,trust_remote_code=False)
        vocab[mid]=Vocabulary(tok,mid)
        tasks.extend(tasks_for(tok,mid,private))
    spec=dict(code=file_hash(__file__),grammar=file_hash(structured_v3.__file__),
              setup=file_hash(SETTINGS),validation=VALIDATION,
              snapshots={k:file_hash(p/'manifest.json') for k,p in folders.items()})
    keys=[dict(model=t['model'],doc=t['document'],window=t['window'],message=t['request_hash'],
               protocol=sha(canonical(spec))) for t in tasks]
    require(len(keys)==87 and len(set(map(canonical,keys)))==87,'Panel changed')
    ledger=Ledger(persistent)
    ledger.bind(dict(**spec,keys=keys))
    torch.manual_seed(1701)
    active=None
    model=None
    for i,t in enumerate(tasks):
        def call():
            nonlocal active, model
            m=t['model']
            if m!=active:
                del model
                model=AutoModelForCausalLM.from_pretrained(str(folders[m]),local_files_only=True,
                           trust_remote_code=False,use_safetensors=True,dtype=torch.bfloat16,
                           attn_implementation='eager' if m=='B3' else 'sdpa').to('cuda').eval()
                active=m
            return generate_one(model,vocab[m],t,cap)
        ledger.once(i,keys[i],call)
    return ledger

