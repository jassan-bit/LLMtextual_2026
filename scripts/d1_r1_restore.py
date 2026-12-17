"""Local Windows recovery only. Never transmit private material."""
import base64,getpass,json,os,sys
from pathlib import Path
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from oev_recovery import verify,unwrap
def unlock(file,phrase):
    v=json.loads(file.read_text())
    if v['format']!='D1-R1':raise ValueError('format')
    b=lambda k:base64.b64decode(v[k],validate=True)
    secret=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=b('salt'),iterations=600000).derive(phrase.encode())
    der=AESGCM(secret).decrypt(b('iv'),b('box'),v['pub'].encode())
    return serialization.load_der_private_key(der,password=None)
if __name__=='__main__':
    private,envelope,target=map(Path,sys.argv[1:])
    root=Path(__file__).resolve().parents[1]
    if target.resolve().is_relative_to(root):raise ValueError('outside repository only')
    key=unlock(private,getpass.getpass('Frase local: '))
    keys=unwrap(envelope.read_bytes(),key)
    verify(root/'results/d1-r1',keys)
    target.mkdir(mode=0o700,parents=True,exist_ok=False)
    for name,value in keys.items():
        with os.fdopen(os.open(target/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as f:f.write(value)
