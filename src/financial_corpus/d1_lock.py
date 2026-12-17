"""D1 private workstation. Run from the repository root. No public plaintext."""
from pathlib import Path
from datetime import datetime, timezone, timedelta, date
import json, os, secrets, re, hashlib, base64, zipfile
import fitz
import numpy as np
from .annotate_c3 import intake, validate, resume, recover, digest, seal, norm, outside

DIMS='MCLRU'
BASE=Path('..').resolve()
PRIVATE=BASE/'private'
KEYS=Path.home()/'.local/share/llmtextual'
RUBRIC=Path('protocol/rubrica_v2.md')
MONTHS='ENE FEB MAR ABR MAY JUN JUL AGO SEP OCT NOV DIC'.split()

def pdf(i):
    return (BASE if i<=20 else PRIVATE/'forms')/f'D1-{i:03}.pdf'

def check(ok,reason):
    if not ok: raise ValueError(reason)

def stats(rows):
    a=np.array(rows)
    c=np.stack([(a==g).sum(0) for g in range(-1,4)],axis=1)
    p=c/len(rows)
    return dict(n=len(rows),counts=c.tolist(),frequency=p.tolist(),coverage=(1-p[:,0]).tolist(),
                H_bits=(-np.sum(p*np.log2(np.where(p,p,1)),axis=1)).tolist(),
                HHI=(p**2).sum(1).tolist(),max_share=p.max(1).tolist(),
                missing=[(np.where(x==0)[0]-1).tolist() for x in c])

def quotes(reason,sent):
    clean=lambda s:norm(s).translate(str.maketrans('“”‘’"',"'''''"))
    findings=[]
    last=None
    for pre,q in re.findall(r'([^"]*)"([^"]+)"',reason):
        refs=re.findall(r'S(\d{3})(?:[–-]S(\d{3}))?',pre)
        if refs:last=refs[-1]
        pat='.*?'.join(re.escape(clean(x)) for x in re.split(r'\.{3}|…',q))
        if last:
            a,b=last
            ref=' '.join(sent.get(f'S{j:03}','') for j in range(int(a),int(b or a)+1))
            if re.search(pat,clean(ref)):
                findings.append('segment')
                continue
        findings.append('check attribution' if re.search(pat,clean(' '.join(sent.values()))) else 'manual literal review')
    return findings

def audit():
    docs={}; records={}; hashes={}; sources={}; raw={}; dates=[]
    lock=json.loads(Path('protocol/c3/lock.json').read_text())
    plan=PRIVATE/'selection/plan.json'
    check(digest(plan)==lock['selection'] and digest(PRIVATE/'C3/manifest.enc')==lock['manifest'],'C3 lock')
    selected={r['id']:r for r in json.loads(plan.read_text())}
    for block,n in [('reference16',7),('C2',13),('C3',30)]:
        v=PRIVATE/block
        key=((KEYS/block if block=='C3' else v)/'A.key').read_bytes()
        packet=recover(key,v/'A.enc')
        check(len(packet)==n and resume(v,key,'A',packet)==(n,None),'chain')
        paths=sorted(v.glob('A-*.enc'))
        check(len(paths)==n,'revision count')
        if block!='reference16': meta=recover(key,v/'manifest.enc')
        for d,path in zip(packet,paths):
            i=len(docs)+1
            r=recover(key,path)
            uid=d['id']
            check(uid==r['id']==f'D1-{i:03}' and uid not in docs,'identity')
            t=datetime.fromisoformat(r['utc'])
            check(t.tzinfo is not None and t.date()>=date.fromisoformat(d['day']),'date')
            dates.append(t)
            sent=d['sentences']
            check(list(sent)==[f'S{j+1:03}' for j in range(len(sent))] and
                  norm(' '.join(sent.values()))==norm(d['body']),'segments')
            validate(r['answer'],sent)
            for g,ids,reason in r['answer'].values():
                check((g==-1)==(not ids) and len(ids)==len(set(ids)) and all(sent[x].strip() for x in ids),'citation')
            if 'original' in r:
                lines=[x for x in r['original'].splitlines() if x.strip()]
                check(lines[0].startswith(uid) and len(lines)==6,'original')
                for line in lines[1:]:
                    check(line.split('Justificación: ',1)[1]==r['answer'][line[0]][2],'reason')
            with fitz.open(pdf(i)) as f:
                text=' '.join(page.get_text() for page in f)
                day=date.fromisoformat(d['day'])
                stamp=f'{day.day:02} {MONTHS[day.month-1]} {day.year}'
                check(uid in text and (stamp in text or d['day'] in text),'PDF header '+uid)
                check(set(re.findall(r'\bS\d{3}\b',text))==set(sent),'PDF segments')
            if i>20:
                check(meta['checks'][i-21]['pdf']==digest(pdf(i)) and selected[uid]['day']==d['day'],'C3')
            sources[uid]='Optech' if i<=7 else 'DOJ' if i<=20 else selected[uid]['source']
            docs[uid]=d
            records[uid]=r
            raw[uid]=base64.b64encode(path.read_bytes()).decode()
            hashes[uid]=dict(record=digest(path),packet=digest(v/'A.enc'),pdf=digest(pdf(i)),
                             body=hashlib.sha256(d['body'].encode()).hexdigest())
    check(len(set(norm(x['body']).casefold() for x in docs.values()))==50,'duplicate')
    results={}; flags={}; rows={}
    for uid,r in records.items():
        rows[uid]=[r['answer'][k][0] for k in DIMS]
        for dim,(g,ids,why) in r['answer'].items():
            ext=re.findall(r'(D1-\d{3}) (S\d{3})',why)
            local=re.sub(r'D1-\d{3} S\d{3}','',why)
            findings=quotes(why,docs[uid]['sentences'])
            missing=set(re.findall(r'\bS\d{3}\b',local))-set(docs[uid]['sentences'])
            flags[uid+dim]=dict(quotes=findings,missing=sorted(missing),external=ext,
                invalid_external=[(a,b) for a,b in ext if b not in docs.get(a,{}).get('sentences',{})],
                forward_refs=[x for x in re.findall(r'D1-\d{3}',why) if x>uid],
                no_literal=g>=0 and not findings)
    for s in ['all',*sorted(set(sources.values()))]:
        results[s]=stats([x for u,x in rows.items() if s=='all' or sources[u]==s])
    detail=dict(order=DIMS,levels=[-1,0,1,2,3],stats=results,flags=flags,source=sources,
                caveats=['purposive US and technical sources','rare and missing levels by dimension in missing',
                         'possible related episodes','AI assistance with human review','first 20 structured records only',
                         'cross-document references require review after B','D1-037 S008 is not restitution'])
    return docs,dict(hashes=hashes,ciphertexts=raw,detail=detail),max(dates)

