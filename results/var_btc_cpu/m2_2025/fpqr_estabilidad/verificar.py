"""Recalcular por códigos de fecha y contraste de medias, sin agrupar por índice de pandas."""
from piloto import read,check,out,digest
import numpy as np,pandas as pd,json
from scipy.linalg import svd
from scipy.stats import pearsonr
z,docs,x=read()
idx=z.index.get_indexer(docs.target)
check(idx.min()>=0)
y=z.hit05.values
def daily(mask):
    count=np.bincount(idx[mask],minlength=len(z))
    a=np.zeros((len(z),x.shape[1]))
    np.add.at(a,idx[mask],x[mask])
    ok=count>0
    return a[ok]/count[ok,None],ok
def calc(a,h):
    d=a[h==0].mean(0)-a[h==1].mean(0)
    return d/np.linalg.norm(d)
def pc(a):
    return svd(a-a.mean(0),full_matrices=False,lapack_driver='gesdd')[2][0]
def eq(a,b):np.testing.assert_allclose(a,b,atol=1e-9,rtol=0)
X,_=daily(np.ones(len(idx),bool))
w=calc(X,y);p=pc(X)
saved=pd.read_csv(out/'direccion.csv',float_precision='round_trip')
eq(saved.direccion,w);eq(saved.centro,X.mean(0))
eq(pd.read_csv('privado_fpqr.csv').F,(X-X.mean(0))@w)
def verify(t,a,h,orig):
    v=calc(a,h)
    eq(t.cos_F,w@v)
    eq(t.corr_F_final,pearsonr(orig@w,a@v).statistic)
    u=pc(a)
    if p@u<0:u=-u
    eq(t.cos_PC,p@u)
    eq(t.corr_PC_final,pearsonr(orig@p,a@u).statistic)
s=pd.read_csv(out/'fuentes.csv')
for t in s.itertuples():
    a,ok=daily((docs.media_name!=t.fuente).values)
    check(ok.sum()==t.dias and sum(y[ok])==t.excepciones)
    verify(t,a,y[ok],X[ok])
e=pd.read_csv(out/'episodios.csv')
events=[]
for dt in z.index[y==1]:
    if not events or (dt-events[-1][-1]).days>7:events.append([])
    events[-1].append(dt)
for t in e.itertuples():
    hits=events[t.episodio-1]
    drop=hits if t.modo=='solo_excepciones' else pd.date_range(hits[0],hits[-1])
    ok=~z.index.isin(drop)
    verify(t,X[ok],y[ok],X[ok])
m=z.index.year==2025
t=pd.read_csv(out/'temporal.csv').iloc[-1]
eq(t.cos_F,calc(X[m],y[m])@calc(X[~m],y[~m]))
eq(t.cos_PC,abs(pc(X[m])@pc(X[~m])))
d=pd.read_csv(out/'redundancia.csv').query("factor=='F'")
check(len(events)==18 and len(e)==36 and len(s)==3 and len(d)==3)
r=e[e.modo=='intervalo']
result={'direccion':bool(abs(np.linalg.norm(w)-1)<1e-10),'episodios':bool(min(r.cos_F.min(),r.corr_F_final.min())>=.9),
'fuentes':bool(min(s.cos_F.min(),s.corr_F_final.min())>=.8),'temporal':bool(t.cos_F>=.8),
'diccionario':bool(d[['pearson','spearman']].abs().values.max()<.8)}
result['avanzar']=all(result.values())
(out/'decision.json').write_text(json.dumps(result,indent=2))
print(result)
