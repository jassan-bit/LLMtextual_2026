"""Length scenarios, not bids. Reuse only timing and token totals."""
from .design import *
def cost():
 h=pd.read_csv('results/diagnostics/v4b/closed/performance.csv').set_index(['model','version'])[['seconds','input_tokens','output_tokens']]
 tok=pd.read_csv(O/'token_proxy.csv')
 ix=pd.read_csv(O/'inventory.csv').set_index('id')
 a=tok.groupby('id')[['V4-B1','V4-B2']].sum()
 a['w']=tok.groupby('id').size();a['words']=ix.words
 rng=np.random.default_rng(1701)
 def draw(pool,n):
  return rng.multinomial(n,np.ones(len(pool))/len(pool),size=10000)@pool.to_numpy()
 rows=[]
 for label,n in [('representative',100),('enriched',50),('pilot',150),('legal_stress',50),('filing_stress',1)]+[('grid',i) for i in N]:
  short=a.loc[:'P23'];legal=a.loc['P24':'P29']
  x=draw(short,n) if label in ['grid','representative'] else draw(legal,n) if label=='legal_stress' else draw(a.tail(1),1) if label=='filing_stress' else draw(short,n-25)+draw(legal,25)
  calls=x[:,2];inputs=0;sec=0;long=0
  for m in ['B1','B2','B3']:
   for j,v in enumerate(['V4-B1','V4-B2']):
    r=h.loc[(m,v)];nt=x[:,j]*r.input_tokens/h.loc[('B1',v)].input_tokens
    t=r.seconds*np.maximum(calls/29,nt/r.input_tokens)
    inputs+=nt;sec+=t;long+=t*2048*29/r.output_tokens
  second=int(np.ceil(.4*n))
  for gpu,f,rate in [('A100',1,9.59),('L4',2.5,2.73)]:
   hours=(900+sec*f)*1.25/3600
   units=hours*rate
   record=dict(panel=label,gpu=gpu,n=n,families=n,second=second,forms=n+second,units_doc=units.mean()/n,long_units=(900+long.mean()*f)*1.25*rate/3600)
   for k,v in dict(words=x[:,3],windows=calls,inferences=calls*6,input=inputs,maxout=calls*12288,hours=hours,units=units,human=(x[:,3]/160+10*n)*(1+second/n)/60).items():
    record[k]=v.mean();record[k+'_05'],record[k+'_95']=np.quantile(v,[.05,.95])
   rows.append(record)
 d1=pd.read_csv('results/e2/budget.csv').query("design=='B'").set_index(['gpu','scenario'])
 for gpu in ['A100','L4']:
  b=d1.loc[(gpu,'reference')]
  t=dict(panel='D1',gpu=gpu,n=50,families=44,forms=0,second=0,human=0,windows=59,inferences=354,input=b.tokens_in,maxout=b.tokens_out_max,hours=b.hours,units=b.units,long_units=d1.loc[(gpu,'long_output')].units,units_doc=b.units/50)
  rows.append(t)
  u=next(r for r in rows if r['panel']=='pilot' and r['gpu']==gpu)
  c={k:t[k]+u[k] for k in t if k not in ['panel','gpu','units_doc']}
  rows.append(dict(c,panel='D1+pilot_separate_runs',gpu=gpu,units_doc=c['units']/200))
 save(rows,'T09_cost')
 save([dict(n=r['n'],p=p,gpu=r['gpu'],units_per_graded_cell=r['units_doc']/(5*p),units_per_grade_prediction=r['units_doc']/(30*p),Sd_half_worst=.49*np.sqrt((1/p+1/(1-p))/r['n']),grade_half_worst=.98/np.sqrt(r['n']*p)) for r in rows if r['panel']=='grid' for p in pvalues],'precision_cost')
if __name__=='__main__':cost()
