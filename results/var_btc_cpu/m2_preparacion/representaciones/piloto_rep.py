import os, time, hashlib, json, torch, transformers, numpy as np
from pathlib import Path
from audit import inspect
from tokenizer_audit import F,audit
from pooling import pool
from controles import controls
from transformers import AutoTokenizer,Qwen2Model

def check(b):
    if not b:raise ValueError('control del piloto')
for name,h in [('real.json','443a4a75c3bc6557f8bf57737d4a097c40d516eeda3acc34f2d28794b3c8a00a'),
               ('controles.py','ac1aaa11781915640c62a2714b14c642ae0a4c30c44cb292131cda7114099778'),
               ('criterio.py','3a139edfcb12086990589aa9e17f0f381b44d1a59b5bf06eed79dfef0b3fa58e')]:
    check(hashlib.sha256(Path(name).read_bytes()).hexdigest()==h)
check(os.environ['HF_HUB_OFFLINE']=='1' and not Path('vectores.npz').exists())
torch.manual_seed(1701)
torch.set_num_threads(5)
rev=audit()['revision']
check(inspect(F)['width']==1536)
tok=AutoTokenizer.from_pretrained(F,local_files_only=True,trust_remote_code=False)
tok.padding_side='right'
rows=json.loads(Path('real.json').read_text())
real=[r['title'] for r in rows]
art=[s for g in controls for pair in g for s in pair]
punct=[t[:-1] if t.endswith('.') else t+'.' for t in real]
check(len(real)==32 and len(art)==64 and all('2024-04-22'<=r['publish_date']<='2024-12-30' for r in rows))
model,info=Qwen2Model.from_pretrained(F,local_files_only=True,use_safetensors=True,dtype=torch.bfloat16,attn_implementation='sdpa',output_loading_info=True)
model.eval()
check(not info['missing_keys'] and not info['mismatched_keys'] and model.device.type=='cpu' and model.dtype==torch.bfloat16)
print('Modelo verificado',flush=True)
def embed(texts,extra=0):
    results=[]
    for j in range(0,len(texts),8):
        batch=texts[j:j+8]
        tokens=tok(batch,add_special_tokens=False,truncation=False)['input_ids']
        width=max(map(len,tokens))+extra
        check(width<=model.config.max_position_embeddings and min(map(len,tokens))>0)
        x=tok(batch,add_special_tokens=False,truncation=False,padding='max_length',max_length=width,return_tensors='pt')
        mask=x.attention_mask
        check(all(a[b.bool()].tolist()==c for a,b,c in zip(x.input_ids,mask,tokens)))
        h=model(input_ids=x.input_ids,attention_mask=mask,use_cache=False,return_dict=True).last_hidden_state
        check(h.device.type=='cpu' and h.shape[-1]==1536)
        results.append(np.stack(pool(h.float().numpy(),mask.numpy())))
    print(len(texts),extra,round(time.perf_counter()-start,2),flush=True)
    return np.concatenate(results,axis=1)
start=time.perf_counter()
with torch.inference_mode():
    base=embed(real)
    syn=embed(art)
    pad=embed(real,8)
    punctuation=embed(punct)
meta=dict(revision=rev,torch=torch.__version__,transformers=transformers.__version__,seconds=time.perf_counter()-start,
          device=str(model.device),dtype=str(model.dtype),batch=8,threads=torch.get_num_threads())
lengths=[len(tok.encode(t,add_special_tokens=False)) for t in real]
with open(os.open('vectores.npz',os.O_WRONLY|os.O_EXCL|os.O_CREAT,0o600),'wb') as f:
    np.savez(f,base=base,syn=syn,pad=pad,punctuation=punctuation,lengths=lengths,metadata=json.dumps(meta))
