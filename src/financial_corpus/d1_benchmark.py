"""CPU-only metadata checks. Never load model weights or reserved outcomes."""
import csv
import hashlib
from itertools import combinations
from pathlib import Path

P=Path("protocol")
PARTS=('train','calibration','validation','test2025','test2026')
FIELDS=('id_version','id_noticia','group_id','canonical','sha256_version_textual')

def check_panels(panels,fields):
    for name,rows in panels.items():
        if not rows or any(not row.get(k) for row in rows for k in fields):
            raise ValueError('missing data '+name)
    for a,b in combinations(panels,2):
        for field in fields:
            if {r[field] for r in panels[a]} & {r[field] for r in panels[b]}:
                raise ValueError(f'overlap {a} {b} {field}')

def preflight():
    plan=(P/'preregistration.md').read_text()
    def load(path):
        if f'**{path}** · '+hashlib.sha256(path.read_bytes()).hexdigest() not in plan:
            raise ValueError('checksum '+str(path))
        with path.open() as f:return list(csv.DictReader(f))
    panels={name:load(P/'splits'/(name+'.csv')) for name in PARTS}
    check_panels(panels,FIELDS)
    candidates=[r for r in load(P/'models.csv') if r['role']=='candidate']
    if {r['id'] for r in candidates}!={f'M{i}' for i in range(1,11)} or len(candidates)!=10:
        raise ValueError('candidates')
    return dict(counts={k:len(v) for k,v in panels.items()},candidates=len(candidates),
                revisions_pending=sum(not(r['revision_sha'] and r['tokenizer_sha']) for r in candidates),
                selection='blocked until independent D2 and D3 are frozen')

def future_panels(development,selection,confirmation):
    check_panels(dict(development=development,D2=selection,D3=confirmation),
                 ('canonical','event','story','version'))
    if max(r['date'] for r in selection)>=min(r['date'] for r in confirmation):
        raise ValueError('D3 must follow D2')

if __name__=='__main__':print(preflight())
