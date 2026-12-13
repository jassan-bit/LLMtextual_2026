"""Rebuild bibliographic flow from frozen exports and explicit human-readable screening decisions."""
from .common import *
from collections import Counter
import re
BASE=PRO/'review'
DEST=RES/'review'
def run():
    DEST.mkdir(exist_ok=True,parents=True)
    queries=read(BASE/'queries.csv')
    report=read(BASE/'screening.csv')
    studies=read(BASE/'studies.csv')
    matrix=read(BASE/'matrix.csv')
    files=[]
    for q in queries.itertuples():
        file=BASE/q.file
        assert digest(file)==q.sha256
        items=read(file)
        assert len(items)==q.exported
        if q.found!='ND':assert int(q.found)==len(items)
        else:assert not len(items) and '429' in q.scope
        files.append(items)
    raw=pd.concat(files,ignore_index=True)
    assert raw.id.is_unique and report.id.is_unique and set(raw.id)==set(report.id)
    match=raw.merge(report,on='id',validate='one_to_one')
    assert match.reason.ne('').all()
    names=['duplicado','excluido al cribar','no recuperado','excluido al leer','incluido']
    assert set(match.status)==set(names)
    du,pre,missing,ex,yes=[int(match.status.eq(k).sum()) for k in names]
    used=match.query("status=='incluido'")
    assert set(match[match.status==names[0]].link)<=set(match[match.status!=names[0]].id)
    assert set(used.study)==set(studies.study)==set(matrix.study)
    assert not matrix.duplicated(['study','model']).any()
    assert set(studies.url)==set(matrix.url)
    assert match[match.status.isin(names[3:])].pdf_sha256.str.fullmatch('[a-f0-9]{64}').all()
    flow=dict(total=len(raw),prior=len(files[0]),new=len(raw)-len(files[0]),duplicates=du,screened=len(raw)-du,
        screen_out=pre,sought=len(raw)-du-pre,missing=missing,assessed=ex+yes,excluded=ex,included=yes,
        studies=used.study.nunique(),pairs=len(matrix),direct=matrix.query("evidence=='directa'").study.nunique())
    assert flow['assessed']==flow['sought']-missing
    js(DEST/'flow.json',flow)
    save(match.groupby(['status','reason']).size().rename('n').reset_index(),DEST/'reasons.csv')
    reg=read(PRO/'models.csv')
    ids={r.model_id.split('/')[-1]:r.id for r in reg.itertuples()}
    dc=matrix.query("version_level=='versión'").groupby('model').study.nunique().to_dict()
    for m,i in ids.items():
        if i in ('B1','B2','B3'):dc.setdefault(m,0)
    rows=[dict(model=m,studies=n,code=ids.get(m,'externo')) for m,n in dc.items()]
    save(sorted(rows,key=lambda r:(-r['studies'],r['model'])),DEST/'frequencies.csv')
    save(matrix[matrix.version_level!='versión'],DEST/'aliases.csv')
    return flow
if __name__=='__main__':print(run())
