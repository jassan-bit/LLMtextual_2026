"""Local validation only. Put public weights/tokenizer in tokcache/B1. Raw outputs stay in data/."""
from .common import *
from extraction import prompt, validate
from .tokens import chat
import os, time, datetime, resource, platform
cfg=json.loads((PRO/'pilot_e1.json').read_text())
def sha(s):return sha256(s.encode()).hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='milliseconds')
def rawdocs():
    manifest=read(PRO/'split_manifest.csv').set_index('stage')
    fp=SPL/'validation.csv'
    assert digest(fp)==manifest.loc['validation','sha256']
    inp=RAW/'corpus_btc_v1.csv'
    assert digest(inp) in (PRO/'input_hashes.sha256').read_text()
    ids=read(fp).set_index('id_version')
    # Filter by version identifier before using any text.
    seen={}
    with inp.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            k=r['id_version']
            if k not in ids.index: continue
            assert r['uso_texto']=='texto_academico' and r['idioma']=='en' and r['fuente_id']=='OP'
            assert r['sha256_version_textual']==ids.loc[k,'sha256_version_textual']
            seen[k]=numbered(r['titular'],r['texto_entregado'])
    assert set(seen)==set(ids.index) and len(seen)==cfg['n']
    return ids,seen
def make_plan(mid,t):
    ids,docs=rawdocs();table=read(TAB/'segments.csv').query("particion=='validation'")
    assert set(table.version)==set(ids.index)
    task=[]
    for r in table.itertuples():
        doc=docs[r.version]
        assert len(doc)==1+r.oraciones
        for wi,span in enumerate(r.rangos.split(),1):
            lo,hi=map(int,span.split('-'))
            src={k:doc[k] for k in ['T000']+list(doc)[lo:hi+1]}
            rendered=chat(mid,t,prompt(src))
            s=t.encode(rendered,add_special_tokens=False)
            assert len(s)+cfg['output_limit']<=read(PRO/'tokenizers.csv').set_index('id').loc[mid,'contexto']
            task.append(dict(version=r.version,group=ids.loc[r.version,'group_id'],stage='validation',window=wi,
                span=span,nwindows=r.ventanas,text_hash=ids.loc[r.version,'sha256_version_textual'],request_hash=sha(rendered),
                input_tokens=len(s),context='T000 + '+span,ids=s,source=src))
    task.sort(key=lambda x:(x['input_tokens'],x['version'],x['window']))
    control=[x for x in task if x['nwindows']==1][:3]
    rest=[x for x in task if x not in control]
    return [control]+[rest[i:i+cfg['max_batch']] for i in range(0,len(rest),cfg['max_batch'])]+[control]
def run(mid='B1'):
    import torch, transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
    if mid not in cfg['enabled']:raise ValueError('Model absent from enabled validation plan')
    d=ROOT/'tokcache'/mid
    m=read(PRO/'tokenizers.csv').set_index('id').loc[mid]
    for fn,col in [('tokenizer.json','sha256_json'),('tokenizer_config.json','sha256_config')]:
        assert digest(d/fn)==m[col]
    assert json.loads((d/'meta.json').read_text())['sha']==m.revision
    torch.set_num_threads(cfg['threads']);torch.set_num_interop_threads(1)
    torch.manual_seed(SEED)
    t=AutoTokenizer.from_pretrained(str(d),local_files_only=True,trust_remote_code=False,padding_side='left')
    assert sha(t.chat_template)==m.sha256_plantilla
    batches=make_plan(mid,t)
    target=RAW/('val_'+mid+'.jsonl')
    meta=dict(model=mid,model_id=m.modelo,revision=m.revision,device='CPU',precision='BF16',seed=SEED,
        template_sha256=m.sha256_plantilla,prompt_sha256=digest(PRO/cfg['prompt']),protocol_sha256=digest(PRO/'pilot_e1.json'),
        torch=torch.__version__,transformers=transformers.__version__,python=platform.python_version(),threads=torch.get_num_threads(),
        hardware=next((l.split(':')[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),'ND'),
        temperature=None,top_p=None,sampling=False,repetition_penalty=1.,max_new_tokens=1024,examples=0,elapsed_cost=None)
    from hashlib import file_digest
    with open(d/'model.safetensors','rb') as weights:meta['weights_sha256']=file_digest(weights,'sha256').hexdigest()
    print('weights sha256',meta['weights_sha256'],utc(),flush=True)
    model=AutoModelForCausalLM.from_pretrained(str(d),dtype=torch.bfloat16,local_files_only=True,
              trust_remote_code=False,use_safetensors=True,attn_implementation='sdpa').eval()
    stops=model.generation_config.eos_token_id
    if not isinstance(stops,list):stops=[stops]
    meta['stop_ids']=stops
    config=GenerationConfig(do_sample=False,num_beams=1,max_new_tokens=1024,eos_token_id=stops,
               pad_token_id=t.pad_token_id,bos_token_id=t.bos_token_id,repetition_penalty=1.,use_cache=True)
    done={json.loads(line)['batch'] for line in target.read_text().splitlines()} if target.exists() else set()
    for bi,batch in enumerate(batches,1):
        if bi in done:continue
        x=t.pad([dict(input_ids=z['ids']) for z in batch],padding=True,return_tensors='pt',verbose=False)
        start=utc();tic=time.perf_counter()
        print('start',bi,len(batch),x.input_ids.shape,start,flush=True)
        with torch.inference_mode():
            ys=model.generate(input_ids=x.input_ids,attention_mask=x.attention_mask,generation_config=config)
        duration=time.perf_counter()-tic
        log=[]
        for a,y in zip(batch,ys[:,x.input_ids.size(1):].tolist()):
            k=next((i+1 for i,v in enumerate(y) if v in stops),len(y))
            eos=y[k-1] in stops
            raw=t.decode(y[:k-int(eos)],skip_special_tokens=False,clean_up_tokenization_spaces=False)
            try: verdict=validate(raw,a['source'])
            except ValueError:verdict=None
            rec={key:v for key,v in a.items() if key not in ['source','ids']}
            rec.update(meta,batch=bi,batch_n=len(batch),batch_sec=round(duration,6),utc=start,run='control' if bi==len(batches) else 'main',
                output_tokens=k,stop='EOS' if eos else 'límite',raw=raw,output_hash=sha(raw),rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                retries=0,transport='ok',review=verdict)
            log.append(json.dumps(rec,ensure_ascii=False))
        with target.open('a') as out:out.write('\n'.join(log)+'\n')
        print('end',bi,round(duration,2),[json.loads(l)['output_tokens'] for l in log],utc(),flush=True)
if __name__=='__main__':run()
