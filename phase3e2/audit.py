from .screen import *
from phase3e.graph import entities,cases,normalized,hist,normurl
import numpy as np
from collections import defaultdict
def bridges(e):
 g=defaultdict(set)
 for r in e.itertuples():g[r.a].add(r.b);g[r.b].add(r.a)
 seen={};low={};out=set()
 def visit(u,p):
  seen[u]=low[u]=len(seen);n=0
  for v in sorted(g[u]):
   if v==p:continue
   if v not in seen:
    visit(v,u);n+=1;low[u]=min(low[u],low[v])
    if p and low[v]>=seen[u]:out.add(u)
   else:low[u]=min(low[u],seen[v])
  if not p and n>1:out.add(u)
 for u in sorted(g):
  if u not in seen:visit(u,None)
 return out
def audit():
 a=pd.read_csv(D/'review_state.csv').query("final_disposition=='pending'").sort_values(['day','text_sha']).fillna('')
 b=pd.read_csv(O/'audit.csv').fillna('');b['year']=b.day.str[:4]
 u,h,_=hist()
 t={r.id:(P/'text'/r.id).read_text() for r in b.itertuples() if r.sha}
 assert all(sha(t[r.id].encode())==r.sha for r in b.itertuples() if r.sha)
 e=pd.read_csv(P/'edges.csv');old=pd.read_csv(D/'edges.csv')
 j=pd.concat([old,e],ignore_index=True);cut=bridges(j)
 assert bridges(pd.DataFrame({'a':['a','b'],'b':['b','c']}))=={'b'}
 rows=[];c=a.drop_duplicates('actor')
 for i,r in enumerate(c.itertuples()):
  g=a[a.actor==r.actor];keys=set(g.id)
  texts=[(D/'clean'/(v.id+'.txt')).read_text() for v in g.itertuples()]
  assert all(sha(s.encode())==v.text_sha and re.search(r'\b(?:bitcoins?|btc)\b',s,re.I) for s,v in zip(texts,g.itertuples()))
  z=j[j.a.isin(keys)^j.b.isin(keys)];other=(set(z.a)|set(z.b))-keys
  row=dict(actor=r.actor,index=r.id,title=r.title,ids='|'.join(g.id),days='|'.join(g.day),source=r.source,urls='|'.join(g.url),retrieved='|'.join(g.capture),digests='|'.join(g.text_sha),institution_ids='|'.join(g.span),integrity=True,articulation=len(keys&cut),entity_candidates='|'.join(sorted(entities(' '.join(texts)))),dockets='|'.join(sorted(cases(' '.join(texts)))),D1=sum(x.startswith('D1') for x in other),E1=sum(x.startswith('E1') for x in other),previous=sum(x.startswith(('H','P')) for x in other),other_groups=len(set(a[a.id.isin(other)].actor)),strong_candidates=int(((z.shared_dockets>0)|(z.shared_aliases>0)|(z.nine>=.5)).sum()),lexical=int(z.lexical.sum()),links=len(z),counterparty='pending',translations='unresolved',rights='review',exposure='incomplete ledger',state='hold',reason='unresolved history and rights',confidence='provisional',human_review=True,version='3E.2',review='2026-12-17',nexus='check contextual mention' if i in [0,6,12,13,14,15,20,27,28,34,36,39,46,49,55,58,70,71,73,98] else 'literal; episode review pending')
  rows.append(row)
 q=pd.DataFrame(rows);assert len(q)==99;q.to_csv(P/'groups.csv',index=False)
 print('groups', (q.select_dtypes('number')>0).sum().to_dict(),q.articulation.sum())
 titles=set(map(normalized,pd.concat([pd.read_csv(D/'register.csv'),pd.read_csv(D/'c3oev.csv')]).title.dropna()))
 z=[]
 for r in b.itertuples():
  if not r.sha:continue
  s=t[r.id];v=e[(e.a==r.id)|(e.b==r.id)]
  z.append(dict(id=r.id,url_match=normurl(r.url) in u,hash_match=r.sha in h or sha(normalized(s).encode()) in h,title_match=normalized(r.title) in titles,articulation=r.id in cut,external=sum(~v.internal),periods='|'.join(sorted(set(re.findall(r'\b(?:20[12]\d|Q[1234])\b',s)))),shared_shock='|'.join(sorted(set(re.findall(r'\b(?:halving|FTX|Celsius|Genesis|BlockFi|Mt\. Gox|Silicon Valley Bank|Silvergate|Signature Bank)\b',s,re.I)))),rights='pending',state='hold'))
 w=pd.DataFrame(z);w.to_csv(P/'links.csv',index=False)
 print(w.iloc[:,1:5].sum(),(w.shared_shock!='').sum())
 print(e.groupby('internal').agg({'a':'size','lexical':'sum','shared_dockets':'sum','episode_hint':'sum','normalized':'sum'}),e[~e.internal].cosine.max(),e[~e.internal].nine.max())
 print('external lexical',e[(~e.internal)&e.lexical].a.nunique())
 x=b[(b.status=='screen')&(b.series!='directed')];y=x[~x.source.isin(['FCA','Coinbase','Block'])]
 ix=lambda d:d.sort_values(['day','id']).drop_duplicates(['source','year'])
 sets={'prior':a,'expanded':pd.concat([a,x]),'miners_only_addition':pd.concat([a,y]),'prior_groups':c,'units':pd.concat([c,ix(x)]),'miner_units':pd.concat([c,ix(y)]),'issuer_stress':pd.concat([c,ix(x).drop_duplicates('source')])}
 stats=[];caps=[]
 for k,v in sets.items():
  n=v.source.value_counts();p=n/len(v);hh=p@p;H=-p@np.log(p);yr=v.day.str[:4].value_counts()
  stats.append([k,len(v),len(n),p.max(),hh,H,H/np.log(len(p)),1/hh,np.exp(H),len(yr),yr.max()/len(v)])
  for cap in [15,20,25,30,40]:
   m=n.clip(upper=cap);caps.append([k,cap,m.sum(),max(0,100-m.sum())])
 pd.DataFrame(stats,columns='frame n sources largest HHI H Hnorm inverse expH years peak_year_share'.split()).to_csv(O/'diversity.csv',index=False,float_format='%.6f')
 pd.DataFrame(caps,columns='frame cap capacity deficit'.split()).to_csv(O/'capacity.csv',index=False)
 for name,f in [('sources',lambda v:v.source),('years',lambda v:v.day.str[:4])]:
  pd.DataFrame({k:f(v).value_counts() for k,v in sets.items()}).fillna(0).astype(int).sort_index().to_csv(O/(name+'.csv'))
 print(pd.read_csv(O/'diversity.csv').round(3).to_string(index=False))
 return sets,b
if __name__=='__main__':audit()
