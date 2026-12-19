"""Desde el directorio de insumos. Solo lee pronósticos ya calculados."""
from pathlib import Path
import hashlib,io,zipfile,json
import pandas as pd,numpy as np
out=Path(__file__).resolve().parent
def check(data,h):
    if hashlib.sha256(data).hexdigest()!=h:raise ValueError('Huella de insumo inesperada')
    return io.BytesIO(data)
def save(f,rows):
    pd.DataFrame(rows).to_csv(out/(f+'.csv'),index=False,float_format='%.10g')
def inputs():
    a=pd.read_csv(check(Path('market.csv').read_bytes(),'29365e4453e209e1e217cf29136ecdc5eb1025066a7fe59f86d2bbeda4ceaec0')).query("symbol=='BTCUSDT' and complete").set_index('date').close
    b=pd.read_csv(check(Path('cierres.csv').read_bytes().rstrip()+b'\n','6d1e93a4472a9d1dded7225198f32c9ca936112ddc14bc7d6439a96d999d6622'),index_col=0).BTCUSDT
    with zipfile.ZipFile('BTC_transicion_20260901_20261218.zip') as z:
        get=lambda f,h:check(z.read('privado_transicion/'+f),h)
        c=pd.read_csv(get('control.csv','ba89da2364ca20f6552e4ebe0974ff7457afa30d0a5649f84380cb5660e2081f'),index_col=0)
        x=pd.read_csv(get('predictores.csv','4b14deaf5c26338aec972462e67826e24c804dd23501a4a6970b5ab3a3219a8b'),index_col=0,parse_dates=True)
        news=pd.DataFrame(json.load(get('textos.json','ee63c5945db5619b35724a29b80bb2971ba4f62296a3d37a00b3cbeb883081bc')))
    p=dict(np.load(check(Path('CAViaR_BTC_exploratorio_717.npz').read_bytes(),'9c16485c8ab816d91d1a11e65a1a09540dd513b00f9a3596ce6fc55a8c0a2ddc'),allow_pickle=False))
    s=pd.concat([a,b,c.archivo]);s.index=pd.to_datetime(s.index,utc=True).tz_localize(None)
    assert s.index.is_unique and c.coincide.all() and s.index.max()==pd.Timestamp('2026-12-18')
    ret=100*np.log(s.asfreq('D')).diff()
    x=x.loc['2025':].copy()
    assert x.index.equals(pd.date_range('2025-01-01','2026-12-18')) and len(x)==717
    assert all(v.shape==(717,2) and np.isfinite(v).all() and (v[:,1]<=v[:,0]).all() for v in p.values())
    x['y']=ret
    vol=ret.rolling(20,min_periods=20).std(ddof=1).shift(1)
    x['vol']=vol
    assert x.notna().all().all()
    for key,begin in [('S','2024-04-23'),('largo','2020-01-01')]:
        v=vol.loc[begin:].dropna().values
        u=[]
        for i in range(len(v)-717,len(v)):
            u.append(((v[:i]<v[i]).sum()+.5*(v[:i]==v[i]).sum())/i)
        if key=='S':assert len(v)==970
        x[key]=u
    news['date']=pd.to_datetime(news.publish_date)+pd.Timedelta(days=1)
    share=pd.crosstab(news.date,news.media_name)
    np.testing.assert_allclose(np.log1p(share.sum(axis=1)),x.loc[share.index,'logn'])
    return x,p,share,ret
def calc(y,p,j):
    a=[.05,.01][j]
    return {k:(y-v[:,j])*(a-(y<v[:,j]).astype(float)) for k,v in p.items()}
