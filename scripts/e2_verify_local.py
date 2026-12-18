"""Local verification only. No plaintext output, no network, no key on command line."""
import sys,hashlib,json,zlib,csv,getpass
from pathlib import Path
from collections import Counter,defaultdict
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from src.e2.audit_sealed import audit,check,sha,ARMS,MODELS,REVS,PIN,BASE
LABEL=b'LLM-E2-review-v1'
def verify(rows):
    batches=defaultdict(list)
    seen=set()
    check(len(rows)==354)
    for r in rows:
        k,v=r['id'],r['value']
        m,a,d,w=[k[f] for f in ['model','arm','doc','w']]
        check(m in MODELS and a in ARMS and k['revision']==REVS[m] and k['input']==PIN and k['release']==BASE)
        check(v['syntax'] and v['complete'] and v['schema'] and v['stop']=='EOS' and v['retries']==0)
        check(sha(v['raw'].encode())==v['output_sha256'] and len(v['token_ids'])==v['output_tokens']<=2048)
        check((m,a,d,w) not in seen)
        seen.add((m,a,d,w))
        batches[m,a,d].append(v['verified'])
    ref=None
    with (root/'results/e2_diagnostic/confusion.csv').open() as f:
        table=list(csv.DictReader(f))
    for m in MODELS:
        for a in ARMS:
            tasks={(d,w) for mm,aa,d,w in seen if (mm,aa)==(m,a)}
            if ref is None:ref=tasks
            check(tasks==ref and len(tasks)==59 and len({d for d,w in tasks})==50)
            counts=Counter(max(x[i]['grade'] for x in batch) for (mm,aa,d),batch in batches.items() if (mm,aa)==(m,a) for i in range(5))
            expected=[sum(int(r[l]) for r in table if (r['panel'],r['model'],r['arm'])==('FULL',m,a)) for l in ['NE','0','1','2','3']]
            check(sum(expected)==250 and expected==[counts[i] for i in range(-1,4)])
def run():
    mode,path=sys.argv[1:3]
    path=Path(path)
    if mode=='archive':
        files=sorted(path.glob('*.enc'))
        check(sha(''.join(sha(f.read_bytes())+'  results/sealed/E2-01/'+f.name+'\n' for f in files).encode())=='a02e471a21a3eaff6984977e9a77e3c320e8b4f3d67311aae8b02d6b19b640e0')
        rows=audit(path,bytes.fromhex(getpass.getpass('Original E2 key (hex): ')))
    elif mode=='export':
        raw=path.read_bytes()
        check(sha(raw)=='64145e25a9b26d0bf18ab791864277f5d26683a3792adf7fcff9d618923b8522' and raw.startswith(LABEL))
        key=serialization.load_pem_private_key(Path(sys.argv[3]).read_bytes(),password=getpass.getpass('PEM password (blank if none): ').encode() or None)
        i=len(LABEL);j=i+key.key_size//8
        secret=key.decrypt(raw[i:j],padding.OAEP(padding.MGF1(hashes.SHA256()),hashes.SHA256(),LABEL))
        rows=json.loads(zlib.decompress(AESGCM(secret).decrypt(raw[j:j+12],raw[j+12:],LABEL)))['e2']
    else:raise ValueError()
    verify(rows)
    print('OK',mode,'354 windows / 1500 predicted labels / six matching distributions')
if __name__=='__main__':
    try:run()
    except Exception as e:sys.exit('Verification failed: '+type(e).__name__)
