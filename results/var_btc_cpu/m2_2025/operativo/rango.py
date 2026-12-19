"""Solo matrices. No se invoca fit de CAViaR."""
import json,sys,re,hashlib
from pathlib import Path
from unittest.mock import patch
import pandas as pd,numpy as np
from .motor import design
from presion.diseno import data
from editorial.estudio import read
from horizonte.piloto import project
import adversa.datos as ad
def main(market,lex):
    assert __debug__ and hashlib.sha256(Path(lex).read_bytes()).hexdigest()=='98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880'
    cfg=json.loads(Path('protocolo_2027/diseno.json').read_text())
    p=Path('privado_transicion')
    x=np.load(p/'extra.npz',allow_pickle=False)['x']
    assert x.shape==(1145,1536) and np.max(abs(np.linalg.norm(x,axis=1)-1))<1e-5
    g=pd.DataFrame(json.loads((p/'textos.json').read_text()))
    g['date']=pd.to_datetime(g.publish_date)+pd.Timedelta(days=1)
    g['year']=g.date.dt.year
    g['s']=g.title.str.normalize('NFKC').str.lower().str.replace('’',"'")
    full=pd.concat([ad.read(),g],ignore_index=True)
    with patch('presion.diseno.read',return_value=full):d=data()
    dates,i,j,X=read()
    dates=pd.DatetimeIndex(sorted(d.date.unique()))
    media=pd.Categorical(d.media_name,categories=['bitcoin.com','newsbtc.com','yahoo.com']).codes
    assert np.array_equal(media[:9908],j)
    v=(dates,dates.get_indexer(d.date),media,np.vstack([X,x]))
    with patch('presion.piloto.vectors',return_value=v),patch('horizonte.piloto.vectors',return_value=v),patch('horizonte.piloto.write'):
        project(d)
    words=set(pd.read_csv(lex).term)
    def density(t):
        w=re.findall('[a-z]+',t.lower())
        return 1000*sum(k in words for k in w)/len(w)
    F=d.modal.astype(int)
    daily=pd.DataFrame(dict(D=d.title.map(density),L=F*d['T'],Q=F*d.Q,C=F*d.Q*(d.Qh>0))).groupby(d.date)
    z=daily.mean().reindex(pd.date_range('2024-04-23','2026-12-18'),fill_value=0.)
    z['logn']=np.log1p(daily.size().reindex(z.index,fill_value=0))
    a=pd.read_csv(market).query("symbol=='BTCUSDT' and complete")
    b=pd.read_csv('cierres.csv',index_col=0).BTCUSDT
    c=pd.read_csv(p/'control.csv',index_col=0)
    assert c.coincide.all()
    s=pd.concat([a.set_index('date').close,b,c.archivo])
    s.index=pd.to_datetime(s.index,utc=True).tz_localize(None)
    assert s.index.is_unique and len(z)==970
    lag=100*np.log(s.asfreq('D')).diff().shift().loc[z.index].values
    records=[]
    for n in [253,861,970]:
        for key,cols in cfg['modelos'].items():
            for rho in cfg['rejilla']:
                h,G,scale=design(lag[:n],z[cols].values[:n],rho,n)
                norms=np.linalg.norm(h,axis=0)
                records.append([n,key,rho,h.shape[1],np.linalg.matrix_rank(h),np.linalg.cond(h/norms)])
    pd.DataFrame(records,columns='dias modelo rho columnas rango condicion_columnas_unitarias'.split()).to_csv('operativo/rangos.csv',index=False,float_format='%.8g')
    z.to_csv(p/'predictores.csv')
if __name__=='__main__':main(*sys.argv[1:])
