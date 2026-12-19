import os,time,hashlib,json,re,torch,transformers,numpy as np,pandas as pd
from pathlib import Path
from audit import inspect
from tokenizer_audit import F,audit
from pooling import pool
from transformers import AutoTokenizer,Qwen2Model
from reglas import controls
def check(ok):
    if not ok:raise ValueError('Control de ejecución')
check(__debug__ and not Path('validado.json').exists() and os.environ['HF_HUB_OFFLINE']=='1')
check(hashlib.sha256(Path('training.json').read_bytes()).hexdigest()=='3472155c5de3d9281362689d1e51b25dfce3d786aa5a69006aa00137c83103c0')
check(hashlib.sha256(Path('reglas.py').read_bytes()).hexdigest()=='4a1a55aa2ae3dce1dbb669871a319742b6c178d63f3472a23164b4b72adf546e')
df=pd.DataFrame(json.loads(Path('training.json').read_text()))
torch.manual_seed(1701)
torch.set_num_threads(5)
rev=audit()['revision']
check(inspect(F)['width']==1536)
tok=AutoTokenizer.from_pretrained(F,local_files_only=True,trust_remote_code=False)
tok.padding_side='right'
model,info=Qwen2Model.from_pretrained(F,local_files_only=True,use_safetensors=True,dtype=torch.bfloat16,attn_implementation='sdpa',output_loading_info=True)
model.eval()
check(not info['missing_keys'] and not info['mismatched_keys'] and model.device.type=='cpu' and model.dtype==torch.bfloat16)
print('Modelo verificado',flush=True)
def embed(texts,extra=0,track=False):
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
        results.append(pool(h.float().numpy(),mask.numpy())[1])
        if track and (j+8)%160==0:print(j+8,'adicionales',round(time.perf_counter()-start,1),flush=True)
    return np.concatenate(results)
def lengths(t):
    return [len(tok.encode(s,add_special_tokens=False)) for s in t]
start=time.perf_counter()
r=df[df.group=='robust']
z=df[~df.group.isin(['robust','train'])].copy()
z['tokens']=lengths(z.title)
with torch.inference_mode():
    base=embed(r.title.tolist())
    punct=embed([s[:-1] if s.endswith('.') else s+'.' for s in r.title])
    pad=embed(r.title.tolist(),8)
    topics=embed(z.title.tolist())
    result=controls(base,punct,pad,topics,z)
    result.update(seconds_validation=time.perf_counter()-start,revision=rev,device=str(model.device),
                  torch=torch.__version__,transformers=transformers.__version__)
    print(result,flush=True)
    with open('validado.json','x') as f:json.dump(result,f,indent=2)
    with open('control.npz','xb') as f:np.savez(f,base=base,punct=punct,pad=pad,topics=topics,tokens=z.tokens.to_numpy())
    if not result['passed']:raise SystemExit('No procesar el resto')
    train=df[df.group=='train']
    check(len(train)==1917)
    X=np.full((2077,1536),np.nan,dtype=np.float32)
    X[r.index]=base
    X[z.index]=topics
    X[train.index]=embed(train.title.tolist(),track=True)
    check(np.isfinite(X).all() and np.max(abs(np.linalg.norm(X,axis=1)-1))<1e-5)
    with open('training.npz','xb') as f:np.savez(f,x=X,lengths=lengths(df.title))
    print('Listo',len(X),time.perf_counter()-start)
