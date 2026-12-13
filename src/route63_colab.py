"""Offline by default. Import and dry checks touch neither accelerators nor model hubs."""
import csv
import hashlib
import importlib.metadata as metadata
import json
import os
import platform
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from .common import ROOT, PRO, SPL, TAB, read, numbered, SEED
from .route63 import diagnose
from extraction import prompt

FORMAT=PRO/'route63/format_en.txt'
SPECS=read(PRO/'tokenizers.csv').iloc[:3].set_index('id')
AUTH='AUTORIZADO E1 RUTA 6.3'
PLAN='E1-P4-EXPLORATORIO-01'
LIMIT=1024


def sha(text):return hashlib.sha256(text.encode()).hexdigest()


def file_hash(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def dry():
    versions={}
    for k in ['numpy','torch','transformers','tokenizers','jsonschema']:
        try:versions[k]=metadata.version(k)
        except metadata.PackageNotFoundError:versions[k]=None
    return dict(plan=PLAN,mode='sin inferencia',versions=versions,python=platform.python_version(),
                seed=SEED,output=LIMIT,free_disk_GB=round(shutil.disk_usage('.').free/1e9,2),
                models=SPECS[['modelo','revision','acceso','GB_16','contexto']].to_dict('index'))


def approved(token):
    if token!=AUTH:raise PermissionError('Esperar confirmación expresa de Jassan')


def local_snapshot(directory,mid):
    """A custodian supplies the trusted manifest separately, after licensing."""
    d=Path(directory)/mid
    spec=SPECS.loc[mid]
    meta=json.loads((d/'manifest.json').read_text())
    if (meta['model_id'],meta['revision'],meta['access_confirmed'])!=(spec.modelo,spec.revision,True):
        raise ValueError('No authorized revision')
    assets=meta['sha256']
    paths={p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file() and p!=d/'manifest.json'}
    if set(assets)!=paths or not {'tokenizer.json','tokenizer_config.json','config.json'}<=paths:
        raise ValueError('Incomplete local manifest')
    if not any(k.endswith('.safetensors') for k in paths):raise FileNotFoundError('Local weights required')
    for k,h in assets.items():
        if not (d/k).resolve().is_relative_to(d.resolve()) or file_hash(d/k)!=h:raise ValueError('Checksum '+k)
    if mid=='B1':
        for fn,val in [('tokenizer.json',spec.sha256_json),('tokenizer_config.json',spec.sha256_config),
                       ('model.safetensors','dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee')]:
            if assets.get(fn)!=val:raise ValueError('B1 changed')
    return d


def load_docs(corpus):
    known=json.loads((PRO/'preregistration.json').read_text())['sha256']
    for rel in ['protocol/splits/validation.csv','protocol/input_hashes.sha256','protocol/tokenizers.csv',
                'protocol/prompt_v2.txt','protocol/extraction.schema.json']:
        if file_hash(ROOT/rel)!=known[rel]:raise ValueError('Changed '+rel)
    expected=next(s.split()[0] for s in (PRO/'input_hashes.sha256').read_text().splitlines() if s.endswith('data/corpus_btc_v1.csv'))
    if file_hash(corpus)!=expected:raise ValueError('Corpus hash')
    refs=read(SPL/'validation.csv').set_index('id_version',verify_integrity=True)
    docs={}
    with open(corpus,encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            k=row['id_version']
            if k not in refs.index:continue
            if k in docs or row['uso_texto']!='texto_academico' or row['idioma']!='en' or row['fuente_id']!='OP':
                raise ValueError('Source restriction or duplicate')
            if row['sha256_version_textual']!=refs.loc[k,'sha256_version_textual']:raise ValueError('Wrong document')
            docs[k]=numbered(row['titular'],row['texto_entregado'])
    if set(docs)!=set(refs.index) or len(docs)!=17:raise ValueError('Validation cohort')
    return refs,docs


def render(src,condition):
    if condition not in ('original','compact'):raise ValueError('Unknown arm')
    msg=prompt(src)
    return (FORMAT.read_text().strip()+'\n\n'+msg) if condition=='compact' else msg


def requests_for(tok,mid,refs,docs,condition):
    spans=read(TAB/'segments.csv').query("particion=='validation'")
    tasks=[]
    if set(spans.version)!=set(docs) or len(spans)!=len(docs):raise ValueError('Span keys')
    for row in spans.itertuples():
        src=docs[row.version]
        end=1
        for n,span in enumerate(row.rangos.split(),1):
            a,b=map(int,span.split('-'))
            if not a==end or b<a or b>=len(src) or (n>1 and b==a):raise ValueError('Span coverage')
            end=b
            fragment={x:src[x] for x in ['T000']+list(src)[a:b+1]}
            content=render(fragment,condition)
            message=tok.apply_chat_template([dict(role='user',content=content)],tokenize=False,add_generation_prompt=True)
            tokens=tok.encode(message,add_special_tokens=False)
            cap=min(int(SPECS.loc[mid,'contexto']),int(tok.model_max_length))
            if len(tokens)+LIMIT>cap:raise ValueError('Rebuild shared windows for all arms before generation')
            tasks.append(dict(id=row.version,group=refs.loc[row.version,'group_id'],window=n,span=span,
                text_hash=refs.loc[row.version,'sha256_version_textual'],request_hash=sha(message),
                input_tokens=len(tokens),ids=tokens,source=fragment))
        if end!=len(src)-1:raise ValueError('Lost sentences')
    if len(tasks)!=29:raise ValueError('Revalidate window count')
    return tasks


def record(path,key,create=None):
    """One batch = one window. Never overwrite or silently resume a changed experiment."""
    path=Path(path)
    def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':'))
    if path.exists():
        envelope=json.loads(path.read_text(encoding='utf8'))
        payload=envelope['payload']
        if sha(canonical(payload))!=envelope['sha256'] or payload['identity']!=key:
            raise ValueError('Invalid checkpoint')
        if sha(payload['raw'])!=payload['output_hash']:raise ValueError('Output hash')
        return payload
    if create is None:return None
    payload=dict(create,identity=key,output_hash=sha(create['raw']))
    tmp=path.with_suffix('.partial')
    with tmp.open('x',encoding='utf8') as f:
        f.write(canonical(dict(payload=payload,sha256=sha(canonical(payload)))))
        f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
    return record(path,key)


