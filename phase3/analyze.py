from .verify import *
from .metrics import stats,verify,tests,ratio
from scipy.stats import binomtest
import resource,time,sys,importlib.metadata as md
def main():
 tick=time.perf_counter(); tests();A,B,D,meta=load();ids=sorted(A)
 x,y=[np.array([[z[u]['answer'][d][0]+1 for d in DIMS] for u in ids]) for z in [A,B]]
 fam=np.maximum(7,np.arange(1,51));wide=fam.copy()
 for a,b in [(35,32),(42,21),(45,44)]:wide[a-1]=b
 order=np.array([int(B[u]['id'][-3:]) for u in ids])
 c=np.eye(25)[5*x+y].reshape(50,5,25)
 def matrix(a):return np.concatenate([a.sum(1,keepdims=True),a],axis=1)
 names=['All']+list(DIMS)
 res=[];mats=[];boot={};loo=[];group=[];marg=[]
 def frame(a,weights):
  return (weights@matrix(a).reshape(len(a),150)).reshape(-1,6,5,5)
 def calc(scheme,groups,block=1):
  z,idx=np.unique(groups,return_inverse=True);m=len(z);rng=np.random.default_rng(1701)
  if block==1:draws=rng.multinomial(m,np.ones(m)/m,10000)
  else:
   seq=np.argsort([min(meta.day[groups==g]) for g in z])
   starts=rng.integers(m,size=(10000,int(np.ceil(m/block))))
   seqs=seq[((starts[:,:,None]+np.arange(block))%m).reshape(10000,-1)[:,:m]]
   draws=np.array([np.bincount(r,minlength=m) for r in seqs])
  full=frame(c,np.vstack([np.ones(m),draws])[:,idx])
  for j,d in enumerate(names):
   for kind,(t,s) in stats(full[:,j]).items():
    if scheme=='family':
     verify(t[0],s,kind)
     for a,row in enumerate(t[0]):
      for b,val in enumerate(row):mats.append([d,kind,a,b,int(val)])
      marg.append([d,kind,a,int(row.sum()),int(t[0,:,a].sum()),s['n'][0],ratio(row.sum(),s['n'][0]),ratio(t[0,:,a].sum(),s['n'][0])])
    for metric,vv in s.items():
     vals=vv[1:];bad=int((~np.isfinite(vals)).sum())
     ci=[np.nan]*2 if bad or not np.isfinite(vv[0]) or metric=='n' else np.quantile(vals,[.025,.975])
     res.append([scheme,m,d,kind,int(s['n'][0]),metric,vv[0],*ci,10000-bad,bad])
     if scheme=='family' and j==0:boot[kind+metric]=vals
 for lab,g in [('family',fam),('document',np.arange(50)),('alerts',wide)]:calc(lab,g)
 for b in [2,4,8]:calc('block'+str(b),fam,b)
 def sub(label,mask):
  t=frame(c,mask.astype(float)[None,:])
  for j,d in enumerate(names):
   for level,(_,s) in stats(t[:,j]).items():
    for metric,val in s.items():group.append([label,d,level,s['n'][0],metric,val[0]])
 for g in np.unique(fam):
  sub('omit'+str(g),fam!=g);sub('family'+str(g),fam==g)
 for src in meta.source.unique():sub(src,(meta.source==src).values)
 for tag,vals,m in [('length',meta.segments,3),('Aorder',np.arange(50),5),('Border',order,5),('batch',(order-1)//5,10),('position',(order-1)%5,5)]:
  for j,ix in enumerate(np.array_split(np.argsort(np.array(vals),kind='stable'),m)):sub(tag+str(j+1),np.isin(np.arange(50),ix))
 ix=[min(np.where(fam==f)[0],key=lambda i:meta.day[i]) for f in np.unique(fam)]
 p=[]
 for j in range(5):
  a,b=x[ix,j]>0,y[ix,j]>0;gain=sum(b&~a);loss=sum(a&~b)
  p.append([DIMS[j],len(ix),gain,loss,binomtest(gain,gain+loss).pvalue if gain+loss else 1.])
 pv=np.array([r[-1] for r in p]);idx=np.argsort(pv);adj=np.empty(5);adj[idx]=np.minimum(1,np.maximum.accumulate(pv[idx]*np.arange(5,0,-1)))
 def save(data,cols,name):
  df=pd.DataFrame(data,columns=cols.split());df.to_csv(O/(name+'.csv'),index=False,na_rep='NA');return df
 save([r+[h] for r,h in zip(p,adj)],'dim n gain loss p Holm','mcnemar')
 df=save(res,'scheme clusters dim level n metric value low high valid invalid','intervals')
 save(mats,'dim level A B count','matrices');save(marg,'dim level category A B n propA propB','margins')
 z=pd.DataFrame(group,columns='group dim level n metric value'.split())
 # Never publish individual families, suppression also covers complements.
 private=z[z.group.str.match('omit|family|batch|position|length|Aorder|Border')]
 protect(P/'strata.enc',json.loads(private.to_json(orient='records',double_precision=15)))
 z[~z.group.str.match('omit|family|batch|position|length|Aorder|Border')].to_csv(O/'sources.csv',index=False,na_rep='NA')
 limits=private.copy();limits['group']=limits.group.str.replace(r'\d+$','',regex=True)
 limits.groupby(['group','dim','level','metric']).value.agg(['min','max','count','size']).to_csv(O/'ranges.csv',na_rep='NA')
 z=private.query('dim=="All" and level=="N" and metric=="exact"')
 z[z.group.str.match('omit')].value.sort_values().to_numpy().tofile(P/'loo.bin')
 df=df[df.scheme=='family']
 for level,name in [('N','nominal'),('E','presence'),('O','ordinal')]:
  t=df[df.level==level].pivot(index='dim',columns='metric',values='value').loc[names]
  t.loc['Macro']=t.iloc[1:].mean();t.loc['Macro','n']=np.nan
  t.to_csv(O/(name+'.csv'),na_rep='NA')
 np.savez_compressed(P/'draws.npz',**boot)
 cases=[];ev=[];qa=[]
 for i,u in enumerate(ids):
  for d in DIMS:
   a,b=[z[u]['answer'][d] for z in [A,B]]
   sa,sb=set(a[1]),set(b[1]);union=len(sa|sb);h=len(sa&sb)
   flags=[];issue=False
   for tag,why in [('A',a[2]),('B',b[2]),('rawB',B[u]['raw'][d])]:
    checks=quotes(why,D[u]['sentences']);bad=sum(r!='segment' for r in checks)
    qa.append([tag,d,len(checks),bad,int(bool(re.search(r'D1-(?:B-)?\d{3}',why))),int(tag=='B' and why!=B[u]['raw'][d])])
    if tag!='rawB' and bad:issue=True
   if a[0]!=b[0]:flags.append('D1' if -1 in (a[0],b[0]) else 'D'+str(1+abs(a[0]-b[0])))
   elif sa!=sb:flags.append('D5')
   if issue:flags.append('D6')
   if flags:cases.append(dict(uid=u,dim=d,flags=flags))
   ev.append([d,int(union>0),int(bool(sa and sb)),int(a[0]==b[0]),int(sa==sb),h/union if union else None,2*h/(union+h) if union else None,len(sa-sb),len(sb-sa),int(0<h<union)])
 e=pd.DataFrame(ev,columns='dim any both same exact Jaccard Dice onlyA onlyB partial'.split())
 out=[]
 for d in names:
  f=e if d=='All' else e[e.dim==d]
  for label,w in [('union',f[f['any']==1]),('joint',f[f.both==1]),('same',f[(f.both==1)&(f.same==1)])]:
   out.append([d,label,len(w),len(f)-f['any'].sum(),w.exact.mean(),w.Jaccard.mean(),w.Dice.mean(),w.onlyA.sum(),w.onlyB.sum(),w.partial.sum()])
 save(out,'dim set n empty exact Jaccard Dice onlyA onlyB partial','evidence')
 pd.DataFrame(qa,columns='reading dim quotes flagged external changed'.split()).groupby(['reading','dim']).sum().to_csv(O/'citations.csv')
 protect(P/'review.enc',cases)
 save([[f,sum(f in r['flags'] for r in cases)] for f in ['D1','D2','D3','D4','D5','D6']]+[['unique',len(cases)],['documents',len(set(r['uid'] for r in cases))]],'type n','discrepancies')
 (O/'execution.txt').write_text(f'CPU {time.perf_counter()-tick:.3f} s wall, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB\nPython {sys.version}\n'+'\n'.join(f'{p}=={md.version(p)}' for p in ['numpy','pandas','scipy','scikit-learn','krippendorff','matplotlib','pymupdf','cryptography','nbformat','nbclient','jupyter-book']))
if __name__=='__main__':main()
