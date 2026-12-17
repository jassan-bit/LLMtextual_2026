"""Scenario planning only. No GPU, credentials, model calls or provider requests."""
import json
import pandas as pd,numpy as np
from pathlib import Path
from scipy.stats import binom
from .power import GRID, OUT

def ceiling(n,p=.02,b=10000):
    # Necessary but not sufficient: all bootstraps retain both strata of ONE dimension.
    k=np.arange(1,n)
    return binom.pmf(k,n,p)@np.power(np.clip(1-(1-k/n)**n-(k/n)**n,0,1),b)

def workload(n,kind):
    return {'A':10*n,'B':10*(n//3)+3*(n-n//3),'C':10*n,'D':10*n}[kind]

def run():
    profile=pd.read_csv(OUT/'length.csv',index_col=0)
    a=profile.loc['mixed']
    perf=pd.read_csv('results/diagnostics/v4b/closed/performance.csv')
    v=perf[perf.version.str.startswith('V4-')]
    v[['model','version','attempts','input_tokens','output_tokens','seconds','output_tokens_per_s','peak_GiB']].to_csv(OUT/'reference.csv',index=False)
    models=json.load(open('protocol/oev/models.json'))
    mem=[]
    for m in models:
        for bits in (16,8,4):
            gb=m['parameters']*bits/8e9
            planned=gb*(1 if bits==16 else 1.2)+6
            mem.append(dict(model=m['candidate'],bits=bits,weights_GB=gb,plan_GB=planned,
                            A100_40=planned<=40,L4_24=planned<=24))
    pd.DataFrame(mem).to_csv(OUT/'memory.csv',index=False)
    rows=[]
    for n in GRID:
        for design in 'ABCD':
            for gpu,rate,pre,dec in [('A100',9.59,650,20),('L4',2.73,240,8)]:
                for bits,speed in [(16,1),(8,.85),(4,.70)]:
                    for scope,count,docs,loads in [('D2',workload(n,design),n,10),('D3',n,n,1),
                          ('whole',workload(n,design)+n+100,2*n+100,11)]:
                        # Same cached winner proposals in D3 before/after verification.
                        calls=int(np.ceil(count*a.w));tokens=int(np.ceil(count*a.input))
                        generated=768*calls
                        hours=((tokens/pre+generated/dec)/speed+loads*300)/3600
                        rows.append(dict(n=n,design=design,gpu=gpu,bits=bits,scope=scope,documents=docs,
                           model_documents=count,requests=calls,input_tokens=tokens,output_tokens=generated,
                           hours=hours,hours_buffer=hours*1.25,CU_per_hour=rate,CU_buffer=rate*hours*1.25,
                           forms=docs*2,decisions=docs*10,reading_hours=docs*2*a.minutes/60,
                           episode_hours=100*2*5*2*2/60 if scope=='whole' else 0))
    pd.DataFrame(rows).to_csv(OUT/'budget.csv',index=False,float_format='%.5f')
    pd.DataFrame([dict(n=n,p=p,one_dimension_ceiling=ceiling(n,p)) for n in GRID for p in [.02,.05,.3]]).to_csv(OUT/'support.csv',index=False)
    t=pd.read_csv(OUT/'simulation.csv')
    t['mean_forms']=2*t.documents
    t['mean_hours']=t.mean_forms*a.minutes/60
    t['mean_requests']=t.model_documents*a.w
    t['mean_CU_A100_BF16']=((t.model_documents*a.input/650+t.mean_requests*768/20)+3000)*1.25*9.59/3600
    t.to_csv(OUT/'designs.csv',index=False,float_format='%.6f')
if __name__=='__main__':run()
