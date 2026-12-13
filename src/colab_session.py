"""E1 two-arm replication. Use ephemeral Colab storage for restricted artifacts."""
import json, re, time, os, hashlib, gc
from collections import Counter,defaultdict
from pathlib import Path
from datetime import datetime, timezone
from .common import PRO, ROOT, TAB, SPL, read, SEED
from .route63_colab import (sha,file_hash,dry,local_snapshot,requests_for,record,approved,
                             LIMIT,SPECS,FORMAT)
from .route63 import consolidate,diagnose

PLAN='E1-COLAB-VALIDACION-01'
ARMS=('original','compact')
SCOPE=('B1','B2','B3')
VALIDATION='2a0a757c53b95f2e0cb938ca4033655b786bfb03c31c3c4cb32748cc9ee42ff6'
N=29

def data(folder):
    folder=Path(folder).resolve()
    if folder.is_relative_to(ROOT):raise ValueError('Use an isolated folder outside the repository')
    f=folder/'validation_17.json'
    if file_hash(f)!=VALIDATION:raise ValueError('Wrong validation subset')
    known=json.loads((PRO/'preregistration.json').read_text())['sha256']
    for rel in ['protocol/splits/validation.csv','protocol/extraction.schema.json',
                'protocol/tokenizers.csv','protocol/prompt_v2.txt','protocol/input_hashes.sha256']:
        if file_hash(ROOT/rel)!=known[rel]:raise ValueError(rel)
    docs=json.loads(f.read_text())
    refs=read(SPL/'validation.csv').set_index('id_version',verify_integrity=True)
    if set(refs.index)!=set(docs) or len(docs)!=17:raise ValueError('validation only')
    return refs,docs

def selected(mids):
    if not mids or len(set(mids))!=len(mids) or not set(mids)<=set(SCOPE):
        raise ValueError('Only distinct B1, B2, B3')
    return [k for k in SCOPE if k in mids]

def access(mids,token=None):
    """Only the pinned release is eligible. No terms are accepted by code."""
    from huggingface_hub import HfApi,hf_hub_url,get_hf_file_metadata
    info={}
    for mid in selected(mids):
        spec=SPECS.loc[mid]
        auth=False if mid=='B1' else token
        if mid!='B1' and not auth:
            print(mid,'pendiente de HF_TOKEN',flush=True)
            continue
        try:
            obj=HfApi().model_info(spec.modelo,revision=spec.revision,files_metadata=True,token=auth)
            if obj.sha!=spec.revision:raise ValueError('Revision')
            files={f.rfilename:f for f in obj.siblings if re.fullmatch(
                r'(model(-[0-9]+-of-[0-9]+)?\.safetensors|model\.safetensors\.index\.json|'
                r'config\.json|generation_config\.json|tokenizer(_config)?\.json|tokenizer\.model|'
                r'special_tokens_map\.json|chat_template\.jinja|added_tokens\.json|merges\.txt|vocab\.json)',f.rfilename)}
            weights=[k for k in files if k.endswith('.safetensors')]
            if not weights or 'tokenizer.json' not in files:raise ValueError('Missing assets')
            for k in ['tokenizer.json',weights[0]]:
                meta=get_hf_file_metadata(hf_hub_url(spec.modelo,k,revision=spec.revision),token=auth)
                if meta.commit_hash!=spec.revision:raise ValueError('Remote revision')
            info[mid]=files
            print(mid,'acceso comprobado',spec.revision[:12],flush=True)
        except Exception as e:
            print(mid,'sin acceso verificado',type(e).__name__,getattr(getattr(e,'response',None),'status_code',''),flush=True)
    return info

