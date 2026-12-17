"""Offline only. python recover.py path/to/key.pem [--extract NEW_DIRECTORY]"""
import sys,zipfile,hashlib,json,io,getpass,argparse
from pathlib import Path
from cryptography.hazmat.primitives import serialization as ser,hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
H=b'LLM-3E-v1'
def pad():return padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=H)
def verify(blob,key,digest):
 if hashlib.sha256(blob).hexdigest()!=digest or not blob.startswith(H) or key.key_size!=3072:raise ValueError('Header, key or hash mismatch')
 n=len(H)+384
 secret=key.decrypt(blob[len(H):n],pad())
 plain=AESGCM(secret).decrypt(blob[n:n+12],blob[n+12:],H)
 with zipfile.ZipFile(io.BytesIO(plain)) as z:
  if z.testzip() is not None:raise ValueError('CRC failure')
  print('Verified ZIP entries',len(z.namelist()))
 return plain
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('key',type=Path);p.add_argument('--extract',type=Path);a=p.parse_args()
 b=a.key.read_bytes()
 try:k=ser.load_pem_private_key(b,None)
 except TypeError:k=ser.load_pem_private_key(b,getpass.getpass('Local passphrase: ').encode())
 base=Path(__file__).resolve().parent
 files={}
 for name in ['review_3E_private','review_3E2_private']:
  files[name]=verify((base/(name+'.enc')).read_bytes(),k,json.loads((base/(name+'.receipt')).read_text())['sha256'])
 if a.extract:
  a.extract.mkdir(mode=0o700,exist_ok=False)
  for name,data in files.items():
   with (a.extract/(name+'.zip')).open('xb') as f:f.write(data)
 print('Both archives authenticated')