def blind(src,d,path):
    with fitz.open(src) as f:
        f.set_metadata({'title':d['id']})
        f.del_xml_metadata()
        for p in f:
            cut=68 if p.rect.width<700 else 50
            before=[x[4] for x in p.get_text('words') if x[1]>=cut]
            p.add_redact_annot(fitz.Rect(0,0,p.rect.width,cut),fill=(1,1,1))
            p.apply_redactions(graphics=0)
            p.insert_text((25,34),d['id']+'    /    '+d['day']+'    /    EN  +  ES',fontsize=14,color=(.05,.19,.32))
            check(before==[x[4] for x in p.get_text('words') if x[1]>=cut],'body alteration')
        f.save(path,garbage=4,deflate=True)
    with fitz.open(path) as f:
        text=' '.join(p.get_text() for p in f)
        check(not re.search(r'D1-\d{3}|LECTURA A',text,re.I) and
              set(re.findall(r'\bS\d{3}\b',text))==set(d['sentences']),'mask')

def permutation(docs,seed):
    return sorted(docs,key=lambda x:hashlib.sha256((seed+'|'+x).encode()).digest())

def freeze(v,k):
    for p in (v,k):
        outside(p)
        check(not p.exists(),'new destinations required')
    check(v.resolve()!=k.resolve(),'separate keys')
    docs,a,end=audit()
    seed=secrets.token_hex(32)
    order=permutation(docs,seed)
    for p in (v,k):p.mkdir(mode=0o700,parents=True)
    for label in ['A','B','link']:
        with os.fdopen(os.open(k/(label+'.key'),os.O_EXCL|os.O_CREAT|os.O_WRONLY,0o600),'wb') as out:
            out.write(secrets.token_bytes(32))
    link={}; b=[]
    for j,uid in enumerate(order,1):
        code=f'D1-B-{j:03}'
        d=dict(docs[uid],id=code)
        link[code]=uid
        b.append(d)
    start=end+timedelta(days=28)
    a['rubric']=digest(RUBRIC)
    for label,obj in [('A',a),('link',dict(seed=seed,mapping=link)),('B',b)]:
        key=(k/(label+'.key')).read_bytes()
        path=v/(label+'.enc')
        seal(key,path,obj)
        check(recover(key,path)==json.loads(json.dumps(obj)),'recovery')
    for name in ('A','link','B'):(v/(name+'.enc')).chmod(0o400)
    (v/'gate.json').write_text(json.dumps(dict(start=start.isoformat(),rubric=digest(RUBRIC))))
    print(start.isoformat())

