"""GitHub-only, create-once archive. The branch is public. Only seal() outputs can be sent."""
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import zlib

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

PLAN='E1-ESTRUCTURA-V3-01'
REPO='jassan-bit/LLMtextual_2026'
BRANCH='v31-archivo'
API='https://api.github.com/repos/'+REPO
FOLDER='results/sealed/'+PLAN
SLOTS=87
INDEX='registry.v3.json'
MAGIC=b'E1G1'
TEST_PATH='tests/fixtures/v31-synthetic.enc'


def dump(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf8')


def digest(x):
    return hashlib.sha256(dump(x)).hexdigest()


def check(condition,error):
    if not condition: raise ValueError(error)


def stamp():
    return datetime.now(timezone.utc).isoformat()


def blob_id(b):
    return hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()


def aad(path):
    return dump([REPO,BRANCH,PLAN,path,'AES-256-GCM','1'])


def seal(key,path,value):
    check(len(key)==32,'Expected 256 bits')
    payload=zlib.compress(dump(value),level=6)
    # Hide exact lengths and allow a bounded, canonical GitHub contents read.
    size=4096*((len(payload)+4+4095)//4096)
    check(size<=768*1024,'Oversize record. Freeze the slot for manual review.')
    plain=len(payload).to_bytes(4,'big')+payload+bytes(size-4-len(payload))
    nonce=secrets.token_bytes(12)
    return MAGIC+nonce+AESGCM(key).encrypt(nonce,plain,aad(path))


def unseal(key,path,body):
    check(len(key)==32 and body.startswith(MAGIC) and 32<len(body)<=768*1024+32,
          'Invalid envelope')
    plain=AESGCM(key).decrypt(body[4:16],body[16:],aad(path))
    n=int.from_bytes(plain[:4],'big')
    check(0<n<=len(plain)-4 and not any(plain[4+n:]),'Invalid payload size')
    raw=zlib.decompress(plain[4:4+n])
    value=json.loads(raw)
    check(dump(value)==raw,'Invalid canonical payload')
    return value


def names(i):
    return (f'{i:02d}.attempt.json',f'{i:02d}.result.json')


MEMBERS=(INDEX,'binding.json')+tuple(k for i in range(SLOTS) for k in names(i))


def slot_id(name):
    check(name in MEMBERS,'Out of scope')
    return digest([REPO,BRANCH,FOLDER,name])


def synthetic_key():
    # Deliberately public fixture material. It is rejected for the live namespace.
    return hashlib.sha256(b'V31 public test only 2026-12-14').digest()


def example():
    return dict(test='CPU only',records=0,attempts=0,synthetic=True,control='á β ☃')


def parse_key(key):
    check(isinstance(key,str) and re.fullmatch(r'[0-9a-fA-F]{64}',key),'A separate 64-hex Colab secret is required')
    b=bytes.fromhex(key)
    check(len(set(b))>=16 and b!=synthetic_key(),'Use an independent random key')
    return b


class GitHubVault:
    """Fixed repository and branch. No DELETE, PATCH or update of existing objects."""
    folder=FOLDER
    def __init__(self,token,key,*,transport=None):
        self._key=parse_key(key)
        check(token and token.strip() and token.strip()!=key,'Separate GitHub credential required')
        if transport is None:
            import requests
            transport=requests.Session()
            transport.trust_env=False
        self._http=transport
        self._token=token.strip()
        self._known={}
        meta=self._call('GET','').json()
        check(meta['full_name']==REPO and meta['permissions']['push'] is True,'Repository identity or write permission')
        self._head()

    def _call(self,method,route,*,params=None,data=None,missing=False):
        check(method in ('GET','PUT') and (not route or route.startswith('/')),'Unexpected operation')
        try:
            resp=self._http.request(method,API+route,headers={
                'Accept':'application/vnd.github+json','Authorization':'Bearer '+self._token},
                params=params,json=data,allow_redirects=False,timeout=(10,45))
        except Exception:
            raise RuntimeError('GitHub transport failed. Inspect the reservation before resuming.') from None
        if missing and resp.status_code==404:return None
        if resp.status_code!=(201 if method=='PUT' else 200):
            raise RuntimeError('GitHub status '+str(resp.status_code)+'. No automatic retry.')
        return resp

    def _head(self):
        ref=self._call('GET','/git/ref/heads/'+BRANCH).json()
        check(ref['ref']=='refs/heads/'+BRANCH and ref['object']['type']=='commit','Wrong branch')
        return ref['object']['sha']

    def _history(self,path):
        return self._call('GET','/commits',params={'sha':BRANCH,'path':path,'per_page':1}).json()

    def inventory(self):
        response=self._call('GET','/contents/'+self.folder,params={'ref':self._head()},missing=True)
        if response is None:
            check(not self._history(self.folder),'Archive disappeared. Do not initialize again.')
            return {}
        info=response.json()
        check(isinstance(info,list) and 0<len(info)<=len(MEMBERS),'Unexpected inventory')
        listing={}
        for f in info:
            name=f['name'].removesuffix('.enc')
            check(f['type']=='file' and f['path']==self.folder+'/'+name+'.enc'
                  and name not in listing,'Unexpected file')
            listing[name]=slot_id(name)
            self._known[name]=f['sha']
        check(INDEX in listing,'Missing registry')
        return listing

    def allocate(self,n):
        check(n==len(MEMBERS),'Unexpected reservation count')
        return [slot_id(name) for name in MEMBERS]

    def _read(self,name,ref,expected):
        path=self.folder+'/'+name+'.enc'
        f=self._call('GET','/contents/'+path,params={'ref':ref}).json()
        check(f['path']==path and f['type']=='file' and f['encoding']=='base64','Unexpected object')
        body=base64.b64decode(''.join(f['content'].split()),validate=True)
        check(blob_id(body)==expected==f['sha'],'Git blob mismatch')
        return unseal(self._key,path,body)

    def get(self,name,fid):
        check(fid==slot_id(name) and name in self._known,'Unknown slot')
        return self._read(name,BRANCH,self._known[name])

    def create(self,name,fid,value):
        check(fid==slot_id(name) and name not in self._known,'Existing or invalid slot')
        path=self.folder+'/'+name+'.enc'
        check(not self._history(path),'Previously used path. Never repeat an attempt.')
        body=seal(self._key,path,value)
        check(unseal(self._key,path,body)==value,'Local envelope check failed')
        # Omit sha deliberately. GitHub rejects an update to an existing file.
        response=self._call('PUT','/contents/'+path,data={
            'message':'E1 V3.1 · registro cifrado','branch':BRANCH,
            'content':base64.b64encode(body).decode('ascii')}).json()
        expected=blob_id(body)
        check(response['content']['sha']==expected,'GitHub write mismatch')
        check(self._read(name,response['commit']['sha'],expected)==value,'Read-back mismatch')
        self._known[name]=expected




def initialize(store):
    """Preflight only. One manifest, no claims, inputs or credentials."""
    current=store.inventory()
    if INDEX in current:
        index=store.get(INDEX,current[INDEX])
    else:
        check(not current,'Unexpected content in new vault')
        ids=store.allocate(2*SLOTS+2)
        check(len(set(ids))==len(ids)==2*SLOTS+2,'File ID allocation')
        files=[k for i in range(SLOTS) for k in names(i)]
        index=dict(plan=PLAN,folder=store.folder,version=1,index=ids[0],binding=ids[1],
                   files=dict(zip(files,ids[2:],strict=True)))
        store.create(INDEX,ids[0],index)
    journal=Journal(store,digest(index))
    return dict(registry=digest(index),stored=len(journal.inventory)-1,capacity=SLOTS)


class Journal:
    def __init__(self,store,pinned):
        self.store=store
        self.inventory=store.inventory()
        check(INDEX in self.inventory,'Missing manifest. Never reinitialize a run.')
        idx=store.get(INDEX,self.inventory[INDEX])
        check(digest(idx)==pinned and idx['index']==self.inventory[INDEX]
              and idx['folder']==store.folder and idx['plan']==PLAN,'Changed vault')
        self.mapping={INDEX:idx['index'],'binding.json':idx['binding'],**idx['files']}
        check(all(self.mapping.get(k)==v for k,v in self.inventory.items()),'Foreign document')
        self.plan=None

    def _put(self,name,value):
        check(name not in self.inventory,'Already reserved')
        self.store.create(name,self.mapping[name],value)
        self.inventory[name]=self.mapping[name]

    def _get(self,name):
        return self.store.get(name,self.mapping[name])

    def bind(self,plan):
        check(len(plan['keys'])==SLOTS and len(set(map(digest,plan['keys'])))==SLOTS,'Invalid panel')
        if 'binding.json' not in self.inventory:
            check(len(self.inventory)==1,'Orphaned attempts')
            self._put('binding.json',plan)
        check(self._get('binding.json')==plan,'Changed run')
        self.plan=plan
        # Require a contiguous prefix. Refuse to skip past any uncertain attempt.
        gap=False
        for i in range(SLOTS):
            a,r=names(i)
            claim,record=(k in self.inventory for k in (a,r))
            check(claim==record and not (gap and claim),'Ambiguous run. Audit before continuation.')
            gap |= not claim
        self.cursor=0

    def once(self,i,key,generate):
        check(self.plan and i in range(SLOTS) and self.plan['keys'][i]==key and
              i==self.cursor, 'Unexpected slot or identity')
        a,r=names(i)
        if a in self.inventory:
            check(r in self.inventory and self._get(a)['key']==key,'Interrupted attempt')
            envelope=self._get(r)
            payload=envelope['payload']
            check(envelope['key']==key and digest(payload)==envelope['sha256'],'Changed response')
        else:
            check(r not in self.inventory and callable(generate),'No implicit retry')
            self._put(a,dict(key=key,utc=stamp()))
            payload=generate()
            self._put(r,dict(key=key,payload=payload,sha256=digest(payload)))
        self.cursor+=1
        if payload.get('stop')=='exception':
            raise RuntimeError('Attempt preserved. Inspect failure before continuing.')
        return payload

    def recover(self,dest):
        """Download verified local envelopes only to a new private temporary path."""
        check(self.plan and self.cursor==SLOTS,'Incomplete panel')
        path=Path(dest)
        path.mkdir(mode=0o700,exist_ok=False,parents=True)
        for i,key in enumerate(self.plan['keys']):
            a,r=names(i)
            claim,record=self._get(a),self._get(r)
            check(claim['key']==record['key']==key and digest(record['payload'])==record['sha256'],
                  'Damaged result')
            (path/r).write_bytes(dump(record))
            (path/a).write_bytes(dump(claim))
