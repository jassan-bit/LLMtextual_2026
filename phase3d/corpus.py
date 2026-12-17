"""Offline ingestion of lawfully captured rendered spans. Never export source texts."""
import re,json,hashlib,unicodedata
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
P=Path('../private/phase3d');O=Path('results/phase3d')
def sha(b):return hashlib.sha256(b).hexdigest()
def clean(s):
 return ' '.join(re.sub(r'<[^>]*>|【[^】]*】|\*+',' ',unicodedata.normalize('NFKC',s)).split())
def normalized(s):return ' '.join(re.findall(r'\w+',clean(s).casefold()))
def segments(s):
 for part in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9])',clean(s)):
  a=part.split()
  for i in range(0,len(a),80):yield ' '.join(a[i:i+80])
def ingest():
 data=json.loads(Path('protocol/phase3d/urls.json').read_text())
 assert len({x['url'] for x in data})==30
 old=set(pd.read_csv('protocol/financial_corpus/sources.csv').url)
 splits=pd.concat(pd.read_csv(f'protocol/splits/{k}.csv') for k in ['train','validation','calibration','test2025','test2026'])
 hashes=set(splits.sha256_version_textual)|set(splits.canonical)
 related={8:'D1-028 same publication',15:'D1-027 same publication',16:'D1-041 related proceeding',21:'D1-028 related topic',22:'D1-048 check derivative'}
 docs={};families={}
 for i,x in enumerate(data,1):
  key=x['id'];path=P/(key+'.txt')
  x.update(language='en',version='render-v1',title_status='catalogue label' if i>=24 else 'web heading',prior_url=x['url'] in old,rights='metadata only; reuse pending',admitted=0,link=related.get(i,''),entity=x['episode'],family='Winter22' if x['episode']=='FTX' else x['episode'],genre='pleading/order' if 24<=i<=29 else 'filing' if i==30 else 'research/commentary' if i in [13,19,20,21] else 'release/advisory')
  families[key]=x['family']
  if not path.exists():
   assert i in [1,2];x.update(review='unavailable',nexus='unknown');continue
  b=path.read_bytes();s=b.decode();docs[key]=s
  n=normalized(s);a=sha(b);h=sha(n.encode())
  nexus='no direct term' if not re.search(r'\b(bitcoins?|btc)\b',n) else 'BTC mention; economic link to verify'
  if i in [26,29]:nexus='indirect or definition'
  x.update(sha256=a,normalized=h,split_hash=a in hashes or h in hashes,words=len(clean(s).split()),segments=len(list(segments(s))),nexus=nexus,review='exclude prior' if i in [8,15] else 'hold date' if i==22 else 'hold linkage' if i in related or i in [26,29] or nexus.startswith('no') else 'hold rights and history')
  if i in related:families[related[i].split()[0]]=x['family']
 idx=len(docs)
 for name in ['panel','validation_17']:
  for key,row in json.loads((P.parent/(name+'.json')).read_text()).items():docs[key]=' '.join(row.values())
 assert len(docs)==idx+67
 keys=list(docs);ns=[normalized(v) for v in docs.values()]
 tf=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True).fit_transform(ns)
 mat=(tf[:idx]@tf.T).toarray()
 def grams(s):
  t=s.split();return set(zip(*(t[i:] for i in range(9))))
 g=list(map(grams,ns));rows=[]
 for i in range(idx):
  for j in range(i+1,len(keys)):
   a,b=keys[i],keys[j];co=len(g[i]&g[j])/min(len(g[i]),len(g[j]))
   rows.append(dict(a=a,b=b,internal=j<idx,exact=sha(docs[a].encode())==sha(docs[b].encode()),normalized=ns[i]==ns[j],cosine=mat[i,j],containment=co,alert=co>=.05 or mat[i,j]>=.35,episode=families[a]==families.get(b)))
 df=pd.DataFrame(rows);df.to_csv(O/'overlap.csv',index=False)
 print(df.groupby('internal')[['exact','normalized','alert','episode']].sum());print(df[df.alert][['a','b']].head(25))
 for x in data:
  x['flags']=' '.join(r.b if r.a==x['id'] else r.a for r in df[df.alert|df.episode].itertuples() if x['id'] in [r.a,r.b])
 t=pd.DataFrame(data);t.to_csv(O/'inventory.csv',index=False)
 t.groupby('source').agg(urls=('id','size'),captures=('words','count'),provisional=('family','nunique'),admitted=('admitted','sum')).to_csv(O/'T07_sources.csv')
 t.groupby('family').agg(urls=('id','size'),captures=('words','count'),ids=('id',' '.join),admitted=('admitted','sum')).to_csv(O/'T08_audit.csv')
 print(t.review.value_counts(),t.prior_url.sum(),t.split_hash.sum())
if __name__=='__main__':ingest()
