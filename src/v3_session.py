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
    check_panel(out)
    return out


def check_panel(checks):
    require(set(checks)==set(SCOPE),'Panel changed')
    for mid,item in checks.items():
        expected=CONFIG['assets'][mid]
        require(all(item[k]==expected[k] for k in ('revision','input_digest','input_tokens')),
                'Prompt or tokenizer drift')
        require(item['calls']==0 and item['windows']==29 and item['independent_windows']==145
                and all(item[f'fits_{cap}']==item[f'demo_{cap}']==29 for cap in CAPS)
                and [item[f'stress_{cap}'] for cap in CAPS]==[0,29,29]
                and [item[f'extreme_{cap}'] for cap in CAPS]==[0,0,29], 'CPU controls changed')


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


def runtime_lock():
    from importlib.metadata import version
    import platform
    want=CONFIG['runtime']
    actual={k:platform.python_version() if k=='python' else version(k) for k in want}
    require(actual==want,'Environment differs from pinned Colab build')
    return actual


def snapshots(cache):
    from .route63_colab import local_snapshot
    folders={}
    for m,asset in CONFIG['assets'].items():
        require(file_hash(Path(cache)/m/'manifest.json')==asset['snapshot'],'Unpinned snapshot')
        folders[m]=local_snapshot(Path(cache),m)
    return folders


def verify_release(private,cache):
    """No model loading. Check every asset byte, template, token count and version."""
    env=runtime_lock()
    folders=snapshots(cache)
    probes=preflight(private,cache)
    return dict(runtime=env,snapshots={m:file_hash(p/'manifest.json') for m,p in folders.items()},
                probes=probes,calls=0)


def measure(guard,ids,source,error=None):
    """Retain the actual generation, including a prefix when a decoder fails."""
    from .route63 import diagnose, parse
    eos=bool(ids and ids[-1] in guard.stops)
    raw=guard.vocab.native(ids[:-1] if eos else ids)
    try:
        parse(raw)
        syntax=True
    except (ValueError,TypeError,RecursionError):
        syntax=False
    reason=None
    try:
        out=guard.result(ids)
    except (ValueError,UnicodeError,RecursionError):
        out=dict(raw=raw,token_ids=ids,output_tokens=len(ids),complete=False,records=None,
                 flags=['decoder_failure'],automatic_pass=False,stop='EOS' if eos else 'limit',
                 changed_argmax=guard.forced,budget_steps=len(guard.state.alarms))
        reason='decoder_failure'
    rec=out['records']
    audit=diagnose(canonical(rec),source) if rec else {}
    if error or not eos:
        out['complete']=out['automatic_pass']=False
        if error:
            out['stop']='exception'
            out['flags'].append('generation_exception')
        elif 'unfinished' not in out['flags']:
            out['flags'].append('no_eos')
    episodes=[e for r in rec or [] for e in r['episodes']]
    counts=Counter(guard.token_dims)
    require(sum(counts.values())==len(ids),'Lost token attribution')
    return dict(**out,syntax=syntax,schema=bool(audit.get('schema')),
                reason=error or reason or audit.get('reason','unfinished'),output_sha256=sha(raw),
                literal=audit.get('literal'),citations=sum(len(e['quotes']) for e in episodes),
                duplicate_episodes=sum(len(a['episodes'])-len(set(map(canonical,a['episodes'])))
                                       for a in rec or []),
                semantic_support=None,token_counts={k:counts[k] for k in ORDER},
                changed_positions=guard.interventions,pressure_positions=sorted(guard.state.alarms))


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
    output=measure(guard,ids,t['source'],error)
    return dict(**output,seconds=elapsed,peak_bytes=torch.cuda.max_memory_allocated(),
                trace_only=bool(error),stop_ids=stops,utc=datetime.now(timezone.utc).isoformat(),retries=0)