if __name__=='__main__':
    import sys
    freeze(Path(sys.argv[1]),Path(sys.argv[2]))

def prepare(v,k):
    """Verify frozen records, seal portable annotated data and all B forms locally."""
    import tempfile
    docs,a,_=audit()
    read=lambda name:recover((k/(name+'.key')).read_bytes(),v/(name+'.enc'))
    frozen=read('A')
    check(frozen==json.loads(json.dumps(dict(a,rubric=digest(RUBRIC)))),'changed A')
    link=read('link')
    checks=permutation(docs,link['seed'])
    questions=read('B')
    check(len(questions)==len(checks)==50,'length')
    answers={}
    with tempfile.TemporaryDirectory() as tmp:
        for j,(d,u) in enumerate(zip(questions,checks),1):
            i=int(u[-3:])
            check(d==dict(docs[u],id=f'D1-B-{j:03}') and link['mapping'][d['id']]==u,'permutation')
            folder=PRIVATE/('reference16' if i<=7 else 'C2' if i<=20 else 'C3')
            key=(KEYS/'C3' if i>20 else folder)/'A.key'
            num=i if i<=7 else i-7 if i<=20 else i-20
            answers[u]=recover(key.read_bytes(),folder/f'A-{num:06}.enc')
            path=Path(tmp)/(d['id']+'.pdf')
            blind(pdf(i),d,path)
            content=base64.b64encode(path.read_bytes()).decode()
            enc=v/(d['id']+'.enc')
            bk=(k/'B.key').read_bytes()
            if not enc.exists():seal(bk,enc,content)
            with fitz.open(stream=base64.b64decode(recover(bk,enc)),filetype='pdf') as f:
                check(all(d['id'] in page.get_text() for page in f),'form header')
    target=v/'records.enc'
    ak=(k/'A.key').read_bytes()
    if not target.exists():seal(ak,target,answers)
    check(recover(ak,target)==answers,'records')
    for name in ['records','link','B','A']:
        (v/(name+'.enc')).chmod(0o400)
    print('50 sealed forms, 50 records verified')

def next_form(v,k,out,response=None,provenance=None,*,requested=False):
    """Expose only the next form. No A or link key required."""
    outside(out)
    gate=json.loads((v/'gate.json').read_text())
    # D1 amendment 2026-12-17. Preserve the sealed historical schedule.
    check(requested is True,'explicit researcher request required')
    signature=digest(v/'gate.json')
    if signature=='9b67c3c0d7e14d0a54d0990513823d298dad47a4c430d67365a15af0c40c8b91':
        check(digest(v/'SHA256SUMS')=='005ca155bb7a76c0ac798cad79900948ad7c5c03c66998c2209700e4721a27c9','R1 manifest')
        for line in (v/'SHA256SUMS').read_text().splitlines():
            expected,name=line.split()
            check(digest(v/name)==expected,'R1 artifact')
    else:
        check(signature=='60dfcf5ac52354bd30ff663629bd48998d3e198d2e6b1969a2476caa8d6b24c0','historical gate')
    check(digest(RUBRIC)==gate['rubric'],'rubric')
    key=(k/'B.key').read_bytes()
    packet=recover(key,v/'B.enc')
    n,d=resume(v,key,'B',packet)
    if response is not None:
        check(provenance and provenance.strip(),'record actual AI assistance')
        check(d and response.split()[0]==d['id'],'unexpected ID')
        n,d=intake(v,k,'B',response,provenance)
    if d is None:return n,None
    out.mkdir(mode=0o700,parents=True,exist_ok=True)
    path=out/(d['id']+'.pdf')
    content=base64.b64decode(recover(key,v/(d['id']+'.enc')))
    if not path.exists():
        with path.open('xb') as f:f.write(content)
    check(path.read_bytes()==content,'form')
    archive=path.with_suffix('.zip')
    if not archive.exists():
        with zipfile.ZipFile(archive,'x',compression=8) as z:z.write(path,path.name)
    with zipfile.ZipFile(archive) as z:check(z.namelist()==[path.name] and z.read(path.name)==content,'zip')
    if n==0:
        record_opening(v,gate)
    return n,path

def record_opening(v,gate):
    closed=datetime.fromisoformat(gate['start'])-timedelta(days=28)
    now=datetime.now(timezone.utc)
    check(now>=closed,'clock before closure')
    receipt=dict(policy='on-request-2026-12-17',first_delivery_utc=now.isoformat(),
                 elapsed_seconds=(now-closed).total_seconds())
    try:
        with (v/'B-opening.json').open('x') as f:json.dump(receipt,f)
    except FileExistsError:
        pass  # Re-delivery must not reset the first timestamp.
