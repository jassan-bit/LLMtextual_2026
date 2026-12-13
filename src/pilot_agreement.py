"""Pre-consensus agreement for the independent local reading forms. Never create a gold label."""
from .common import *
from .evaluation import agreement,agreement_ci
from .pilot_metrics import GRADES
from collections import defaultdict
import argparse

def collect(response,packet,role):
    tags=read(PRO/'annotation/assignment.csv')
    tags=tags[(tags.reader_slot==role)&(tags['round']=='double')]
    if response['signature']!=digest(packet) or response['rubric']!='v2':
        raise ValueError('Signature or rubric mismatch')
    keys={json.loads(line)['id']:json.loads(line)['document'] for line in packet.read_text().splitlines()}
    if not set(tags.packet)<=set(keys):raise ValueError('Reader assignment mismatch')
    clean={}
    for t in tags.itertuples():
        for d in DIM:
            item=response['answers'].get(t.packet+'-'+d)
            if item is None or item.get('checked') is not True:continue
            g=item['grade'];spans=set()
            if g not in GRADES or not item['reason'].strip():raise ValueError('Incomplete grade')
            if g=='NE':
                if not item['missing'].strip():raise ValueError('Unexplained abstention')
            else:
                if any(not item[k].strip() for k in ['event','actor','exposure']):raise ValueError('Missing episode')
                for row in re.split(r'\r?\n(?=(?:S\d{3,}|T000) \| )',item['citations']):
                    sid,quote=row.split(' | ',1)
                    if not quote.strip() or quote not in keys[t.packet].get(sid,''):raise ValueError('Invalid citation')
                    spans.add(sid)
            clean[(t.version,d)]=(g,spans,t.group)
    return clean
def pair(a,b,B=10000):
    out=[]
    for d in DIM:
        available=sorted(k for k in set(a)&set(b) if k[1]==d)
        z=dict(signal=d,paired=len(available),unpaired_or_pending=40-len(available))
        if not available:
            out.append(z);continue
        if any(a[k][2]!=b[k][2] for k in available):raise ValueError('Group mismatch')
        x=[a[k][0] for k in available];y=[b[k][0] for k in available]
        g=[a[k][2] for k in available]
        j=[len(a[k][1]&b[k][1])/len(a[k][1]|b[k][1]) for k in available if a[k][1] and b[k][1]]
        z.update(agreement(x,y),jaccard=float(np.mean(j)) if j else None,jaccard_pairs=len(j),
                 ne_A=x.count('NE'),ne_B=y.count('NE'))
        if len(set(g))>1:z['bootstrap']=agreement_ci(x,y,g,B=B)
        out.append(z)
    return out
def finite(x):
    if isinstance(x,dict):return {k:finite(v) for k,v in x.items()}
    if isinstance(x,list):return [finite(v) for v in x]
    return None if isinstance(x,(float,np.floating)) and not np.isfinite(x) else x
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('reader_A',type=Path);parser.add_argument('reader_B',type=Path)
    files=parser.parse_args()
    a,b=[collect(json.loads(path.read_text()),RAW/('local_packet_'+role+'.jsonl'),role) for role,path in zip('AB',[files.reader_A,files.reader_B])]
    print(json.dumps(finite(pair(a,b)),indent=2,allow_nan=False,default=lambda x:x.item()))

