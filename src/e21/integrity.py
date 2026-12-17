from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,requests,tarfile,io,json
from src.e2.history import run
def audit(h):
    base='jassan-bit/LLMtextual_2026'
    req=requests.get(f'https://api.github.com/repos/{base}/git/trees/{h}?recursive=1',timeout=60);req.raise_for_status()
    expected={x['path']:x['sha'] for x in req.json()['tree'] if x['path'].startswith('results/sealed/') and x['type']=='blob'}
    r=requests.get(f'https://codeload.github.com/{base}/tar.gz/{h}',timeout=120);r.raise_for_status()
    hashes={}
    with tarfile.open(fileobj=io.BytesIO(r.content),mode='r:gz') as f:
        for member in f:
            k=member.name.partition('/')[2]
            if k not in expected:continue
            b=f.extractfile(member).read()
            assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==expected[k]
            hashes[k]=hashlib.sha256(b).hexdigest()
    assert set(hashes)==set(expected) and len(hashes) in [176,350]
    return dict(commit=h,objects=len(hashes),digest=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest(),authenticated=False)
if __name__=='__main__':
    h=[x['commit'] for x in json.load(open('results/e2/checks.json'))['sealed']]
    with ThreadPoolExecutor(2) as pool:data=list(pool.map(audit,h))
    Path('results/e21/custody.json').write_text(json.dumps(data,indent=2)+'\n')
