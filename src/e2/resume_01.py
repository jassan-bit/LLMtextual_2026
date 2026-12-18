"""One authorized pre-generation recovery. Never overwrite a reservation or repeat inference."""
from .session import (Vault as OriginalVault, once as original_once, API, BRANCH, dump, sha,
    gate, verify_release, read_bundle, validate_windows, OPTIONS, v3, v4, e1, PIN, plan,
    Vocabulary, aggregate)
import time, gc, os, base64, zlib, json, hashlib, requests
RELEASE='43c4642d24610b971994d09473c3dcb527c7528a'
INTERRUPTION='5353c6db813802e65d6e3ac533e18a09a21dec2d'
SPECIAL='B1-009'
CLAIM_BLOB='aebd2b56662b4134ef947b4006f82194d1b881d4'
PREFIX='results/sealed/E2-01/'
def blob(b):
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

class Vault(OriginalVault):
    def get(self,url,params=None):
        for delay in [0,2,4,8,16,32]:
            if delay:time.sleep(delay)
            try:
                r=self.http.get(API+url,params=params,timeout=30,headers={'Cache-Control':'no-cache'})
            except requests.RequestException:continue
            if r.status_code==404:return None
            if r.status_code in [429,500,502,503,504]:continue
            r.raise_for_status()
            return r.json()
        raise RuntimeError('read unavailable')
    def head(self):
        return self.get('/git/ref/heads/'+BRANCH)['object']['sha']
    def decode(self,path,body):
        raw=base64.b64decode(body['content'])
        if blob(raw)!=body['sha']:raise ValueError('blob')
        data=json.loads(zlib.decompress(self.cipher.decrypt(raw[:12],raw[12:],path.encode())))
        if sha(dump(data['body']))!=data['digest']:raise ValueError('record')
        return data['body']
    def read(self,name):
        path=PREFIX+name+'.enc'
        body=self.get('/contents/'+path,{'ref':BRANCH})
        if body is None:
            history=self.get('/commits',{'sha':BRANCH,'path':path,'per_page':1})
            if history==[]:return None
            if not history:raise RuntimeError('unknown history')
            body=self.get('/contents/'+path,{'ref':self.head()})
            if body is None:raise RuntimeError('missing prior object')
        return self.decode(path,body)
    def create(self,name,obj):
        path=PREFIX+name+'.enc'
        nonce=os.urandom(12)
        part=zlib.compress(dump(dict(body=obj,digest=sha(dump(obj)))))
        raw=nonce+self.cipher.encrypt(nonce,part+bytes((-len(part))%16384),path.encode())
        if len(raw)>900000:raise ValueError('oversize')
        payload=dict(message='E2 sealed record',branch=BRANCH,content=base64.b64encode(raw).decode())
        # Only storage retries, reusing identical bytes. No update sha supplied.
        ref=None
        for delay in [0,2,4,8,16,32,60]:
            if delay:time.sleep(delay)
            if not ref:
                try:
                    r=self.http.put(API+'/contents/'+path,json=payload,timeout=40)
                    if r.status_code==201:ref=r.json()['commit']['sha']
                    elif r.status_code not in (409,422,429,500,502,503,504):r.raise_for_status()
                except (requests.Timeout,requests.ConnectionError):pass
            body=self.get('/contents/'+path,{'ref':ref or self.head()})
            if body is None:continue
            if body['sha']!=blob(raw) or dump(self.decode(path,body))!=dump(obj):
                raise RuntimeError('conflicting write')
            if name.endswith('-result'):print('Sealed',name[:6],flush=True)
            return
        raise RuntimeError('storage not verified')
    def fence(self,identity):
        if self.head()!=INTERRUPTION:raise RuntimeError('unexpected archive tip')
        b=self.get('/contents/'+PREFIX+SPECIAL+'-claim.enc',{'ref':INTERRUPTION})
        if b['sha']!=CLAIM_BLOB:raise RuntimeError('wrong reservation')
        self.create(SPECIAL+'-resume-01',dict(previous=INTERRUPTION,identity=identity,nonce=os.urandom(16).hex()))
        if self.read(SPECIAL+'-result') is not None:raise RuntimeError('already exists')

def once(store,name,identity,generate):
    if name!=SPECIAL:
        if name.startswith('B1-') and name<SPECIAL and store.read(name+'-result') is None:
            raise RuntimeError('missing original result')
        return original_once(store,name,identity,generate)
    if store.read(name+'-claim')!=identity:raise RuntimeError('wrong identity')
    if store.read(name+'-result') is not None:return original_once(store,name,identity,generate)
    store.fence(identity)
    value=generate()
    store.create(name+'-result',dict(id=identity,value=value))
    return value

