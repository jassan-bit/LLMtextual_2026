"""Procesamiento local de las dos revisiones originales. Sin generación ni ajuste de pesos."""
from pathlib import Path
import re,hashlib,json,zipfile,unicodedata as ud
import numpy as np,pandas as pd
from pooling import pool
MODELS={"M2-LL":["meta-llama/Llama-3.2-1B-Instruct","9213176726f574b556790deb65791e0c5aa438b6"],"M2-LG":["google/gemma-2-2b-it","299a8560bedf22ed1c72a8a11e7dce4a7f9f51f8"]}
def check(ok):
    if not ok:raise ValueError('No se pudo verificar el diseño')

down=r'bearish|bears?|crash\w*|plung\w*|sell[ -]?offs?|tumbles?|tumbling|slumps?|sinks?|drops?|dropped|dropping|falls?|fell|falling|declines?|downside|losses|outflows?|selling pressure'
up=r'bullish|bulls?|surges?|surging|soars?|rall(?:y|ies|ied|ying)|jumps?|climbs?|climbing|gains?|upside|inflows?|rises?|rising|rose|rebounds?|buying pressure'
alt_down=r'weak\w*|capitulat\w*|panic\w*|fear\w*|dumps?|dumping|slides?|slips?|struggles?|meltdown|downtrend|downturn|pullback|correction|lower|lows?|loses?|suffers?|erases?|liquidations?|retreat\w*|rejected|rejection|breakdown|dips?|dipping|under pressure|bleed\w*'
alt_up=r'accumulat\w*|breakout|reclaim\w*|recover\w*|bounce\w*|strength\w*|higher|highs?|record|skyrocket\w*|optimis\w*|boom\w*|tops?|uptrend|upswing|clears?|outperform\w*|resilien\w*|upward|breaks above|exceeds?|advances?'
def has(x,reg):return x.str.contains(r'\b(?:'+reg+r')\b',regex=True)

def features(x):
    words=re.findall('[A-Za-z]{2,}',x)[1:]
    return [sum(w[0].isupper() for w in words)/max(len(words),1),len(x),
            sum(ud.category(z).startswith('P') for z in x)/len(x),
            sum(z.isdigit() for z in x)/len(x),len(re.findall(r'\d+(?:[.,]\d+)*',x)),int('%' in x),int('$' in x)]

def docs():
    files={'privado.json':'f299c4b0c9e04355f39d3abcf0c694cf9db6fbe62c3fb1016ea5bcfc90a3b6db','titulos26.json':'e080c898a5af5bfb66e221383abf14164cb358410f9f9b6f35e8cbca9e32e3b3','textos.json':'ee63c5945db5619b35724a29b80bb2971ba4f62296a3d37a00b3cbeb883081bc'}
    items=[]
    with zipfile.ZipFile('Titulares_BTC_11053.zip') as f:
        for name,h in files.items():
            raw=f.read(name)
            check(hashlib.sha256(raw).hexdigest()==h)
            items.extend(json.loads(raw))
    d=pd.DataFrame(items)
    d['date']=pd.to_datetime(d.publish_date)+pd.Timedelta(days=1)
    d['year']=d.date.dt.year
    d['s']=d.title.str.normalize('NFKC').str.lower().str.replace('’',"'")
    for key,a,b in [('seed',down,up),('alt',alt_down,alt_up)]:
        p=has(d.s,a);q=has(d.s,b)
        d[key]=p.astype(int)-q.astype(int)
        d[key+'_free']=~(p|q)
    d['train']=d.year.eq(2024)
    d['modal']=has(d.s,r'may|might|could|would|will|expect\w*|forecast\w*|predict\w*|warn\w*|target\w*|risk\w*|possible|potential|if|likely|set to|eyes|poised')
    d['past']=has(d.s,r'falls?|fell|dropped|drops?|jumps?|plunges?|tumbles?|slips?|slides?|rises?|rose|surges?|rallies|soars?|hits?|tops?|breaks?|reclaims?|loses?|gains?|sinks?')&~d.modal

    check(len(d)==11053 and d.train.sum()==2077 and d.date.is_monotonic_increasing and d.date.max()==pd.Timestamp('2026-12-18'))
    return d
def unit(x):
    n=np.linalg.norm(x,axis=-1,keepdims=True)
    check((n>0).all() and np.isfinite(n).all())
    return x/n
def direction(d,x):
    T=d.train.values
    H=np.array([features(t) for t in d.title])
    Z=np.column_stack([np.ones(len(d)),(H-H[T].mean(0))/H[T].std(0)])
    Y=x.astype(float)
    Y=unit(Y-Z@np.linalg.lstsq(Z[T],Y[T],rcond=None)[0])
    parts=[]
    for src in ['newsbtc.com','yahoo.com']:
        a=Y[T&(d.media_name.values==src)&(d.seed.values==1)].mean(0)
        b=Y[T&(d.media_name.values==src)&(d.seed.values==-1)].mean(0)
        parts.append(a-b)
    return Y@unit(np.mean(parts,axis=0))
def daily(d,s):
    return (s*d.modal.astype(int)).groupby(d.date).mean().reindex(pd.date_range('2024-04-23','2026-12-18'),fill_value=0.)
def encode(name,local=None):
    import torch,transformers
    from transformers import AutoModel,AutoTokenizer
    model,revision=MODELS[name]
    d=docs()
    check(local is None or Path(local).name==revision)
    source=local or model
    opts=dict(revision=revision,trust_remote_code=False,local_files_only=bool(local))
    torch.manual_seed(1701);torch.set_num_threads(5)
    from nativo import native
    tokenize,pad=native(local,name)
    net=AutoModel.from_pretrained(source,**opts,use_safetensors=True,dtype=torch.bfloat16,attn_implementation=('eager' if name=='M2-LG' else 'sdpa')).eval()
    check(net.device.type=='cpu' and net.dtype==torch.bfloat16)
    text=d.title.tolist()
    ids=[tokenize(t) for t in text]
    widths=list(map(len,ids))
    check(min(widths)>0 and max(widths)<=net.config.max_position_embeddings)
    X=np.empty((len(d),net.config.hidden_size),np.float32)
    with torch.inference_mode():
        for a,b in [(0,2077),(2077,5922),(5922,9908),(9908,11053)]:
            order=np.argsort(widths[a:b],kind='stable')+a
            for k in range(0,len(order),32):
                ix=order[k:k+32]
                inputs=torch.full((len(ix),max(widths[i] for i in ix)),pad,dtype=torch.long)
                mask=torch.zeros_like(inputs)
                for j,i in enumerate(ix):
                    inputs[j,:widths[i]]=torch.tensor(ids[i])
                    mask[j,:widths[i]]=1
                check(all(row[v.bool()].tolist()==ids[i] for i,row,v in zip(ix,inputs,mask)))
                h=net(input_ids=inputs,attention_mask=mask,use_cache=False,return_dict=True).last_hidden_state
                X[ix]=pool(h.float().numpy(),mask.numpy())[1]
                if k%320==0:print(name,a+k,flush=True)
            np.save(name+str(b),X[a:b])
    check(np.max(abs(np.linalg.norm(X,axis=1)-1))<1e-5)
    np.savez(name+'.npz',x=X,revision=revision,torch=str(torch.__version__),transformers=transformers.__version__)
    daily(d,direction(d,X)).to_csv(name+'.csv',header=['signal'])
if __name__=='__main__':
    import sys
    encode(*sys.argv[1:])
