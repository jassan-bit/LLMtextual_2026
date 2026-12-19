"""Registro local privado, sin activación ni envío automático. Requiere un directorio exclusivo."""
import json,sqlite3,os,re,math,hashlib
from pathlib import Path
from datetime import datetime,timezone,timedelta
MODELS={'M0','M1','M1-D','M2-L','M2-Q','M2-C'}
def utc():return datetime.now(timezone.utc)
def hashtext(s):return hashlib.sha256(s.encode()).hexdigest()
def require(ok):
    if not ok:raise ValueError('Registro inválido')
def validate(day,stamp,pred,hashes):
    start=datetime.strptime(day,'%Y-%m-%d').replace(tzinfo=timezone.utc)
    require(start.year==2027 and start.date().isoformat()==day and start<=stamp<=start+timedelta(minutes=5))
    require(set(pred)==MODELS and set(hashes)=={'datos','codigo','parametros','entorno','entrada_textual'})
    require(all(re.fullmatch('[0-9a-f]{64}',v) for v in hashes.values()))
    for pair in pred.values():
        require(set(pair)=={'q05','q01'} and all(type(v) in (float,int) and math.isfinite(v) for v in pair.values()))
        require(pair['q01']<=pair['q05']+1e-8 and max(pair.values())<=1e-8)
def verify(db):
    prev='0'*64
    for day,s,h in db.execute('SELECT dia,cuerpo,huella FROM registro ORDER BY dia'):
        r=json.loads(s)
        require(r['dia']==day and r['anterior']==prev and hashtext(s)==h)
        validate(day,datetime.fromisoformat(r['utc']),r['pred'],r['hashes'])
        prev=h
    return prev
def write(folder,day,pred,hashes):
    folder=Path(folder)
    require(folder.is_dir() and not folder.is_symlink() and not folder.stat().st_mode&0o077)
    path=folder/'registro.sqlite'
    if not path.exists():os.close(os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600))
    require(not path.is_symlink() and not path.stat().st_mode&0o077)
    db=sqlite3.connect(path)
    try:
        db.execute('PRAGMA synchronous=FULL')
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE TABLE IF NOT EXISTS registro(dia TEXT PRIMARY KEY,cuerpo TEXT NOT NULL,huella TEXT UNIQUE NOT NULL)')
        prev=verify(db)
        last=db.execute('SELECT MAX(dia) FROM registro').fetchone()[0]
        require(last is None or day>last)
        now=utc()
        validate(day,now,pred,hashes)
        s=json.dumps(dict(dia=day,utc=now.isoformat(),pred=pred,hashes=hashes,anterior=prev),sort_keys=True,allow_nan=False)
        db.execute('INSERT INTO registro VALUES(?,?,?)',(day,s,hashtext(s)))
        validate(day,utc(),pred,hashes)
        db.commit()
        return hashtext(s)
    finally:db.close()