def release_gate(permit,release):
    # The tracked baseline stays disabled. A separate post-consent release is
    # required, with a digest of the single private registry and the pinned kit.
    if (not isinstance(release,dict) or release.get('approved') is not True
        or release.get('plan')!=PLAN or release.get('maximum')!=87
        or permit!=f'AUTORIZO {PLAN} A100 HASTA 87'
        or CONFIG['approved'] or CONFIG['automatic_generation']):
        raise PermissionError('New explicit approval and private release required')
    import re
    for field in ('registry','kit','runner','settings'):
        require(re.fullmatch('[0-9a-f]{64}',release[field]),'Invalid release binding')
    require(file_hash(__file__)==release['runner'] and file_hash(SETTINGS)==release['settings'],
            'Modified code or configuration')
    require(CONFIG['id']==PLAN and CONFIG['models']==list(SCOPE) and
            CONFIG['max_new_tokens']==2048 and CONFIG['max_requests']==87 and
            CONFIG['retries']==0 and CONFIG['device']=='A100' and
            CONFIG['precision']=='BF16' and CONFIG['seed']==1701,'Invalid scope')


def run(private, cache, persistent, *, execute=False, permit=None, release=None):
    """Only an encrypted GitHub journal is eligible."""
    if execute is False: return preflight(private,cache)
    if execute is not True: raise PermissionError('Explicit opt-in required')
    release_gate(permit,release)
    from .v3_custody import Journal, GitHubVault
    require(isinstance(persistent,GitHubVault) and CONFIG['custody']=='github_aes256gcm_v1',
            'Encrypted GitHub archive required')
    journal=Journal(persistent,release['registry'])
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer
    from . import structured_v3
    hw=require_a100(torch.cuda)
    cap=CONFIG['max_new_tokens']
    verified=verify_release(private,cache)
    vocab,tasks={},[]
    for m in SCOPE:
        tok=AutoTokenizer.from_pretrained(str(Path(cache)/m),local_files_only=True,
                                          trust_remote_code=False,use_fast=True)
        vocab[m]=Vocabulary(tok,m)
        subset=list(tasks_for(tok,m,private))
        require(sha(''.join(x['request_hash'] for x in subset))==CONFIG['assets'][m]['input_digest'],
                'Input identity changed')
        tasks.extend(subset)
    spec=dict(plan=PLAN,code=file_hash(__file__),grammar=file_hash(structured_v3.__file__),
              setup=file_hash(SETTINGS),validation=VALIDATION,release=release,hardware=hw,
              runtime=verified['runtime'],snapshots=verified['snapshots'])
    keys=[dict(model=t['model'],revision=CONFIG['assets'][t['model']]['revision'],
               doc=t['document'],window=t['window'],span=t['span'],input_tokens=len(t['ids']),
               text_hash=t['text_hash'],input_ids_sha256=sha(canonical(t['ids'])),
               message=t['request_hash'],protocol=sha(canonical(spec))) for t in tasks]
    require(len(keys)==87 and len({(k['model'],k['doc'],k['window']) for k in keys})==87,
            'Panel changed')
    journal.bind(dict(**spec,keys=keys))
    torch.manual_seed(1701)
    active=None
    model=None
    for i,t in enumerate(tasks):
        m=t['model']
        from .v3_custody import names
        if names(i)[1] not in journal.inventory and m!=active:
            del model
            torch.cuda.empty_cache()
            model=AutoModelForCausalLM.from_pretrained(str(Path(cache)/m),local_files_only=True,
                  trust_remote_code=False,use_safetensors=True,dtype=torch.bfloat16,
                  attn_implementation=CONFIG['decoder']['attention'][m]).to('cuda').eval()
            require(model.dtype==torch.bfloat16,'Precision changed')
            active=m
        result=journal.once(i,keys[i],lambda:generate_one(model,vocab[m],t,cap))
        print('E1 V3',m,i+1,'/ 87',result['stop'],result['output_tokens'],flush=True)
    return journal
