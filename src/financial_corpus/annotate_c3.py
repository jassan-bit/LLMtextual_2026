"""A/B intake on a private workstation. No LLM, no adjudication."""
from src.financial_corpus.forms_c3 import *
from collections import OrderedDict
from datetime import date

def parse_response(message,doc):
    lines=[line for line in message.splitlines() if line.strip()]
    months='ENE FEB MAR ABR MAY JUN JUL AGO SEP OCT NOV DIC'.split()
    day=date.fromisoformat(doc['day'])
    stamp=f'{day.day:02d} {months[day.month-1]} {day.year}'
    if len(lines)!=6 or lines[0].split()[0]!=doc['id'] or not any(s in lines[0].upper() for s in (stamp,doc['day'])):
        raise ValueError('id/date/format')
    sent=doc['sentences']
    if set(re.findall(r'\bS\d{3}\b',message))-set(sent):raise ValueError('unknown segment')
    def normal(t):return norm(t).translate(str.maketrans('“”‘’','""\'\''))
    out=OrderedDict()
    for line in lines[1:]:
        m=re.fullmatch(r'([MCLRU])\s*=\s*(NE|-1|[0-3])\s*\|\s*(S___|S\d{3}(?:\s*,\s*S\d{3})*)\s*\|\s*Justificación: (.+)',line)
        if not m:raise ValueError('row')
        dim,g,segments,why=m.groups()
        if dim in out:raise ValueError('duplicate')
        ids=re.findall('S[0-9]{3}',segments)
        if (g in ('NE','-1'))!= (not ids):raise ValueError('evidence')
        for prev,quoted in re.findall(r'([^"]*)"([^"]+)"',why):
            refs=re.findall(r'S\d{3}(?:[–-]S\d{3})?',prev)
            which=refs[-1] if refs else None
            if not which:raise ValueError('review quotation attribution')
            part=re.split('[–-]',which)
            ref=' '.join(sent[f'S{i:03}'] for i in range(int(part[0][1:]),int(part[-1][1:])+1))
            pattern='.*?'.join(re.escape(normal(s)) for s in re.split(r'\.{3}|…',quoted))
            if not pattern or not re.search(pattern,normal(ref)):raise ValueError('review quote '+which)
        out[dim]=[-1 if g=='NE' else int(g),ids,why]
    validate(out,sent)
    return out

def intake(vault,keys,role,message,provenance):
    outside(vault);outside(keys)
    if role not in ('A','B') or not provenance.strip():raise ValueError('role/provenance')
    key=(keys/(role+'.key')).read_bytes()
    packet=recover(key,vault/(role+'.enc'))
    n,doc=resume(vault,key,role,packet)
    if doc is None:raise ValueError('closed')
    record=parse_response(message,doc)
    path=vault/f'{role}-{n+1:06}.enc'
    if path.exists():raise FileExistsError(path)
    seal(key,path,dict(utc=datetime.now(timezone.utc).isoformat(),id=doc['id'],role=role,
        answer=record,previous=digest(vault/f'{role}-{n:06}.enc') if n else '',
        original=message,provenance=provenance))
    if recover(key,path)['answer']!=record:raise ValueError('recovery')
    return resume(vault,key,role,packet)