def resample(n,b):
    start=np.random.default_rng(20261218).integers(n,size=(5000,(n+b-1)//b,1))
    ix=((start+np.arange(b))%n).reshape(5000,-1)[:,:n]
    return np.bincount((ix+n*np.arange(5000)[:,None]).ravel(),minlength=5000*n).reshape(5000,n).astype(float)
def gain(u,v):return 100*(1-v.mean()/u.mean())
def main():
    x,p,share,r=inputs();y=x.y.values;s=x.S.values;n=len(s)
    high=s>=.75
    masks=dict(total=np.ones(n,bool),resto=~high,estres=high,baja=s<.25,moderada=(s>=.25)&(s<.5),alta=(s>=.5)&(s<.75),extrema=s>=.90)
    reg=[];stats=[];sens=[];segments=[];episodes=[];sources=[]
    prev=pd.read_csv('prev.csv').query("periodo=='total'").set_index(['modelo','alfa'])
    for name,m in masks.items():
        sub=x[m]
        reg.append(dict(grupo=name,n=m.sum(),vol_media=sub.vol.mean(),dias_con_noticias=(sub.logn>0).sum(),dias_Q=(sub.Q!=0).sum(),dias_L=(sub.L!=0).sum(),dias_C=(sub.C!=0).sum()))
        w=share.loc[share.index.isin(sub.index)]
        sources.append(dict(grupo=name,dias=len(w),titulares=w.values.sum(),**w.sum().to_dict()))
    for j,a in enumerate([.05,.01]):
        L=calc(y,p,j)
        for name,m in masks.items():
            for k,l in L.items():
                exc=(y[m]<p[k][m,j]).sum()
                if name=='total':
                    old=prev.loc[k,a]
                    assert abs(l.mean()-old.QL)<1e-10 and old.excepciones==exc
                stats.append(dict(alfa=a,grupo=name,modelo=k,n=m.sum(),QL=l[m].mean(),excepciones=exc,cobertura=1-exc/m.sum()))
        u,v=L['M2-L'],L['M2-Q'];d=u-v
        for tag,h in [('panel',high),('desde2020',x.largo.values>=.75)]:
            for period,m in [('total',masks['total']),('2025',x.index.year==2025),('ene_ago26',(x.index.year==2026)&(x.index.month<=8)),('transicion',x.index>='2026-09-01')]:
                for label,idx in [('estres',m&h),('resto',m&~h)]:
                    if idx.sum():segments.append(dict(alfa=a,historia=tag,periodo=period,grupo=label,n=idx.sum(),ganancia=gain(u[idx],v[idx]),d_media=d[idx].mean()))
        starts=np.where(high&~np.r_[False,high[:-1]])[0]
        ends=np.where(high&~np.r_[high[1:],False])[0]
        for i,(l,t) in enumerate(zip(starts,ends)):
            keep=high.copy();keep[l:t+1]=False
            episodes.append(dict(alfa=a,episodio=i+1,inicio=x.index[l].date(),fin=x.index[t].date(),dias=t-l+1,aporte_d=d[l:t+1].sum(),ganancia_sin_episodio=gain(u[keep],v[keep])))
        for b in [14,7,28]:
            W=resample(n,b)
            for base,cand in [('M2-L','M2-Q'),('M0','M2-Q'),('placebo7','M2-Q'),('M2-L','placebo7'),('M2-Q','M2-C')]:
                U,V=L[base],L[cand];D=U-V
                def row(label,point,z):
                    z=z[np.isfinite(z)]
                    lo,hi=np.percentile(z,[2.5,97.5])
                    sens.append(dict(alfa=a,bloque=b,base=base,candidato=cand,medida=label,estimacion=point,inf=lo,sup=hi,replicas=len(z)))
                g={};dif={}
                for label,m in masks.items():
                    if base!='M2-L' or cand!='M2-Q':
                        if label not in ('estres','resto','total'):continue
                    a1=W@(U*m);a2=W@(V*m);nm=W@m
                    with np.errstate(invalid='ignore',divide='ignore'):
                        g[label]=100*(1-a2/a1);dif[label]=(a1-a2)/nm
                    row('ganancia_'+label,gain(U[m],V[m]),g[label])
                    row('d_'+label,D[m].mean(),dif[label])
                row('contraste_d',D[high].mean()-D[~high].mean(),dif['estres']-dif['resto'])
                row('contraste_pp',gain(U[high],V[high])-gain(U[~high],V[~high]),g['estres']-g['resto'])
                mu=W@s/n
                row('pendiente_d',np.cov(s,D,ddof=0)[0,1]/s.var(),(W@(s*D)/n-mu*(W@D/n))/(W@(s*s)/n-mu**2))
    for f,rows in [('regimenes',reg),('metricas',stats),('contrastes',sens),('periodos',segments),('episodios',episodes),('medios_transicion',sources)]:save(f,rows)
if __name__=='__main__':main()
