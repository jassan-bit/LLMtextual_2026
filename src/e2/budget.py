"""Local segmentation and cost scenarios. Only B1 measured on reconstructed English."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,pandas as pd
from tokenizers import Tokenizer
from jinja2.sandbox import ImmutableSandboxedEnvironment
from src import v4b,structured_v3
from . import OUT
ROOT=OUT.parents[1]
ARMS=['V3.1','V4-B1','V4-B2']
OPTIONS={'A':ARMS[2:],'B':ARMS[1:],'C':ARMS}
def message(src,arm):
    if arm not in ARMS:raise ValueError('unknown arm')
    return structured_v3.prompt(src) if arm=='V3.1' else v4b.prompt(src,arm)
def counter(folder):
    spec=pd.read_csv(ROOT/'protocol/tokenizers.csv').iloc[0]
    for name,sha in [('tokenizer.json',spec.sha256_json),('tokenizer_config.json',spec.sha256_config)]:
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==sha
    t=Tokenizer.from_file(str(folder/'tokenizer.json'))
    template=ImmutableSandboxedEnvironment(trim_blocks=True,lstrip_blocks=True).from_string(json.loads((folder/'tokenizer_config.json').read_text())['chat_template'])
    def count(src,arm):
        rendered=template.render(messages=[dict(role='user',content=message(src,arm))],add_generation_prompt=True)
        return len(t.encode(rendered,add_special_tokens=False).ids)
    return count
def fragment(doc,a,b):
    return {k:doc[k] for k in ['T000',*list(doc)[a:b+1]]}
def split(doc,count,cap=3200):
    n=len(doc)-1;i=1
    if list(doc)!=['T000']+[f'S{j:03}' for j in range(1,n+1)] or n==0:raise ValueError('sequence')
    while i<=n:
        def fits(k):return all(count(fragment(doc,i,k),arm)<=cap for arm in reversed(ARMS))
        j=n
        if not fits(n):
            low,high=i-1,n
            while low+1<high:
                mid=(low+high)//2
                if fits(mid):low=mid
                else:high=mid
            j=low
        if j<i or (i>1 and j==i and j<n):raise ValueError('cannot retain overlap')
        yield i,j
        if j==n:return
        i=j if j>i else j+1
def run(folder):
    docs=json.loads((folder/'panel.json').read_text());count=counter(folder/'B1')
    old=json.loads((folder/'validation_17.json').read_text())
    h=pd.read_csv(ROOT/'results/diagnostics/v4b/closed/performance.csv').set_index(['model','version'])
    spans=pd.read_csv(ROOT/'results/tables/segments.csv').query("particion=='validation'")
    for arm in ARMS:
        total=sum(count(fragment(old[r.version],*map(int,z.split('-'))),arm) for r in spans.itertuples() for z in r.rangos.split())
        assert total==h.loc[('B1',arm),'input_tokens'],(arm,total)
    tasks=[];rows=[]
    for doc,s in docs.items():
        for w,(a,b) in enumerate(split(s,count),1):
            tasks.append(dict(doc=doc,w=w,a=a,b=b))
            for arm in ARMS:
                nt=count(fragment(s,a,b),arm)
                for model in ['B1','B2','B3']:
                    rows.append([doc,w,model,arm,int(np.ceil(nt*h.loc[(model,arm),'input_tokens']/h.loc[('B1',arm),'input_tokens']))])
    payload=json.dumps([docs,tasks],ensure_ascii=False,separators=(',',':')).encode()
    (folder/'bundle.json').write_bytes(payload)
    (ROOT/'protocol/e2/input.sha256').write_text(hashlib.sha256(payload).hexdigest()+'\n')
    t=pd.DataFrame(rows,columns=['doc','w','model','arm','tokens'])
    t.to_csv(folder/'windows.csv',index=False)
    out=[]
    for design,arms in OPTIONS.items():
        for (model,arm),x in t[t.arm.isin(arms)].groupby(['model','arm']):
            r=h.loc[(model,arm)]
            for gpu,factor,cu in [('A100',1,9.59),('L4',2.5,2.73)]:
                calls=len(x);nt=x.tokens.sum()
                # Prompt overhead is already present in observed wall time per window.
                base=r.seconds/29*calls
                scale=max(1,nt/(calls*r.input_tokens/29))
                for case,sec in [('reference',base*scale),('long_output',base*scale*2048*29/r.output_tokens)]:
                    hours=(sec*factor+300/len(arms))*1.25/3600
                    out.append(dict(design=design,gpu=gpu,scenario=case,model=model,arm=arm,calls=calls,
                         tokens_in=nt,tokens_out_max=2048*calls,max_input=x.tokens.max(),peak_E1_GiB=r.peak_GiB,
                         measured_input=model=='B1',hours=hours,units=cu*hours))
    q=pd.DataFrame(out);q.to_csv(OUT/'cost.csv',index=False)
    q.groupby(['design','gpu','scenario'])[['calls','tokens_in','tokens_out_max','hours','units']].sum().round(3).to_csv(OUT/'budget.csv')
    t.groupby(['model','arm']).tokens.describe().to_csv(OUT/'length.csv')
    t.query("model=='B1' and arm=='V4-B2'").groupby('doc').size().value_counts().sort_index().rename_axis('windows').rename('documents').to_csv(OUT/'windows.csv')
if __name__=='__main__':run(Path(sys.argv[1]))
