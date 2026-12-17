"""Offline verification only. No output of individual decisions or keys."""
from pathlib import Path
import hashlib, json, zipfile, io, base64, sys
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from d1_r1_restore import unlock
from oev_recovery import unwrap
def sha(b):return hashlib.sha256(b).hexdigest()
def check(ok):
 if not ok:raise ValueError('Integrity check failed')
def verify(root,keys):
 root=Path(root)
 def get(n):return (root/n).read_bytes()
 def dec(n,k):
  b=get(n)
  return json.loads(AESGCM(k).decrypt(b[:12],b[12:],Path(n).name.encode()))
 def manifest(name,expected):
  check(sha(get(name))==expected)
  for line in get(name).decode().splitlines():
   h,n=line.split();check(sha(get(Path(name).parent/n))==h)
 manifest('SHA256SUMS','005ca155bb7a76c0ac798cad79900948ad7c5c03c66998c2209700e4721a27c9')
 manifest('reading-b/SHA256SUMS-B-final','feb8ec6f69ea72ca19ffaed0729426a05c231dd98bc89d3445fc2037238e4e33')
 manifest('phase3/SHA256SUMS-final','82cae03abe8513351aa2e21e8ab82f95f5c8df640879142b2be4647a32d84356')
 a,b,l=[keys[n+'.key'] for n in ['A','B','link']]
 cert=dec('A.enc',a);A=dec('records.enc',a);docs=dec('B.enc',b);m=dec('link.enc',l)['mapping']
 q=dec('phase3/queue.enc',b);check(len(q['cases'])==54)
 check(len(dec('phase3/review.enc',b))==54)
 ck=HKDF(algorithm=hashes.SHA256(),length=32,salt=hashlib.sha256(get('phase3/queue.enc')).digest(),info=b'D1-R1/ADJ/v1').derive(a+b+l)
 ref=dec('phase3/reference-v1.enc',ck)
 check(len(ref['rows'])==len(A)==len(docs)==len(m)==50 and set(A)==set(m.values())==set(ref['rows']))
 check(sha(get('rubrica_v2.md'))==cert['rubric']==ref['rubric'])
 check(sha(get('PRE.sha256'))==q['lock']==ref['pre'])
 prev=''
 for uid,r in sorted(A.items()):
  check(r['previous_reconstruction']==prev)
  prev=sha(json.dumps(r,ensure_ascii=False,sort_keys=True).encode())
 check(prev==cert['chain_end'])
 prev='';B={}
 with zipfile.ZipFile(io.BytesIO(get('forms.zip'))) as z:
  for i,d in enumerate(docs,1):
   name=d['id']+'.enc';data=z.read(name)
   check(base64.b64decode(json.loads(AESGCM(b).decrypt(data[:12],data[12:],name.encode()))).startswith(b'%PDF'))
   n=f'reading-b/B-{i:06}.enc';r=dec(n,b)
   check(r['previous']==prev and d['id']==r['id']);prev=sha(get(n))
   B[m[r['id']]]=r
 check(prev==dec('reading-b/freeze-B.enc',b)['last_record_sha256'])
 for j in range(1,11):
  audit=dec(f'reading-b/audit-{j:03}.enc',b)
  check(base64.b64decode(dec('reading-b/pending/'+audit['original_file'],b)['original_b64']))
 prev='';seen=set()
 for j,c in enumerate(q['cases'],1):
  n=f'phase3/decision-{j:03}.enc';r=dec(n,b);u=c['uid'];d=c['dim'];x=ref['rows'][u]['cells'][d]
  check(r['previous']==prev and c['code']==r['code']==x['decision'] and sha(get(n))==x['sha256'])
  check(x['segments']==r['segments'] and x['justifications']==[r['data']['Justificación definitiva']])
  check(('NE' if x['grade']==-1 else str(x['grade']))==r['data']['Calificación definitiva'])
  seen.add((u,d));prev=sha(get(n))
 check(len(seen)==54 and prev==ref['last'])
 for d in docs:
  u=m[d['id']];row=ref['rows'][u]
  check(row['day']==d['day'] and set(row['cells'])==set('MCLRU'))
  for dim,x in row['cells'].items():
   check(x['adjudicated']==((u,dim) in seen) and set(x['segments'])<=set(d['sentences']))
   if not x['adjudicated']:
    check(x['grade']==A[u]['answer'][dim][0]==B[u]['answer'][dim][0])
    check(set(x['segments'])==set(A[u]['answer'][dim][1])==set(B[u]['answer'][dim][1]))
 print('OK - D1-R1-ADJ-v1: 50 documents, 250 decisions, 54 human reviews')
if __name__=='__main__':
 import getpass
 root=Path(__file__).resolve().parent
 private=Path(sys.argv[1])
 verify(root,unwrap((root/'sobre_R1.bin').read_bytes(),unlock(private,getpass.getpass('Frase local: '))))

