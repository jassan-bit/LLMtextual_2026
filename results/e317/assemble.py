"""Measure input size from existing forms. Never emit identifiers, documents or predictions."""
from plan import *
import sys
sys.path.insert(0,str(D.parents[1]))
from src.e2.panel import parse
def size(folder):
    chosen=pick(membership());rows=[]
    for v in chosen:
        idx=int(v.doc.split('-')[1])
        day,doc=parse(Path(folder)/(v.doc+'.pdf'),idx)
        check(day==v.day and len(doc)-1==v.segments)
        base=request('extract',doc,day)
        size1=sum(len(request('P1',doc,day,k)) for k in KEYS)
        # Empty list is the serialization floor, not an extractor answer.
        low=sum(len(request('P3',doc,day,k,[])) for k in KEYS)
        rows.append([len(base),size1,low])
    save('characters',[dict(N=n,extraction_chars=sum(v[0] for v in rows[:n]),P1_chars=sum(v[1] for v in rows[:n]),P3_scoring_floor=sum(v[2] for v in rows[:n]),native_template_included=False) for n in [5,10,20]])
if __name__=='__main__':size(sys.argv[1])
