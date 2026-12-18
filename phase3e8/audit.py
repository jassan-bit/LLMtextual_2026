"""Work with a frozen, local register only. No identifiers exported."""
from .xmlaudit import D,O,root,F,sha,pd,re,json,Path
from .web import tag,BeautifulSoup
from phase3e7.summary import stats
import numpy as np
from scipy.spatial.distance import jensenshannon
from scipy.optimize import milp,LinearConstraint,Bounds
dims=list('MCLRU')+['continuity']
def run():
 a=pd.read_csv(root/'ledger.csv')
 m=pd.read_csv(root/'matrix.csv',dtype={'mode':str})
 a=a.merge(m[m['mode']=='40'],validate='1:1',on='id')
 assert len(a)==a.hash.nunique()==493
 a['stage']=a.state
 a['required']='preserve'
 a['n_btc']=0
 a['normalized']=''
 a['prior']=a.why7.where(~a.why7.str.startswith('carry'),a.outcome.fillna(a.why6)).fillna(a.decision_basis)
 for i,r in a.iterrows():
  p=next(x for x in [root.parent/'phase3e'/'clean'/(r.id+'.txt')]+[root.parent/('phase3e'+str(j))/'text'/r.id for j in range(7,1,-1)] if x.is_file())
  assert sha(p.read_bytes())==r['hash']
  s=p.read_text();a.loc[i,'normalized']=sha(' '.join(re.findall(r'\w+',s.lower())).encode())
  a.loc[i,'n_btc']=len(re.findall(r'\b(?:bitcoins?|btc)\b',s,re.I))
  if not r.state.startswith(('P','C')):continue
  if r.compatibility=='D':result='restricted instrument','different license'
  elif r.compatibility=='C':result='rights unresolved','translation + distribution + processing evidence'
  elif r.group in set(a.loc[a.eligible==1,'group']):result='secondary same group','prove distinct event before reconsidering'
  elif re.search('same event in historical title',str(r.prior)):result='history exclusion','document independent event'
  elif re.search('revision|update|version review|mismatch|2025 last',str(r.prior)):result='version hold','original dated source with comparison'
  elif re.search('figure|attribution|OGL',str(r.prior)):result='third party hold','rights and self-contained text'
  elif not a.loc[i,'n_btc']:result='literal check','confirm token in original'
  elif r.group in set(a.loc[a.stage=='history exclusion','group']):result='history exclusion','document independent event'
  else:result='economic review','docket + counterparty + exposure review'
  a.loc[i,['stage','required']]=result
 a.loc[a.group.isin(a.loc[a.stage=='history exclusion','group'])&a.stage.eq('economic review'),['stage','required']]=['history exclusion','document independent event']
 a.to_csv(D/'ledger.csv',index=False)
 pd.crosstab(a.state,a.stage).T.to_csv(O/'transition.csv')
 c=a[a.eligible==1];assert len(c)==c.group.nunique()==66
 assert c['origin integrity date language rights nexus duplicate_free separated unexposed temporal version_trace'.split()].eq(1).all().all()
 z=[]
 for label,t in [('inventory',a),('eligible',c)]:
  for k in ['source','genre','region','year','group']:
   u=t[k].value_counts(normalize=True);v=a[k].value_counts(normalize=True);p=u.to_numpy()
   z.append([label,k,*stats(t[k]),np.abs(p[:,None]-p).sum()/(2*len(p)),1-p@p,jensenshannon(v,u.reindex(v.index,fill_value=0),base=2)**2])
 pd.DataFrame(z,columns='pool unit n K max HHI H Hnorm N2 N1 Gini Simpson JSbits'.split()).to_csv(O/'diversity.csv',index=False)
 papers=pd.read_csv(D/'papers.csv');q=pd.read_csv(D/'sections.csv').query('candidate==True')
 t=pd.DataFrame({k:v[dims].sum() for k,v in [('inventory',a),('eligible',c),('academic',papers),('shortlist',q)]})
 t.to_csv(O/'coverage.csv')
 print(t);print(a.stage.value_counts())
 Z=pd.get_dummies(c.source).to_numpy(float).T;X=c[dims].to_numpy(float).T
 out=[]
 for cap in [10,15,20,25,30,35,40,100]:
  n=int(np.minimum(Z.sum(1),cap).sum())
  for b in range(10,31,5):
   # y slack for missing flags under a source cap. Lexicographic length.
   N=len(c);A=np.vstack([Z,np.ones(N),X])
   A=np.c_[A,np.vstack([np.zeros((len(Z)+1,6)),np.eye(6)])]
   r=milp(np.r_[c.words/(1+c.words.sum()),np.ones(6)],integrality=1,bounds=Bounds(0,np.r_[np.ones(N),np.repeat(b,6)]),constraints=LinearConstraint(A,np.r_[np.zeros(len(Z)),n,np.repeat(b,6)],np.r_[np.repeat(cap,len(Z)),n,np.repeat(np.inf,6)]))
   assert r.success
   out.append([cap,b,n,100-n,False,*np.rint(r.x[-6:]).astype(int),round(r.x[:N]@c.words)])
 pd.DataFrame(out,columns=['cap','floor','capacity','gap','feasible']+dims+['words']).to_csv(O/'grid.csv',index=False)
 pd.DataFrame([[r,1+r*(c.source.value_counts().pow(2).sum()/66-1),66/(1+r*(c.source.value_counts().pow(2).sum()/66-1))] for r in [0,.01,.05,.1]],columns=['ICC','DEFF','effective']).to_csv(O/'dependence.csv',index=False)
 rows=[]
 for f in sorted(D.glob('q*.json')):
  i=int(f.stem[1:]);u=json.loads((D/f'urls{i}.json').read_text())
  rows.append([json.loads(f.read_text())['q']+' before:2025-01-01',len(u),len({s.split('#')[0] for s in u}),0])
 pd.DataFrame(rows,columns='query hits unique_url admissions'.split()).to_csv(O/'search.csv',index=False)
 for u in pd.read_csv('results/phase3e7/screen.csv').query("publisher=='CFTC' and state=='unavailable'").tail(5).url:
  f=D/'pages'/tag(u);assert sha(f.read_bytes())==json.loads(f.with_suffix('.json').read_text())['sha']
  s=BeautifulSoup(f.read_bytes(),'html.parser').select_one('.field--name-body')
  assert s and not re.search(r'\b(?:bitcoins?|btc)\b',s.get_text(),re.I)
if __name__=='__main__':run()