def run(raw,userdata,cache,**auth):
    if auth['design']!='B' or auth['release']!=RELEASE or auth['cap']>95 or auth['prior']<1.86:raise PermissionError('scope')
    deadline=gate(**auth)
    if 'prior' not in auth:raise PermissionError('declare prior usage before reserving')
    verify_release()
    docs,tasks=read_bundle(raw)
    validate_windows(docs,tasks)
    design=auth['design'];arms=OPTIONS[design]
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    v3.runtime_lock();e1.require_a100(torch.cuda)
    if v4.fingerprint()!='868731f6b6197bf66a32ac83387c9a6286f634f3500af6ce68499f33f4eafaf6':raise ValueError('release drift')
    vault=Vault(userdata.get('GITHUB_TOKEN').strip(),bytes.fromhex(userdata.get('E2_ARCHIVE_KEY').strip()))
    binding=dict(design=design,release=auth['release'],input=PIN,arms=arms)
    old=vault.read('binding')
    if old is None:raise RuntimeError('missing binding')
    elif old!=binding:raise RuntimeError('cannot change campaign')
    token=userdata.get('HF_TOKEN').strip()
    mids=['B1','B2','B3'];info=e1.access(mids,token)
    if set(info)!=set(mids):raise RuntimeError('pinned access unavailable')
    pre={}
    for m in mids:
        d=e1.snapshot(m,info[m],token,cache,weights=False)
        tok=AutoTokenizer.from_pretrained(str(d),local_files_only=True,trust_remote_code=False,use_fast=True)
        pre[m]=list(plan(tok,m,arms,docs,tasks))
        if len(pre[m])!=59*len(arms):raise ValueError('count')
    torch.manual_seed(1701);receipts=[]
    for m in mids:
        model=None;groups={}
        try:
            for j,t in enumerate(pre[m]):
                if time.time()+300>=deadline:raise PermissionError('budget')
                key=dict(binding,model=m,arm=t['arm'],doc=t['doc'],w=t['w'],request=t['request_hash'],ids=sha(dump(t['ids'])),revision=v4.CFG['assets'][m]['revision'])
                name=f'{m}-{j:03}'
                if model is None and (name==SPECIAL or vault.read(name+'-claim') is None):
                    d=e1.snapshot(m,info[m],token,cache,weights=True)
                    if sha((d/'manifest.json').read_bytes())!=v4.CFG['assets'][m]['snapshot']:raise ValueError('snapshot')
                    tok=AutoTokenizer.from_pretrained(str(d),local_files_only=True,trust_remote_code=False,use_fast=True)
                    vocab=Vocabulary(tok,m)
                    model=AutoModelForCausalLM.from_pretrained(str(d),local_files_only=True,trust_remote_code=False,use_safetensors=True,dtype=torch.bfloat16,attn_implementation=v4.CFG['decoder']['attention'][m]).to('cuda').eval()
                def generate():
                    if model is None or time.time()+300>=deadline:raise PermissionError('stop')
                    result=(v3 if t['arm']=='V3.1' else v4).generate_one(model,vocab,t,2048)
                    result.update(units_estimate=auth['prior']+auth['rate']*(time.time()-auth['start'])/3600,input_tokens=len(t['ids']))
                    return result
                if time.time()+300>=deadline:raise PermissionError('stop before claim')
                res=once(vault,name,key,generate)
                if res['stop']=='exception' or res['output_sha256']!=sha(res['raw'].encode()):raise RuntimeError('inspect sealed outcome')
                if t['arm'] in ('V4-B1','V4-B2') and res['complete']:
                    from src.v4b import verify
                    if verify(res['raw'],t['source'],t['arm'])['verified']!=res['verified']:raise ValueError('replay')
                groups.setdefault((t['doc'],t['arm']),[]).append(res)
                receipts.append(sha(dump([key,res])))
        finally:
            model=None
            gc.collect()
            torch.cuda.empty_cache()
        summary=[dict(doc=doc,arm=arm,grades=aggregate(v)) for (doc,arm),v in groups.items()]
        if len(summary)!=50*len(arms):raise RuntimeError('missing documents')
        old=vault.read(m+'-summary')
        if old is None:vault.create(m+'-summary',summary)
        elif old!=summary:raise ValueError('summary')
    if len(set(receipts))!=177*len(arms):raise ValueError('slot audit')
    digest=dict(binding,count=len(receipts),sha=sha(dump(receipts)))
    if vault.read('closure') is None:vault.create('closure',digest)
    if vault.read('closure')!=digest:raise ValueError('closure')
    return len(receipts)
