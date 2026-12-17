import pandas as pd,numpy as np
from .design import OUT
def run():
    a=pd.read_csv('results/feasibility/length.csv').iloc[-1]
    rows=[]
    for plan in pd.read_csv(OUT/'plans.csv').itertuples():
        pairs=plan.development+10*plan.D2+plan.D3
        count=int(np.ceil(a.w*pairs));assert count==plan.requests
        inp=int(np.ceil(a.input*pairs));out=768*count
        for gpu,rate,pre,dec in [('A100',9.59,650,20),('L4',2.73,240,8)]:
            for bits,slow in [(16,1),(8,.85),(4,.7)]:
                h=1.25*((inp/pre+out/dec)/slow+11*300)/3600
                rows.append(dict(total=plan.total,split=plan.plan,gpu=gpu,bits=bits,requests=count,input_tokens=inp,output_tokens=out,hours=h,units=h*rate,capacity_screen=not(gpu=='L4' and bits==16)))
    pd.DataFrame(rows).to_csv(OUT/'gpu.csv',index=False,float_format='%.4f')
if __name__=='__main__':run()
