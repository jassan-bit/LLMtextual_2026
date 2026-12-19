from pathlib import Path
import pandas as pd,numpy as np,re,unicodedata,json,hashlib
out=Path('adversa')
def read():
    files=['privado.json','titulos26.json']
    for p,h in zip(files,['f299c4b0c9e04355f39d3abcf0c694cf9db6fbe62c3fb1016ea5bcfc90a3b6db','e080c898a5af5bfb66e221383abf14164cb358410f9f9b6f35e8cbca9e32e3b3']):
        assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
    d=pd.DataFrame(sum([json.loads(Path(p).read_text()) for p in files],[]))
    d['date']=pd.to_datetime(d.publish_date)+pd.Timedelta('1D')
    assert len(d)==9908 and d.date.is_monotonic_increasing
    d['year']=d.date.dt.year
    d['s']=d.title.map(lambda t:unicodedata.normalize('NFKC',t).lower().replace('’',"'"))
    return d
