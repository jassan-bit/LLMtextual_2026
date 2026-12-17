"""Run from project root with private D1-R1 storage mounted outside Git."""
from src.financial_corpus.d1_lock import *
from src.financial_corpus.annotate_c3 import parse_response
import pandas as pd
P=PRIVATE/'phase3';P.mkdir(exist_ok=True,mode=0o700)
O=Path(os.environ.get('D1R1_OUTPUT','phase3/output'));O.mkdir(exist_ok=True,parents=True)
v=PRIVATE/'rebuild/sealed';k=KEYS/'d1-r1'
key=(k/'B.key').read_bytes()
def load():
 for name,h in [('SHA256SUMS','005ca155bb7a76c0ac798cad79900948ad7c5c03c66998c2209700e4721a27c9'),('SHA256SUMS-B-final','feb8ec6f69ea72ca19ffaed0729426a05c231dd98bc89d3445fc2037238e4e33')]:
  assert digest(v/name)==h
  for l in (v/name).read_text().splitlines():
   expected,f=l.split();assert digest(v/f)==expected
 lock=json.loads((v/'B-final.json').read_text())
 assert digest(v/'freeze-B.enc')==lock['seal_sha256'] and recover(key,v/'freeze-B.enc')['manifest_sha256']==lock['sha256']
 def get(n,role):return recover((k/(role+'.key')).read_bytes(),v/(n+'.enc'))
 A=get('records','A');cert=get('A','A');mapping=get('link','link')['mapping'];packet=get('B','B')
 assert digest(RUBRIC)==cert['rubric']==json.loads((v/'gate.json').read_text())['rubric']
 assert cert['records']==digest(v/'records.enc') and len(A)==len(mapping)==len(packet)==50
 assert set(A)==set(mapping.values()) and resume(v,key,'B',packet)==(50,None)
 audit=pd.read_csv(PRIVATE/'audit.csv');panel=json.loads((PRIVATE/'panel.json').read_text())
 assert len(audit)==len(panel)==len(set(norm(d['body']).casefold() for d in packet))==50
 prev='';B={};D={};raw={}
 for uid,r in sorted(A.items()):
  assert r['previous_reconstruction']==prev and r['id']==uid and cert['sources'][uid]==r['source_sha256']
  prev=hashlib.sha256(json.dumps(r,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
 assert prev==cert['chain_end']
 for b in range(1,11):
  a=recover(key,v/f'audit-{b:03}.enc');f=v/'pending'/a['original_file']
  assert digest(f)==a['original_cipher_sha256']
  for m in re.split(r'\r?\n(?=D1-B-\d{3} - )',base64.b64decode(recover(key,f)['original_b64']).decode()):raw[m.split()[0]]=m
 for i,d in enumerate(packet,1):
  r=recover(key,v/f'B-{i:06}.enc');assert d['id']==r['id']==f'D1-B-{i:03}'
  uid=mapping[r['id']];j=int(uid[-3:])-1
  s=d['sentences'];assert s=={x:y for x,y in panel[uid].items() if x!='T000'}
  assert A[uid]['day']==d['day']==audit.day[j] and digest(PRIVATE/(uid+'.pdf'))==audit.pdf[j]
  assert parse_response(r['original'],d)==r['answer']
  for z in (r,A[uid]):validate(z['answer'],s)
  r['raw']={x[0]:x.split('Justificación: ',1)[1] for x in raw[r['id']].splitlines() if 'Justificación: ' in x}
  assert len(r['raw'])==5
  B[uid]=r;D[uid]=d
 assert len(B)==50
 return A,B,D,audit
def protect(path,obj):
 if not path.exists():seal(key,path,obj)
 assert recover(key,path)==json.loads(json.dumps(obj))

