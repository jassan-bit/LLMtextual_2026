"""Prospective runner. No inference, credentials or external I/O on import."""
import base64,os,json,hashlib,time,gc,math,zlib,requests
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from pathlib import Path
from .budget import message,OPTIONS,fragment,ROOT
from src import v3_session as v3,v4b_session as v4,colab_session as e1
from src.structured_v2 import Vocabulary
from src.v4b import tokenizer_check
BRANCH='e2-archivo'
API='https://api.github.com/repos/jassan-bit/LLMtextual_2026'
PIN=(ROOT/'protocol/e2/input.sha256').read_text().strip()
sha=lambda b:hashlib.sha256(b).hexdigest()
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False).encode()
def gate(design,enabled=False,cap=0,prior=0,rate=0,balance=0,start=0,release=None):
    if enabled is not True or design not in OPTIONS or not release or len(release)!=40:raise PermissionError('E2 disabled')
    if not all(math.isfinite(v) for v in [cap,prior,rate,balance,start]) or not (0<=prior<cap and rate>0 and balance>0 and 0<start<=time.time()):raise PermissionError('budget')
    deadline=start+3600*min(cap-prior,balance)/rate
    if time.time()+300>=deadline:raise PermissionError('budget guard')
    return deadline
def read_bundle(raw):
    if sha(raw)!=PIN:raise ValueError('different panel')
    docs,tasks=json.loads(raw)
    if len(docs)!=50 or len(tasks)!=59:raise ValueError('panel')
    return docs,tasks
class Vault:
    """Pre-existing dedicated branch only. PUT without sha cannot replace an existing item."""
    def __init__(self,token,key):
        if len(key)!=32 or not token:raise ValueError('independent E2 secret required')
        self.cipher=AESGCM(key);self.http=requests.Session()
        self.http.headers.update(Authorization='Bearer '+token)
    def read(self,name):
        path='results/sealed/E2-01/'+name+'.enc'
        r=self.http.get(API+'/contents/'+path,params={'ref':BRANCH},timeout=30)
        if r.status_code==404:
            past=self.http.get(API+'/commits',params={'sha':BRANCH,'path':path,'per_page':1},timeout=30)
            past.raise_for_status()
            if past.json():raise RuntimeError('missing prior object')
            return None
        r.raise_for_status();r=r.json();raw=base64.b64decode(r['content'])
        if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=r['sha']:raise ValueError('blob')
        record=json.loads(zlib.decompress(self.cipher.decrypt(raw[:12],raw[12:],path.encode())))
        if sha(dump(record['body']))!=record['digest']:raise ValueError('record')
        return record['body']
    def create(self,name,obj):
        path='results/sealed/E2-01/'+name+'.enc'
        nonce=os.urandom(12)
        compressed=zlib.compress(dump(dict(body=obj,digest=sha(dump(obj)))))
        raw=nonce+self.cipher.encrypt(nonce,compressed+bytes((-len(compressed))%16384),path.encode())
        if len(raw)>900000:raise ValueError('oversize')
        r=self.http.put(API+'/contents/'+path,json=dict(message='E2 sealed record',branch=BRANCH,content=base64.b64encode(raw).decode()),timeout=40)
        if r.status_code!=201 or self.read(name)!=obj:raise RuntimeError('write not verified')
def once(store,name,identity,generate):
    claim=store.read(name+'-claim')
    if claim is not None:
        result=store.read(name+'-result')
        if claim!=identity or result is None or result['id']!=claim:raise RuntimeError('orphan or mismatch, no retry')
        return result['value']
    if store.read(name+'-result') is not None:raise RuntimeError('unbound result')
    store.create(name+'-claim',identity)
    value=generate()
    store.create(name+'-result',dict(id=identity,value=value))
    return value
def aggregate(batch):
    if not batch or any(not r['complete'] or not r['schema'] for r in batch):return [None]*5
    def grade(r,j):
        g=(r.get('verified') or r.get('records'))[j]['grade']
        return -1 if g=='NE' else int(g)
    return [max(grade(r,j) for r in batch) for j in range(5)]
def plan(tok,mid,arms,docs,tasks):
    for arm in arms:
        if arm!='V3.1':tokenizer_check(tok,arm)
        for row in tasks:
            src=fragment(docs[row['doc']],row['a'],row['b'])
            opts={'date_string':'13 Dec 2026'} if mid=='B2' else {}
            msg=tok.apply_chat_template([dict(role='user',content=message(src,arm))],tokenize=False,add_generation_prompt=True,**opts)
            ids=tok.encode(msg,add_special_tokens=False)
            if len(ids)+2048>min(tok.model_max_length,dict(B1=32768,B2=131072,B3=8192)[mid]):raise ValueError('overflow, no resegmentation')
            yield dict(row,arm=arm,model=mid,order='MCLRU',source=src,ids=ids,request_hash=sha(msg.encode()))
def verify_release():
    for line in (ROOT/'protocol/baselines/frozen.sha256').read_text().splitlines():
        expected,name=line.split('  ',1)
        if sha((ROOT/name).read_bytes())!=expected:raise ValueError('baseline drift: '+name)

def validate_windows(docs,tasks):
    if len(tasks)!=59 or list(docs)!=[f'D1-{i:03}' for i in range(1,51)]:raise ValueError('panel')
    for doc,source in docs.items():
        n=len(source)-1
        if list(source)!=['T000']+[f'S{i:03}' for i in range(1,n+1)]:raise ValueError('segments')
        last=0
        for i,t in enumerate((x for x in tasks if x['doc']==doc),1):
            if t['w']!=i or t['a']!=max(1,last) or not last<t['b']<=n:raise ValueError('alignment')
            last=t['b']
        if last!=n:raise ValueError('missing span')
    if any(x['doc'] not in docs for x in tasks):raise ValueError('unknown doc')

def run(raw,userdata,cache,**auth):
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
    if old is None:vault.create('binding',binding)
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
                if model is None and vault.read(name+'-claim') is None:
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
