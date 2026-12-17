"""Offline custody utilities. Verify AES-GCM tags over ciphertext only. Never parse A/B."""
import base64,hashlib,hmac,os,sys,json,zipfile
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
NAMES=('A.key','B.key','link.key')
def check(test):
    if not test:raise ValueError('verification failed')
def tag(key,name,blob):
    # SP 800-38D GHASH using the AES encryption of zero as hash subkey.
    aes=Cipher(algorithms.AES(key),modes.ECB()).encryptor()
    num=lambda b:int.from_bytes(b,'big')
    v=num(aes.update(bytes(16)))
    powers=[]
    for _ in range(128):
        powers.append(v)
        v=(v>>1)^((0xe1<<120) if v&1 else 0)
    table=[]
    for t in range(16):
        row=[0]
        for m in reversed(powers[8*t:8*t+8]):row+=[i^m for i in row]
        table.append(row)
    nonce,c,mac=blob[:12],blob[12:-16],blob[-16:]
    a=name.encode()
    pad=lambda b:b+bytes((-len(b))%16)
    data=pad(a)+pad(c)+(8*len(a)).to_bytes(8,'big')+(8*len(c)).to_bytes(8,'big')
    y=0
    for p in range(0,len(data),16):
        x=(y^num(data[p:p+16])).to_bytes(16,'big')
        y=0
        for r,j in zip(table,x):y^=r[j]
    check(hmac.compare_digest((y^num(aes.update(nonce+b'\0\0\0\1'))).to_bytes(16,'big'),mac))
def verify(root,keys):
    for line in (root/'SHA256SUMS').read_text().splitlines():
        sha,n=line.split()
        check(hashlib.sha256((root/n).read_bytes()).hexdigest()==sha)
    for n in ['A.enc','B.enc','records.enc','link.enc']:
        tag(keys['A.key' if n=='records.enc' else n[:-3]+'key'],n,(root/n).read_bytes())
    with zipfile.ZipFile(root/'forms.zip') as z:
        check(z.namelist()==[f'D1-B-{i:03}.enc' for i in range(1,51)])
        for n in z.namelist():tag(keys['B.key'],n,z.read(n))
    print('6 hashes and 54 authenticated ciphertexts verified without opening content')
def wrap(keys,pub):
    check(isinstance(pub,rsa.RSAPublicKey) and pub.key_size>=3072)
    return pub.encrypt(b''.join(keys[k] for k in NAMES),padding.OAEP(padding.MGF1(hashes.SHA256()),hashes.SHA256(),b'D1-v1'))
def unwrap(blob,key):
    data=key.decrypt(blob,padding.OAEP(padding.MGF1(hashes.SHA256()),hashes.SHA256(),b'D1-v1'))
    check(len(data)==96)
    return dict(zip(NAMES,[data[i:i+32] for i in range(0,96,32)]))
def main():
    mode,root,*args=sys.argv[1:]
    root=Path(root)
    if mode=='selftest':
        key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
        keys={n:os.urandom(32) for n in NAMES}
        check(unwrap(wrap(keys,key.public_key()),key)==keys)
        blob=os.urandom(12)
        blob+=AESGCM(keys['A.key']).encrypt(blob,b'synthetic',b'test')
        tag(keys['A.key'],'test',blob)
        try:tag(keys['A.key'],'test',blob[:-1]+bytes([blob[-1]^1]))
        except ValueError:print('Synthetic roundtrip and tamper test passed');return
        raise ValueError('tampering')
    if mode=='restore':
        priv=serialization.load_pem_private_key(Path(args[0]).read_bytes(),password=None)
        keys=unwrap(Path(args[1]).read_bytes(),priv)
        verify(root,keys)
        target=Path(args[2]).resolve()
        check(Path.cwd() not in target.parents)
        target.mkdir(mode=0o700,exist_ok=False)
        for name,value in keys.items():
            with os.fdopen(os.open(target/name,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'wb') as f:f.write(value)
        return
    keys={n:(Path(args[0])/n).read_bytes() for n in NAMES}
    verify(root,keys)
    if mode=='wrap':
        pub=serialization.load_pem_public_key(Path(args[1]).read_bytes())
        with Path(args[2]).open('xb') as f:f.write(wrap(keys,pub))
    else:check(mode=='verify')
if __name__=='__main__':main()
