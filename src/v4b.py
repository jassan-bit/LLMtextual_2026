"""V4-B protocol. All grades on the wire are integers. No inference at import."""
import json
from copy import deepcopy
from pathlib import Path
from collections import Counter
from . import structured_v3 as old

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'protocol/v4b'
ARMS=('V4-B1','V4-B2')
CODES=(-1,0,1,2,3)

def grade(x):
    if type(x) is not int or x not in CODES:
        raise ValueError('Invalid or missing grade')
    return x

def mask(x):
    return (0,None) if grade(x)==-1 else (1,x)

def recode(form,inverse=False):
    result=deepcopy(form)
    for item in result['answers'].values():
        if item.get('pending_confirmation') or not item.get('checked') or not item.get('source_reviewed'):
            raise ValueError('Unconfirmed reading')
        for row in [item]+item['episodes']:
            g=row['grade']
            if inverse:
                row['grade']='NE' if grade(g)==-1 else str(g)
            else:
                row['grade']=['NE','0','1','2','3'].index(g)-1
    return result

def convert(folder,dest):
    dest=Path(dest).resolve()
    if dest.is_relative_to(ROOT): raise ValueError('Private copies must stay outside repository')
    dest.mkdir(mode=0o700,parents=True,exist_ok=True)
    summary={}
    for role,name,n in [('A','lectura_A.json',62),('B','lectura_B_humano_IA.json',63)]:
        src=Path(folder)/name
        original=json.loads(src.read_text(encoding='utf-8-sig'))
        copy=recode(original)
        counts=Counter(r['grade'] for r in copy['answers'].values())
        if original['role']!=role or counts!={-1:n,1:85-n} or recode(copy,True)!=original:
            raise ValueError('Round trip or frozen panel mismatch')
        target=dest/('v4b_'+name)
        with target.open('x') as f: json.dump(copy,f,ensure_ascii=False)
        if recode(json.loads(target.read_text()),True)!=original: raise ValueError('Disk verification')
        summary[role]=dict(counts=dict(counts),roundtrip=True,rows=sum(counts.values()))
    return summary

def prompt(source,arm):
    if arm not in ARMS: raise ValueError(arm)
    old.check_source(source)
    return (DIR/(arm+'.txt')).read_text()+json.dumps(source,ensure_ascii=False)

class Wire(old.Wire):
    def __init__(self,source,arm,limit=2048,order=old.ORDER):
        if arm not in ARMS: raise ValueError(arm)
        self.arm=arm
        super().__init__(source,limit,order)

    def advance(self,action,v):
        if action=='head':
            if self.arm==ARMS[1]: self.choices('gate',b'0,',b'1,')
            else: self.choices('label',b'-1',b'0',b'1',b'2',b'3')
        elif action=='gate':
            self.choices('label',*( [b'-1'] if v==b'0,' else [b'0',b'1',b'2',b'3']))
        elif action in ('label','assigned'):
            # Preserve the V3.1 internal state and budget logic.
            super().advance(action,b'"NE"' if v==b'-1' else b'"'+v+b'"')
        elif action=='level':
            self.choices('assigned',*(str(i).encode() for i in range(int(self.grade[1:2])+1)))
        else: super().advance(action,v)

    def reserve(self):
        if self.action=='gate': return 2-len(self.prefix)+4+4+7+3*4+1+3+2+self.width+5
        return super().reserve()+2*int(self.action=='head' and self.arm==ARMS[1])

def verify(raw,source,arm):
    state=Wire(source,arm,4096).feed(raw.encode())
    if not state or state.action!='complete': raise ValueError('Invalid integer wire')
    original=json.loads(raw)
    legacy=[]
    for d,*fields in deepcopy(original):
        g,why,missing,episodes=fields[-4:]
        for ep in episodes: ep[3]=str(grade(ep[3]))
        legacy.append([d,'NE' if grade(g)==-1 else str(g),why,missing,episodes])
    records,flags=old.expand(json.dumps(legacy,separators=(',',':'),ensure_ascii=False),source)
    for row in records:
        row['grade']=-1 if row['grade']=='NE' else int(row['grade'])
        row['E']=mask(row['grade'])[0]
        for ep in row['episodes']: ep['grade']=int(ep['grade'])
    return dict(original=original,verified=records,flags=flags)

class Guard(old.Guard):
    def __init__(self,vocabulary,source,offset,stops,arm):
        super().__init__(vocabulary,source,offset,stops)
        self.state=Wire(source,arm)

    def result(self,ids):
        raw,complete,eos=self.finish(ids)
        out=dict(raw=raw,token_ids=ids,complete=complete,stop='EOS' if eos else 'limit',
                 output_tokens=len(ids),changed_argmax=self.forced,flags=[],verified=None)
        if complete and eos:
            out.update(verify(raw,self.state.source,self.state.arm))
        else: out['complete']=False
        return out

def synthetic(arm):
    s={'T000':'BTC','S001':'The position lost value.'}
    rows=[]
    for d,g in zip(old.ORDER,CODES):
        rows.append([d]+([int(g>=0)] if arm==ARMS[1] else [])+
            [g,'Control','Missing comparison' if g<0 else None,
             [] if g<0 else [['Party','Change','BTC',g,['S001']]]])
    return s,json.dumps(rows,separators=(',',':'))

def tokenizer_check(tok,arm):
    s,raw=synthetic(arm)
    ids=tok.encode(raw,add_special_tokens=False)
    if hasattr(ids,'ids'): ids=ids.ids
    if tok.decode(ids)!=raw: raise ValueError('Tokenizer changed compact JSON')
    state=Wire(s,arm)
    for i in ids:
        state=state.feed(tok.decode([i]).encode())
        if state is None: raise ValueError('Token boundary rejected')
    if state.action!='complete': raise ValueError('Incomplete fixture')
    verify(raw,s,arm)
    return len(ids)