def snapshot(mid,files,token,cache,weights=False):
    from huggingface_hub import hf_hub_download
    spec=SPECS.loc[mid]
    base=Path(cache)/mid
    base.mkdir(exist_ok=True,parents=True)
    hashes={}
    for name,descriptor in sorted(files.items()):
        if not weights and name.endswith('.safetensors'):continue
        target=base/name
        if not target.is_file():
            origin=hf_hub_download(spec.modelo,name,revision=spec.revision,token=(False if mid=='B1' else token))
            try:os.link(Path(origin).resolve(),target)
            except OSError:
                import shutil
                shutil.copyfile(origin,target)
        digest=file_hash(target)
        if descriptor.lfs is not None:
            if descriptor.lfs.sha256!=digest:raise ValueError('LFS checksum: '+name)
        else:
            raw=target.read_bytes()
            if hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest()!=descriptor.blob_id:
                raise ValueError('Git checksum: '+name)
        hashes[name]=digest
    if weights:
        (base/'manifest.json').write_text(json.dumps(dict(model_id=spec.modelo,revision=spec.revision,
            access_confirmed=True,sha256=hashes),sort_keys=True))
        return local_snapshot(cache,mid)
    return base

def claim(dest):
    """Reserve one attempt before the model call, even if a runtime disconnects."""
    if dest.exists() or dest.with_suffix('.partial').exists():raise ValueError('Previous attempt')
    with dest.with_suffix('.attempt').open('x') as f:
        f.write(datetime.now(timezone.utc).isoformat())
        f.flush()
        os.fsync(f.fileno())

def evaluate_windows(windows):
    if len(windows)!=N or len({(w['id'],w['window']) for w in windows})!=N:raise ValueError('Window alignment')
    by_doc=defaultdict(list)
    reasons=Counter()
    count=Counter()
    for w in windows:
        a=diagnose(w['raw'],w['source'])
        by_doc[w['id']].append(w)
        reasons[a['reason']]+=1
        count.update(dict(valid=int(a['reason']=='válida'),schema=int(a['schema'] is True),
                     syntax=int(a['syntax']),limit=int(w['stop']=='límite'),tokens_in=w['input_tokens'],
                     tokens_out=w['output_tokens'],citations=a.get('citations',0),seconds=w['seconds']))
    if len(by_doc)!=17:raise ValueError('Document count')
    documents=[consolidate(v) for v in by_doc.values()]
    count['valid_docs']=sum('⊥' not in r['grades'] for r in documents)
    counts={k:(round(v,4) if isinstance(v,float) else v) for k,v in count.items()}
    return dict(windows=N,documents=17,**counts,reasons=dict(reasons),S=None,micro_F1=None,cost=None)

def require_a100(cuda):
    """Approved hardware for this run. Keep dry token counting available on CPU."""
    if not cuda.is_available():
        raise RuntimeError('Sin GPU activa. El piloto queda pendiente de una A100.')
    name=cuda.get_device_name(0)
    if not re.search(r'(?<![A-Z0-9])A100(?![A-Z0-9])',name.upper()):
        raise RuntimeError('GPU distinta de A100: '+name+'. Sin generación. Liberar la sesión en Colab.')
    if not cuda.is_bf16_supported():
        raise RuntimeError('Se requiere BF16 para esta corrida.')
    return name

