"""Ajuste PCA en días de entrenamiento con titulares y sin retornos."""
from pathlib import Path
import pandas as pd,numpy as np,sys,re,hashlib,json
from reglas import controls

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert __debug__ and digest('training.json')=='3472155c5de3d9281362689d1e51b25dfce3d786aa5a69006aa00137c83103c0'
assert digest(sys.argv[1])=='98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880'
assert digest(sys.argv[2])=='405db1dcba81bf6ecece3cbc6d8206705929abd8a09a2a1797689cbc87ec961c'
meta=json.loads(Path('validado.json').read_text())
assert meta['passed']
df=pd.DataFrame(json.loads(Path('training.json').read_text()))
z=df[~df.group.isin(['robust','train'])].copy()
c=np.load('control.npz',allow_pickle=False)
z['tokens']=c['tokens']
recheck=controls(c['base'],c['punct'],c['pad'],c['topics'],z)
assert all(meta[k]==v for k,v in recheck.items())
data=np.load('training.npz',allow_pickle=False)
x=data['x'].astype(float)
assert x.shape==(2077,1536) and np.isfinite(x).all() and np.max(abs(np.linalg.norm(x,axis=1)-1))<1e-5
assert np.array_equal(x[z.index],c['topics']) and np.array_equal(x[df.group=='robust'],c['base'])
df['date']=pd.to_datetime(df.publish_date)
days=pd.date_range('2024-04-22','2024-12-30')
n=df.groupby('date').size().reindex(days,fill_value=0)
assert len(n)==253 and (n>0).sum()==250 and n.sum()==2077
assert np.array_equal(n,pd.read_csv(sys.argv[2],index_col=0).loc['2024-04-22':'2024-12-30','mc_unicos_30'])
daily=pd.DataFrame(x).groupby(df.date).mean()
mu=daily.to_numpy().mean(axis=0)
a=daily.to_numpy()-mu
u,s,vt=np.linalg.svd(a,full_matrices=False)
w=vt[0].copy()
w*=np.sign(w[np.argmax(abs(w))])
q=a@w
sigma=q.std(ddof=0)
assert sigma>0 and s[0]>s[1]
q0=pd.Series(q,index=daily.index).reindex(days,fill_value=0.)
frame=pd.DataFrame({'day_utc':days,'target_utc':days+pd.Timedelta(days=1),'n':n.values,'Q':q0.values,'Q_std':q0.values/sigma})
frame.to_csv('factor_diario.csv',index=False,float_format='%.17g')
pd.DataFrame({'mean':mu,'pc1':w}).to_csv('base_pca.csv',index=False,float_format='%.17g')
terms=set(pd.read_csv(sys.argv[1]).term)
def density(t):
    words=re.findall('[a-z]+',t.lower())
    return 1000*sum(word in terms for word in words)/len(words)
features=pd.DataFrame(dict(newsbtc=df.media_name.eq('newsbtc.com').astype(float),tokens=data['lengths'],
    digits=df.title.str.count(r'\d'),price=df.price.astype(float),D=df.title.map(density))).groupby(df.date).mean()
features['log_n']=np.log1p(n[n>0])
features['Q']=q
stats=dict(n=2077,active=len(q),empty=int((n==0).sum()),sigma_active=sigma,variance=(s**2/(s@s))[:5].tolist(),
           rank=int(np.linalg.matrix_rank(a)),corr=features.corr()['Q'].drop('Q').to_dict(),
           sha256={p:digest(p) for p in ['factor_diario.csv','base_pca.csv','training.npz','control.npz']})
Path('pca.json').write_text(json.dumps(stats,indent=2,allow_nan=False)+'\n')
print(stats)
