"""CPU-only cost scenarios, metadata join and runtime comparison."""
from importlib import metadata
import platform
from pathlib import Path
import json,pandas as pd,numpy as np
O=Path('results/baselines')
cfg=json.load(open('protocol/v4b/launch.json'))
rows=[]
for module,want in (cfg['runtime']|{'cryptography':'50.0.0'}).items():
    try:got=platform.python_version() if module=='python' else metadata.version(module)
    except metadata.PackageNotFoundError:got=None
    rows.append([module,want,got,want==got])
pd.DataFrame(rows,columns=['dependency','target','local','match']).to_csv(O/'runtime.csv',index=False)
cand=pd.read_csv('protocol/route63/candidate_screen.csv')
meta=pd.read_csv(O/'metadata.csv')
reg=pd.read_csv('protocol/tokenizers.csv').iloc[:3]
assert set(meta.model)==set(cand.model)|set(reg.modelo) and len(meta)==13
assert meta.status.eq('matched').all()
for r in reg.itertuples():
    z=meta[meta.model==r.modelo].iloc[0]
    assert z.revision==r.revision and z.parameters==r.parametros and z.license==r.licencia
c=cand.merge(meta,on='model',suffixes=('','_provider'))
assert len(c)==10 and (c.parameters==c.parameters_provider).all() and (c.proposed_revision==c.revision).all()
assert (c.license==c.license_tag).all()
c[['candidate','model','revision','license','gated','parameters','architecture','context_registry','bf16_weights_GiB','tokenizer','tokenizer_json','listed_safetensors','verified_v3_grammar']].to_csv(O/'candidates.csv',index=False)
cost=pd.read_csv('results/e21/cost.csv').query("panel=='FULL'")
rows=[]
for (gpu,model,case,blocks),t in cost.groupby(['gpu','model','case','blocks']):
    rate={'A100':9.59,'L4':2.73}[gpu]
    gen=t.hours.sum()/1.25-blocks/12
    # E1 observed end-to-end includes time outside the decoder. Optional extra time is separate.
    rows.append([gpu,model,case,blocks,gen,gen*rate,5*blocks,t.hours.sum(),t.units.sum()])
pd.DataFrame(rows,columns='gpu model scenario starts generation_h generation_units prep_minutes planned_h planned_units'.split()).to_csv(O/'cost.csv',index=False)
