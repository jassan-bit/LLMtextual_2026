import os,time,hashlib,json,re,torch,transformers,numpy as np,pandas as pd
from pathlib import Path
from audit import inspect
from tokenizer_audit import F,audit
from pooling import pool
from transformers import AutoTokenizer,Qwen2Model
def check(ok):
    if not ok:raise ValueError('Control de ejecución')
from fijo import verify,digest
import pooling
verify()
check(digest('privado_transicion/textos.json')=='ee63c5945db5619b35724a29b80bb2971ba4f62296a3d37a00b3cbeb883081bc')
check(__debug__ and os.environ['HF_HUB_OFFLINE']=='1' and not Path('privado_transicion/extra.npz').exists())
check(digest(pooling.__file__)=='f7430bf4edd9a23253ad40312624f1b1dd1cc693e15cb4d98849f117470dda70')
df=pd.DataFrame(json.loads(Path('privado_transicion/textos.json').read_text())).copy()
check(len(df)==1145 and df.publish_date.between('2026-08-31','2026-12-17').all())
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
    for j in range(0,len(texts),32):
        batch=texts[j:j+32]
        tokens=tok(batch,add_special_tokens=False,truncation=False)['input_ids']
        width=max(map(len,tokens))+extra
        check(width<=model.config.max_position_embeddings and min(map(len,tokens))>0)
        x=tok(batch,add_special_tokens=False,truncation=False,padding='max_length',max_length=width,return_tensors='pt')
        mask=x.attention_mask
        check(all(a[b.bool()].tolist()==c for a,b,c in zip(x.input_ids,mask,tokens)))
        h=model(input_ids=x.input_ids,attention_mask=mask,use_cache=False,return_dict=True).last_hidden_state
        check(h.device.type=='cpu' and h.shape[-1]==1536)
        results.append(pool(h.float().numpy(),mask.numpy())[1])
        if track and (j+32)%320==0:print(j+32,'adicionales',round(time.perf_counter()-start,1),flush=True)
    return np.concatenate(results)
check(rev=='989aa7980e4cf806f80c7fef2b1adb7bc71aa306')
start=time.perf_counter()
texts=df.title.tolist()
order=np.argsort([len(tok.encode(t,add_special_tokens=False)) for t in texts],kind='stable')
with torch.inference_mode():
    x=embed([texts[i] for i in order],track=True)[np.argsort(order)]
check(x.shape==(1145,1536) and np.isfinite(x).all() and np.max(abs(np.linalg.norm(x,axis=1)-1))<1e-5)
with open('privado_transicion/extra.npz','xb') as f:np.savez(f,x=x)
meta=dict(n=len(x),revision=rev,seconds=time.perf_counter()-start,device=str(model.device),dtype=str(model.dtype),
          torch=torch.__version__,transformers=transformers.__version__,batch=32,threads=torch.get_num_threads(),
          sha256=digest('privado_transicion/extra.npz'),design=digest('protocolo_2027/diseno.json'))
Path('operativo/cpu.json').write_text(json.dumps(meta,indent=2))
print(meta)