def launch(permit,private,cache,mids=SCOPE,token=None,execute=False,ledger=None):
    approved(permit)
    if execute is True:
        import torch
        require_a100(torch.cuda)
    private=Path(private).resolve()
    cache=Path(cache).resolve()
    if cache.is_relative_to(private) or cache.is_relative_to(ROOT):raise ValueError('Separate ephemeral weight directory')
    refs,docs=data(private)
    keys=selected(mids)
    info=access(keys,token)
    if not info:return {}
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM,GenerationConfig
    tasks={};tokenizers={}
    for mid,files in info.items():
        base=snapshot(mid,files,token,cache)
        tok=AutoTokenizer.from_pretrained(str(base),local_files_only=True,trust_remote_code=False)
        if not tok.chat_template or (mid=='B1' and sha(tok.chat_template)!=SPECS.loc[mid,'sha256_plantilla']):
            raise ValueError('Template mismatch')
        tokenizers[mid]=tok
        for arm in ARMS:
            items=requests_for(tok,mid,refs,docs,arm)
            tasks[mid,arm]=items
            print('Plan',mid,arm,len(items),'entradas',sum(t['input_tokens'] for t in items),
                  'pico',max(t['input_tokens'] for t in items),flush=True)
    keys_by_arm=[[(t['id'],t['window'],t['span']) for t in seq] for seq in tasks.values()]
    if len(keys_by_arm)>6 or any(seq!=keys_by_arm[0] or len(seq)!=N for seq in keys_by_arm):
        raise ValueError('Different cases')
    if execute is not True:return {str(k):len(v) for k,v in tasks.items()}
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():raise ValueError('GPU BF16 required')
    if ledger is None:raise ValueError('GitHub ledger required')
    props=torch.cuda.get_device_properties(0)
    out=private/'results'/PLAN
    out.mkdir(parents=True,exist_ok=True)
    summary={}
    for mid,files in info.items():
        spec=SPECS.loc[mid]
        pending=[arm for arm in ARMS if ledger.pending(mid,arm)]
        if not pending:continue
        path=snapshot(mid,files,token,cache,weights=True)
        tok=tokenizers[mid]
        model=None
        for arm in pending:
            ledger.reserve(mid,arm)
            loc=out/arm/mid
            loc.mkdir(parents=True,exist_ok=True)
            meta=dict(plan=PLAN,arm=arm,model=mid,model_id=spec.modelo,revision=spec.revision,
                stage='validation',seed=SEED,limit=LIMIT,greedy=True,examples=0,precision='BF16',batch_size=1,
                segments=file_hash(TAB/'segments.csv'),format_hash=file_hash(FORMAT) if arm=='compact' else None,
                program=file_hash(__file__),hardware=props.name,device_bytes=props.total_memory,versions=dry()['versions'],
                snapshot=file_hash(path/'manifest.json'),template=sha(tok.chat_template),prompt_hash=file_hash(PRO/'prompt_v2.txt'))
            rows=[]
            for t in tasks[mid,arm]:
                key=dict(meta,**{k:v for k,v in t.items() if k not in ('source','ids')})
                dest=loc/(t['id']+'-'+str(t['window'])+'.json')
                value=record(dest,key)
                if value is None:
                    if model is None:
                        torch.manual_seed(SEED)
                        model=AutoModelForCausalLM.from_pretrained(str(path),local_files_only=True,
                              trust_remote_code=False,use_safetensors=True,dtype=torch.bfloat16,
                              attn_implementation=('eager' if mid=='B3' else 'sdpa')).to('cuda').eval()
                        model.requires_grad_(False)
                        stop=model.generation_config.eos_token_id
                        stops=stop if isinstance(stop,list) else [stop]
                        if not stops or None in stops:raise ValueError('Missing stop ids')
                        cfg=GenerationConfig(do_sample=False,num_beams=1,max_new_tokens=LIMIT,eos_token_id=stops,
                             pad_token_id=tok.pad_token_id if tok.pad_token_id is not None else stops[0],
                             repetition_penalty=1.0,use_cache=True)
                    x=torch.tensor([t['ids']],device='cuda')
                    torch.cuda.reset_peak_memory_stats()
                    claim(dest)
                    tic=time.perf_counter()
                    with torch.inference_mode():
                        ids=model.generate(input_ids=x,attention_mask=torch.ones_like(x),
                            generation_config=cfg)[0,len(t['ids']):].tolist()
                    seconds=time.perf_counter()-tic
                    eos=bool(ids and ids[-1] in stops)
                    raw=tok.decode(ids[:-1] if eos else ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
                    value=record(dest,key,dict(raw=raw,seconds=seconds,output_tokens=len(ids),stop='EOS' if eos else 'límite',
                        utc=datetime.now(timezone.utc).isoformat(),peak_bytes=torch.cuda.max_memory_allocated(),
                        stop_ids=stops,cost=None,retries=0))
                rows.append(dict(t,**value))
                if len(rows) in (1,5,10,15,20,25,N):print(mid,arm,len(rows),'/',N,flush=True)
            result=evaluate_windows(rows)
            result.update(model=mid,revision=spec.revision,arm=arm,gpu=props.name,peak_bytes=max(t['peak_bytes'] for t in rows))
            name=mid+'_'+arm
            (out/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2))
            ledger.finish(mid,arm,result,rows)
            summary[name]=result
            print(name,'válidas',result['valid'],'de 29',flush=True)
        del model
        gc.collect()
        torch.cuda.empty_cache()
    return summary
