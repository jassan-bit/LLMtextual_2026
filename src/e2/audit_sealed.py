"""Offline E2 verification. Reads a private archive and returns records in memory only."""
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import json,hashlib,zlib,re
ARCHIVE='e806f4aeb4486dbbb77ce4c1976833989599f79b'
BASE='43c4642d24610b971994d09473c3dcb527c7528a'
PIN='d939d8d470cb884d02a9dca9316e73a551d10872e59e6c5aa5fe851cb8bd332e'
MODELS=['B1','B2','B3']
ARMS=['V4-B1','V4-B2']
REVS={'B1': '989aa7980e4cf806f80c7fef2b1adb7bc71aa306', 'B2': '9213176726f574b556790deb65791e0c5aa438b6', 'B3': '299a8560bedf22ed1c72a8a11e7dce4a7f9f51f8'}
def dump(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def check(test):
    if not test:raise ValueError('E2 integrity check failed')
def decrypt(raw,name,cipher):
    path='results/sealed/E2-01/'+name+'.enc'
    data=json.loads(zlib.decompress(cipher.decrypt(raw[:12],raw[12:],path.encode())))
    check(sha(dump(data['body']))==data['digest'])
    return data['body']
def audit(folder,key):
    cipher=AESGCM(key)
    files=sorted(Path(folder).glob('*.enc'))
    check(len(files)==715 and len(key)==32)
    check(len({f.read_bytes()[:12] for f in files})==715)
    content={f.stem:decrypt(f.read_bytes(),f.stem,cipher) for f in files}
    check(len(content)==715 and len([n for n in content if n.startswith('custody-')])==1)
    binding=dict(design='B',release=BASE,input=PIN,arms=ARMS)
    check(content['binding']==binding)
    resume=content['B1-009-resume-01']
    check(resume['identity']==content['B1-009-claim'] and resume['previous']=='5353c6db813802e65d6e3ac533e18a09a21dec2d')
    receipts=[];rows=[];baseline=None
    for m in MODELS:
        groups={};seen=set()
        for j in range(118):
            name=f'{m}-{j:03}'
            claim=content[name+'-claim'];r=content[name+'-result']
            check(claim==r['id'] and all(claim[k]==v for k,v in binding.items()))
            check(claim['arm']==ARMS[j//59] and claim['model']==m)
            check(all(re.fullmatch('[0-9a-f]{64}',claim[k]) for k in ('request','ids')))
            check(claim['revision']==REVS[m])
            v=r['value']
            check(sha(v['raw'].encode())==v['output_sha256'] and len(v['token_ids'])==v['output_tokens']<=2048)
            check(v['retries']==0 and v['seconds']>=0 and v['stop']!='exception')
            receipts.append(sha(dump([claim,v])))
            k=(claim['doc'],claim['arm'])
            check((k,claim['w']) not in seen)
            seen.add((k,claim['w']))
            groups.setdefault(k,[]).append(v)
            rows.append(r)
        for arm in ARMS:
            subset=[(d,w) for ((d,a),w) in seen if a==arm]
            check(len(subset)==59 and len(set(d for d,w in subset))==50)
        if baseline is None:baseline=seen
        check(len(groups)==100 and seen==baseline)
        summary=[]
        for (doc,arm),batch in groups.items():
            grades=[None]*5
            if all(x['complete'] and x['schema'] for x in batch):
                grades=[max(int(x['verified'][i]['grade']) for x in batch) for i in range(5)]
            summary.append(dict(doc=doc,arm=arm,grades=grades))
        check(summary==content[m+'-summary'])
    check(len(set(receipts))==354)
    check(content['closure']==dict(binding,count=354,sha=sha(dump(receipts))))
    return rows

