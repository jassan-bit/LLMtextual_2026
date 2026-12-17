"""Offline budget proxy for discovery texts. No inference or scoring."""
from .corpus import P,O,pd,segments
from src.e2.budget import counter,fragment,ARMS
def tokenize():
 count=counter(P.parent/'B1')
 rows=[]
 for r in pd.read_csv(O/'inventory.csv').dropna(subset=['words']).itertuples():
  raw=(P/(r.id+".txt")).read_text()
  # Budget only: skip merged machine tags in the EDGAR rendering.
  if r.id=="P30":raw=" ".join(w for w in raw.split() if len(w)<200)
  d={"T000":r.title,**{f"S{i:03}":v for i,v in enumerate(segments(raw),1)}}
  n=len(d)-1;i=1;w=0
  while i<=n:
   def tokens(j):return [count(fragment(d,i,j),arm) for arm in ARMS]
   low=i-1;high=min(n+1,i+32)
   while high<=n and max(tokens(high))<=3200:low=high;high=min(n+1,i+2*(high-i))
   while high-low>1:
    mid=(high+low)//2
    if max(tokens(mid))<=3200:low=mid
    else:high=mid
   if low<i or low==i<n:raise ValueError((r.id,i))
   w+=1;rows.append([r.id,w,i,low,*tokens(low)[1:]])
   if low==n:break
   i=low
  print(r.id,w,flush=True)
 pd.DataFrame(rows,columns=['id','w','start','end',*ARMS[1:]]).to_csv(O/'token_proxy.csv',index=False)
if __name__=='__main__':tokenize()
