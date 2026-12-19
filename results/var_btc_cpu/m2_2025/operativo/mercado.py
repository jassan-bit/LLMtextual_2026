"""Descarga de archivos públicos de Binance Spot y control contra velas diarias."""
import requests,hashlib,zipfile,time,datetime as dt
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pandas as pd,numpy as np
out=Path('privado_transicion')
out.mkdir(mode=0o700,exist_ok=True)
start=pd.Timestamp('2026-09-01',tz='UTC')
end=pd.Timestamp('2026-12-19',tz='UTC')
def fetch(url,p):
    path=out/p
    if not path.exists():
        for n in range(3):
            try:
                r=requests.get(url,timeout=45);r.raise_for_status()
                path.write_bytes(r.content)
                break
            except requests.RequestException:
                if n==2:raise
                time.sleep(2)
    return path
def recover(date):
    freq='monthly' if len(date)==7 else 'daily'
    name=f'BTCUSDT-1m-{date}.zip'
    url=f'https://data.binance.vision/data/spot/{freq}/klines/BTCUSDT/1m/'+name
    try:
        path=fetch(url,name)
        expected=fetch(url+'.CHECKSUM',name+'.CHECKSUM').read_text().split()[0]
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError('checksum')
        df=pd.read_csv(path,header=None,usecols=[0,4,6],dtype=str)
        us=df[0].astype('int64').to_numpy()
        stamp=pd.Timestamp(date,tz='UTC')
        dates=pd.date_range(stamp,periods=stamp.days_in_month if freq=='monthly' else 1)
        if not np.array_equal(us,stamp.value//1000+np.arange(1440*len(dates))*60000000):raise ValueError('minutos')
        if not ((df[6].astype('int64')-us==59999999).all() and (df[4].astype(float)>0).all()):raise ValueError('cierres')
        return pd.Series(df[4].values[1439::1440],index=dates)
    except Exception as e:
        print(date,type(e).__name__,str(e)[:90],flush=True);return pd.Series(dtype=str)
def main():
    with ThreadPoolExecutor(4) as ex:
        data=list(ex.map(recover,['2026-09','2026-10','2026-11']+['2026-12-%02d'%i for i in range(1,19)]))
    vi=pd.concat([x for x in data if len(x)]) if any(map(len,data)) else pd.Series(dtype=str)
    query=f'https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1d&startTime={start.value//1000000}&endTime={end.value//1000000-1}'
    raw=pd.read_json(fetch(query,'spot_109.json'),dtype=False)
    days=pd.date_range(start,end,inclusive='left')
    if not pd.DatetimeIndex(pd.to_datetime(raw[0],unit='ms',utc=True)).equals(days) or not (raw[6]-raw[0]==86399999).all():raise ValueError('API')
    frame=pd.DataFrame({'api':raw[4].values,'archivo':vi.reindex(days)},index=days)
    frame['coincide']=frame.api.astype(float)==frame.archivo.astype(float)
    frame.to_csv(out/'control.csv')
    print(frame.groupby(frame.index.month).agg({'api':'count','archivo':'count','coincide':'sum'}))
    print('faltantes o discrepancias',frame.index[~frame.coincide].strftime('%Y-%m-%d').tolist())
if __name__=='__main__':main()
