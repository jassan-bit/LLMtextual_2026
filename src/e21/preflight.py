from src.e2.panel import parse,digest
from src.e2.budget import counter,split,fragment,ARMS
from src.e2.session import read_bundle
import json,sys,platform,importlib.metadata as md,pandas as pd
from pathlib import Path
F=Path(sys.argv[1]);docs,tasks=read_bundle((F/'bundle.json').read_bytes())
assert digest(F/'validation_17.json')=='2a0a757c53b95f2e0cb938ca4033655b786bfb03c31c3c4cb32748cc9ee42ff6'
c=counter(F/'B1');dates=pd.read_csv(F/'audit.csv')
for i,(k,d) in enumerate(docs.items(),1):
 day,text=parse(F/(k+'.pdf'),i)
 assert d==text and dates.iloc[i-1].day==day
 assert list(split(d,c))==[(x['a'],x['b']) for x in tasks if x['doc']==k]
h=pd.read_csv('results/diagnostics/v4b/closed/performance.csv')
ref=json.load(open(F/'validation_17.json'))
for arm in ARMS:
 total=sum(c(fragment(ref[r.version],*map(int,z.split('-'))),arm) for r in pd.read_csv('results/tables/segments.csv').query("particion=='validation'").itertuples() for z in r.rangos.split())
 assert total==h.query("model=='B1' and version==@arm").iloc[0].input_tokens
print(json.dumps(dict(python=platform.python_version(),packages={p:md.version(p) for p in ['scipy','tokenizers','pandas','numpy','scikit-learn','matplotlib','transformers','cryptography']},docs=len(docs),segments=sum(len(x)-1 for x in docs.values()),windows=len(tasks),B1='matched E1, all boundaries and input hash',B2='pending',B3='pending',runtime=False),indent=2))
