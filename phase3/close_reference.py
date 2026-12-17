"""D1-R1 adjudicated human reference v1. No model access. Run from repository root."""
from .adjudicate import *
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from collections import Counter
import shutil
R=Path('results/d1-r1/phase3')
def reference_key(keys):
 return HKDF(algorithm=hashes.SHA256(),length=32,salt=bytes.fromhex(digest(P/'queue.enc')),info=b'D1-R1/ADJ/v1').derive(b''.join((keys/f'{n}.key').read_bytes() for n in ('A','B','link')))
def prepare():
 A,B,D,_=load()
 assert digest(P/'queue.enc')=='aa953adcf78416e7cd40d869f021334171935d16d373b0ca3237987f92a83aea'
 for line in (O/'PRE.sha256').read_text().splitlines():
  h,f=line.split();assert digest(O/f)==h
 n,last=progress()
 assert n==len(cases)==54
 for pat in ['decision-*.enc','queue.enc','review.enc','SHA256SUMS-ADJ-*']:
  for p in P.glob(pat):assert digest(p)==digest(R/p.name)
 listed=[]
 for mf in sorted(P.glob('SHA256SUMS-ADJ-*')):
  for l in mf.read_text().splitlines():
   h,name=l.split();assert digest(P/name)==h;listed.append(name)
 assert sorted(listed)==[f'decision-{i:03}.enc' for i in range(1,55)]
 decisions={}
 stream=[]
 for i,c in enumerate(cases,1):
  path=P/f'decision-{i:03}.enc';r=recover(key,path);u=c['uid'];d=c['dim']
  assert r['queue_sha256']==digest(P/'queue.enc') and r['code']==c['code']==f'ADJ-{i:03}' and r['day']==D[u]['day']
  z=r['data'];assert z['Dimensión']==d and z['Motivo de la discrepancia'].strip() and z['Justificación definitiva'].strip()
  assert (u,d) not in decisions
  ids=[]
  if z['Segmentos']!='S___':
   for item in re.split(r'\s*[|,]\s*',z['Segmentos']):
    a,b=re.fullmatch(r'S(\d{3})(?:[–-]S(\d{3}))?',item).groups()
    ids.extend(f'S{x:03}' for x in range(int(a),int(b or a)+1))
  assert ids==r['segments'] and len(set(ids))==len(ids)
  assert all(f'{x} = {y}' in r['original'] for x,y in z.items() if x!='Dimensión')
  decisions[u,d]=(r,digest(path));stream.append(r)
 for lo,hi in [(0,5),(5,10),(10,15),(15,54)]:
  group=stream[lo:hi];h=hashlib.sha256('\n'.join(x['original'] for x in group).encode()).hexdigest()
  assert all(x['batch_sha256']==h for x in group)
 rows={};changes=Counter()
 for u in sorted(A):
  cells={};checkrow={}
  for d in DIMS:
   a,b=A[u]['answer'][d],B[u]['answer'][d]
   meta=dict(agreement=a[0]==b[0],same_evidence=set(a[1])==set(b[1]),adjudicated=(u,d) in decisions)
   if (u,d) in decisions:
    r,sha=decisions[u,d];f=r['data'];gr=f['Calificación definitiva']
    g=-1 if gr=='NE' else int(gr);segments=r['segments'];why=[f['Justificación definitiva']]
    meta.update(decision=r['code'],sha256=sha,reason=f['Motivo de la discrepancia'])
    changes['different_A']+=int(g!=a[0]);changes['different_B']+=int(g!=b[0]);changes['third']+=int(g not in (a[0],b[0]))
   else:
    assert a[0]==b[0] and set(a[1])==set(b[1])
    g,segments=a[:2];why=[a[2],b[2]]
   assert g in (-1,0,1,2,3) and (g==-1)==(not segments) and all(x.strip() for x in why)
   checkrow[d]=[g,segments,why[0]]
   cells[d]=dict(grade=g,segments=segments,justifications=why,**meta)
  validate(checkrow,D[u]['sentences'])
  rows[u]=dict(day=D[u]['day'],body_sha256=hashlib.sha256(D[u]['body'].encode()).hexdigest(),reading_B=B[u]['id'],cells=cells)
 assert len(rows)==50 and sum(len(x['cells']) for x in rows.values())==250
 assert sum(z['agreement'] for x in rows.values() for z in x['cells'].values())==225
 return dict(version='D1-R1-ADJ-v1',kind='human adjudicated reference',source_A=digest(v/'records.enc'),source_B=digest(v/'SHA256SUMS-B-final'),queue=digest(P/'queue.enc'),rubric=digest(RUBRIC),last=last,pre=digest(O/'PRE.sha256'),changes=dict(changes),rows=rows)
def summary(obj):
 return {d:[sum(row['cells'][d]['grade']==i for row in obj['rows'].values()) for i in range(-1,4)] for d in DIMS}

def freeze():
 obj=prepare()
 p=P/'reference-v1.enc'
 if not p.exists():seal(reference_key(k),p,obj)
 assert recover(reference_key(k),p)==obj
 dst=R/p.name
 if not dst.exists():shutil.copyfile(p,dst)
 assert digest(p)==digest(dst)
 for f in [p,dst,*P.glob('decision-*.enc')]:f.chmod(0o400)
 items=sorted([*R.glob('decision-*.enc'),*R.glob('SHA256SUMS-ADJ-*'),R/'queue.enc',R/'review.enc',dst])
 assert len(items)==61
 mf=R/'SHA256SUMS-final'
 text=''.join(digest(f)+'  '+f.name+'\n' for f in items)
 if not mf.exists():
  with mf.open('x') as f:f.write(text)
 assert mf.read_text()==text
 act=R/'closure.json'
 if not act.exists():
  with act.open('x') as f:
   json.dump(dict(version=obj['version'],state='FROZEN',utc=datetime.now(timezone.utc).isoformat(),documents=50,dimensions=5,paired=250,human_reviews=54,common=196,pre_sha256=obj['pre'],manifest_sha256=digest(mf),ciphertext_sha256=digest(p),rubric=obj['rubric'],source_A=obj['source_A'],source_B=obj['source_B'],last=obj['last'],score_S=None,reason='No numerical liquidity cases. Human reference only. No inference.'),f,indent=2)
 assert json.loads(act.read_text())['manifest_sha256']==digest(mf)
 for f in [mf,act]:f.chmod(0o400)
 print(digest(mf),digest(p))
if __name__=='__main__':freeze()

