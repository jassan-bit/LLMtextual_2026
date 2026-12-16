"""Bilingual private copies. Author-supplied parallel paragraph files live outside Git."""
from src.financial_corpus.extension import *
from src.financial_corpus.form import render
from src.reference_expansion.reader import resume,validate
from collections import Counter
import fitz

def split(s):
    return re.split(r'(?<!\b[A-Z]\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\bJr\.)(?<!\bInc\.)(?<=[.?!]) (?=[A-ZÁÉÍÓÚ¿¡“«])',s)
def numbers(s):
    return Counter(re.findall(r'\d+',s))
def align(body,es):
    # Corresponding complete paragraphs are the fallback when syntax differs.
    en=body.splitlines()
    if len(en)!=len(es): raise ValueError('paragraph count')
    pairs=[]
    for a,b in zip(en,es):
        if not b or numbers(a)!=numbers(b): raise ValueError((a[:35],numbers(a),numbers(b)))
        x,y=split(a),split(b)
        if len(x)==len(y) and all(numbers(i)==numbers(j) and .37<len(i)/len(j)<2.6 for i,j in zip(x,y)):
            pairs.extend(zip(x,y))
        else:pairs.append((a,b))
    assert clean(' '.join(i for i,j in pairs))==clean(body)
    return pairs
def proof(path,doc,right):
    with fitz.open(path) as pdf:
        cols=['',''];ids=[]
        for page in pdf:
            for x,y,x2,y2,w,*_ in page.get_text('words',sort=False):
                if y<76 or y>884:continue
                if re.fullmatch('[ST][0-9]{3}',w) and x<34:ids.append(w);continue
                c=int(x>350)
                if x2>345+330*c:raise ValueError((path,w,x2))
                cols[c]+=w
        assert ids==['T000',*doc['sentences']],(path,ids)
        for got,exp in zip(cols,[[doc['title'],*doc['sentences'].values()],right]):
            a,b=[re.sub(r'\s','',v) for v in [got,''.join(exp)]]
            if a!=b:
                n=next((i for i,(p,q) in enumerate(zip(a,b)) if p!=q),min(len(a),len(b)))
                raise ValueError((path,a[n:n+50],b[n:n+50]))
        return len(pdf)
def build(plan,translations,out):
    outside(out);out.mkdir(mode=0o700,exist_ok=True)
    docs=[];metadata=[]
    for r in json.loads(plan.read_text()):
        idx=int(r['id'][-3:])
        tr=translations/f'{idx}.txt'
        lines=tr.read_text().splitlines()
        # SEC LR 25571 contains two broken UTF-8 sequences in Portuguese names.
        original=r['body'].replace('\x83£','ã').replace('\x83¡','á')
        pairs=align(original,lines[1:])
        d={k:r[k] for k in ['id','day','title']}
        d.update(body=original,sentences={f'S{i:03}':v for i,(v,_) in enumerate(pairs,1)})
        path=out/(d['id']+'.pdf')
        es=[j for _,j in pairs]
        render(d,es,lines[0],path)
        pages=proof(path,d,[lines[0]]+es)
        docs.append(d)
        metadata.append(dict(id=d['id'],segments=len(es),pages=pages,body=sha(original),translation=digest(tr),pdf=digest(path)))
    return docs,metadata
def freeze(plan,translations,out,vault,keys):
    for p in [vault,keys]:outside(p)
    if keys.resolve()==vault.resolve() or keys.exists() or vault.exists():raise ValueError('New, separate locations required')
    docs,meta=build(plan,translations,out)
    assert [d['id'] for d in docs]==[f'D1-{i:03}' for i in range(21,51)]
    for p in [vault,keys]:p.mkdir(parents=True,mode=0o700)
    for role in 'AB':
        key=secrets.token_bytes(32)
        with os.fdopen(os.open(keys/(role+'.key'),os.O_EXCL|os.O_CREAT|os.O_WRONLY,0o600),'wb') as f:f.write(key)
        packet=docs if role=='A' else [docs[i] for i in np.random.default_rng(SEED+1).permutation(len(docs))]
        seal(key,vault/(role+'.enc'),packet)
        assert packet==recover(key,vault/(role+'.enc'))
        if role=='A':
            seal(key,vault/'manifest.enc',dict(utc=datetime.now(timezone.utc).isoformat(),source=json.loads(plan.read_text()),checks=meta,selection=digest(plan),seed=SEED))
            assert recover(key,vault/'manifest.enc')['checks']==meta
    return meta
