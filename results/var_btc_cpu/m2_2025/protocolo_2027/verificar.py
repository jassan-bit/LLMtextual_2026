"""Verificar el protocolo en un checkout del repositorio. No carga datos ni estima modelos."""
from datetime import date,timedelta
import json,hashlib,csv
from pathlib import Path
p=Path(__file__).resolve().parent
def require(ok,reason):
    if not ok:raise ValueError(reason)
def run():
    for line in (p/'SHA256SUMS').read_text().splitlines():
        sha,name=line.split('  ')
        require(hashlib.sha256((p/name).read_bytes()).hexdigest()==sha,name)
    s=json.loads((p/'diseno.json').read_text())
    for path,sha in s['git_blobs'].items():
        data=(p.parents[3]/path).read_bytes()
        header=('blob '+str(len(data))).encode()+bytes([0])
        require(hashlib.sha1(header+data).hexdigest()==sha,path)
    rows=list(csv.DictReader((p/'inventario.csv').read_text().splitlines()))
    require([sum(int(r[c]) for r in rows) for c in ['dias','activos','titulares','vectores']]==[861,856,9908,9908],'inventario')
    start=date.fromisoformat(s['desarrollo'][0])
    for key,n in [('desarrollo',861),('transicion',122),('reserva',365)]:
        a,b=map(date.fromisoformat,s[key])
        require(a==start and (b-a).days+1==n,key)
        start=b+timedelta(days=1)
    require(s['modelos']['M2-L'][:-1]==s['modelos']['M2-Q'][:-1]==s['modelos']['M1-D'],'comparabilidad')
    require(len(s['modelos'])==6 and s['primaria']['alfa']==.05 and s['estado']=='congelado_sin_activar','diseño')
    print('Integridad y calendario correctos. La reserva sigue sin activar.')
if __name__=='__main__':run()
