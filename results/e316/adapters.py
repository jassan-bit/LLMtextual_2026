"""Static adapter design only. No training or model loading entry point."""
from evaluate import *
ARCH=[(28,1536,12,2,128,1543714304),(16,2048,32,8,64,1235814400),(26,2304,8,4,256,2614341888)]
def size(spec,rank):
    blocks,h,q,v,d,total=spec
    return rank*blocks*(2*h+(q+v)*d)
def build():
    rows=[]
    for name,spec in zip(names,ARCH):
        for rank in [8,16]:
            p=size(spec,rank)
            rows.append(dict(model=name,layers=spec[0],hidden=spec[1],heads=spec[2],kv_heads=spec[3],head_dim=spec[4],rank=rank,parameters_qv=p,share_pct=100*p/spec[-1],adapter_state_GB_16B=16*p/1e9,base_GB_BF16=2*spec[-1]/1e9,base_GB_4bit_floor=.5*spec[-1]/1e9,full_state_GB_16B=16*spec[-1]/1e9,linear_gate5_params=5*(spec[1]+1),ordinal15_params=15*(spec[1]+1)))
    save('adapters',rows)
def training_proposal():
    """Non-executing specification. Requires externally supplied development rows, never E2 as test."""
    return dict(enabled=False,task='response-only SFT',method='LoRA',target_modules=['q_proj','v_proj'],
        rank=[8,16],alpha_over_rank=[1,2],dropout=[0,.05],optimizer='AdamW',lr=[.00005,.0002],
        microbatch=[1,2],effective_batch=[8,16],accumulation='effective_batch / microbatch on one device',
        epochs=[1,3],decay=[0,.01],schedule=['constant','linear'],warmup=[0,.05],
        clip=[.3,1.],early_stop='One epoch without validation BA improvement. Stop for missing support.',
        selection='Choose one specification before any run. No Cartesian grid.',
        loss='masked cross entropy over answer tokens only',seed=1701)
def train(*args,**kwargs):
    raise PermissionError('E3.16 excludes model loading and training.')
if __name__=='__main__':
    build()
    (D/'training.disabled.json').write_text(json.dumps(training_proposal(),indent=2)+'\n')