def run(token,private,selected=('B1',),condition='compact',execute=False):
    approved(token)
    if not selected or len(set(selected))!=len(selected) or not set(selected)<=set(SPECS.index):
        raise ValueError('Select distinct E1 references')
    private=Path(private).resolve()
    if not (private/'PRIVATE_PERSISTENT').is_file() or private.is_relative_to(ROOT):
        raise ValueError('Confirm restricted persistent folder outside checkout')
    os.environ['HF_HUB_OFFLINE']='1'
    os.environ['TRANSFORMERS_OFFLINE']='1'
    from transformers import AutoTokenizer
    refs,docs=load_docs(private/'corpus_btc_v1.csv')
    plan={};manifest={}
    for mid in selected:
        d=local_snapshot(private/'models',mid)
        tok=AutoTokenizer.from_pretrained(str(d),local_files_only=True,trust_remote_code=False)
        if not tok.chat_template:raise ValueError('Missing native template')
        if mid=='B1' and sha(tok.chat_template)!=SPECS.loc[mid,'sha256_plantilla']:raise ValueError('Changed B1 chat')
        tasks=requests_for(tok,mid,refs,docs,condition)
        plan[mid]=(d,tok,tasks)
        manifest[mid]=dict(n=len(tasks),input=sum(t['input_tokens'] for t in tasks),peak=max(t['input_tokens'] for t in tasks),
                           max_out=LIMIT*len(tasks),files=file_hash(d/'manifest.json'),template=sha(tok.chat_template))
    if not execute:return manifest
    if execute is not True:raise ValueError('Boolean activation only')
    import torch
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():raise RuntimeError('BF16 accelerator required')
    from transformers import AutoModelForCausalLM,GenerationConfig
    props=torch.cuda.get_device_properties(0)
    for mid,(d,tok,tasks) in plan.items():
        location=private/'results'/PLAN/condition/mid
        location.mkdir(parents=True,exist_ok=True)
        meta=dict(plan=PLAN,arm=condition,model=mid,model_id=SPECS.loc[mid,'modelo'],revision=SPECS.loc[mid,'revision'],
                  stage='validation',seed=SEED,limit=LIMIT,greedy=True,examples=0,precision='BF16',batch_size=1,
                  segments=file_hash(TAB/'segments.csv'),format_hash=file_hash(FORMAT) if condition=='compact' else None,
                  program=file_hash(__file__),hardware=props.name,device_bytes=props.total_memory,versions=dry()['versions'],
                  versions_selected=list(selected),snapshot=manifest[mid],prompt_hash=file_hash(PRO/'prompt_v2.txt'))
        todo=[]
        for item in tasks:
            key=dict(meta,**{k:v for k,v in item.items() if k not in ('source','ids')})
            path=location/(item['id']+'-'+str(item['window'])+'.json')
            if record(path,key) is None:todo.append((item,key,path))
        if not todo:continue
        torch.manual_seed(SEED)
        model=AutoModelForCausalLM.from_pretrained(str(d),local_files_only=True,trust_remote_code=False,
            use_safetensors=True,dtype=torch.bfloat16,attn_implementation='sdpa').to('cuda').eval()
        model.requires_grad_(False)
        stop=model.generation_config.eos_token_id
        stops=stop if isinstance(stop,list) else [stop]
        if not stops or None in stops:raise ValueError('Missing stop ids')
        cfg=GenerationConfig(do_sample=False,num_beams=1,max_new_tokens=LIMIT,eos_token_id=stops,
               pad_token_id=tok.pad_token_id if tok.pad_token_id is not None else stops[0],repetition_penalty=1.0,use_cache=True)
        for item,key,path in todo:
            x=torch.tensor([item['ids']],device='cuda')
            torch.cuda.reset_peak_memory_stats()
            tic=time.perf_counter()
            with torch.inference_mode():
                ids=model.generate(input_ids=x,attention_mask=torch.ones_like(x),generation_config=cfg)[0,len(item['ids']):].tolist()
            seconds=time.perf_counter()-tic
            eos=bool(ids and ids[-1] in stops)
            raw=tok.decode(ids[:-1] if eos else ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
            record(path,key,dict(raw=raw,seconds=seconds,output_tokens=len(ids),stop='EOS' if eos else 'límite',
                 utc=datetime.now(timezone.utc).isoformat(),peak_bytes=torch.cuda.max_memory_allocated(),
                 stop_ids=stops,cost=None,retries=0,status=diagnose(raw,item['source'])['reason']))
        del model
        torch.cuda.empty_cache()
    return manifest
