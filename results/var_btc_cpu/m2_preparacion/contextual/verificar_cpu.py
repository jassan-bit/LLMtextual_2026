"""Controles matemáticos de las salidas ya obtenidas. Solo publica agregados."""
from pathlib import Path
import hashlib, json
import numpy as np
from scipy.special import expit
import pandas as pd

def verify(panel,results):
    assert len(panel)==len(results)==16 and len({r['id'] for r in panel})==16
    assert all('2024-04-22'<=r['publish_date']<='2024-12-30' for r in panel)
    assert [r['index'] for r in results]==list(range(16))
    obs=[]
    for i,r in enumerate(results):
        assert 0<r['generated']<1536 and r['seconds']>0
        assert ''.join(r['answers'])=='MCLRU'
        q=[];flips=[];shifts=[];signs=[];weak=[]
        for k,item in r['answers'].items():
            assert type(item['cited']) is bool
            for label in ('original','other'):
                st=item[label]
                assert np.isfinite(list(st.values())).all()
                assert abs(st['margin']-(st['z1']-st['z0']))<1e-12
                assert abs(st['q']-expit(st['margin']))<1e-12
                assert 0<st['mass']<=1+1e-10
                assert abs(st['mass']-st['p0']-st['p1'])<1e-10
                assert abs(st['p1']/st['mass']-st['q'])<1e-10
            first=item['original']['q']
            second=item['other']['q']
            cited,empty=(first,second) if item['cited'] else (second,first)
            weak.append(item['original']['mass']<.5)
            q.append(first)
            flips.append((cited>=.5)!=(empty>=.5))
            shifts.append(abs(cited-empty))
            signs.append(int(cited>=.5)-int(empty>=.5))
        assert len(r['direction'])==2
        for idx,(choice,probs) in enumerate(r['direction']):
            assert list(probs)==['decrease','increase','stable','undetermined'][::1 if idx==0 else -1]
            assert np.isclose(sum(probs.values()),1) and min(probs.values())>=0
            assert choice==max(probs,key=probs.get)
        obs.append(dict(panel='principal' if i<12 else 'contraste',cambios=sum(flips),suben=signs.count(1),bajan=signs.count(-1),afectado=any(flips),cambio_abs=np.mean(shifts),Q=np.mean(q),masa_baja=sum(weak),segundos=r['seconds']))
    a=pd.DataFrame(obs).groupby('panel').agg(titulares=('Q','size'),con_cambios=('afectado','sum'),suben=('suben','sum'),bajan=('bajan','sum'),delta_absoluta_media=('cambio_abs','mean'),Q_media=('Q','mean'),Q_min=('Q','min'),Q_max=('Q','max'),masa_menor_05=('masa_baja','sum'),segundos=('segundos','sum'))
    return a
if __name__=='__main__':
    path=Path('panel16.json')
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='6c5e05ab2eff4a899850082e275bb12c6eb9967e0a8041469cb7c5b21371452f'
    a=verify(json.loads(path.read_text()),[json.loads(s) for s in Path('privado.jsonl').read_text().splitlines()])
    print(a.to_string())
    a.to_csv('controles.csv')
