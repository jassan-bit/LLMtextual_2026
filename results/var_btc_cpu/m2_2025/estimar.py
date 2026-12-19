"""Ejecutar primero con base y después con qwen. No usar python -O."""
from fijo import verify,digest,Path,json
from m0_m1_mc import panel,fit_cav
import sys,re,pandas as pd,numpy as np
verify()
mode=sys.argv[1]
assert mode in ('base','qwen') and __debug__
z=panel(sys.argv[2])
assert digest(sys.argv[3])=='98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880'
lex=set(pd.read_csv(sys.argv[3]).term)
def density(t):
    words=re.findall('[a-z]+',t.lower())
    return 1000*sum(w in lex for w in words)/len(words)
df=pd.DataFrame(json.loads(Path('privado.json').read_text()))
df['date']=pd.to_datetime(df.publish_date)+pd.Timedelta(days=1)
df['D']=df.title.map(density)
df['S']=df.media_name.eq('newsbtc.com').astype(float)
assert df.groupby('date').size().reindex(z.index,fill_value=0).eq(z.n).all()
z[['D','S']]=df.groupby('date')[['D','S']].mean()
zero_mean=z.S.iloc[:253].mean()
z['S']=z.S.fillna(zero_mean)
z['D']=z.D.fillna(0.)
test=z.index.year==2025
design=json.loads(Path('diseno.json').read_text())
if mode=='qwen':
    meta=json.loads(Path('ejecucion.json').read_text())
    assert meta['sha256']==digest('test.npz') and meta['design']==digest('diseno.json')
    x=np.load('test.npz',allow_pickle=False)['x'].astype(float)
    assert x.shape==(3845,1536) and np.isfinite(x).all()
    params=pd.read_csv('base_pca.csv',float_precision='round_trip')
    mu=params['mean'].values
    w=params.pc1.values
    assert abs(w@w-1)<1e-12
    sig=json.loads(Path('pca.json').read_text())['sigma_active']
    old=pd.read_csv('factor_diario.csv',parse_dates=['target_utc'],float_precision='round_trip').set_index('target_utc')
    assert old.index.equals(z.index[:253]) and old.n.eq(z.n.iloc[:253]).all()
    dates=df.date.iloc[2077:].to_numpy()
    daily=pd.DataFrame(x).groupby(dates).mean()
    assert len(daily)==364
    q=pd.Series((daily.values-mu)@w,index=daily.index)
    check=pd.Series((x-mu)@w).groupby(dates).mean()
    np.testing.assert_allclose(check,q,rtol=0,atol=1e-12)
    z['Q']=pd.concat([old.Q,q])
    assert z.loc[z.n==0,"Q"].fillna(0).eq(0).all()
    assert z.loc[test,'Q'].isna().equals(z.loc[test,'n'].eq(0))
    z['Q']=z.Q.fillna(0.)
    z['Q_std']=z.Q/sig
    z['day_utc']=z.index-pd.Timedelta(days=1)
    z.loc[test,['day_utc','n','S','D','Q','Q_std']].to_csv('factor_2025.csv',index_label='target_utc',float_format='%.17g')
    print('S neutra',zero_mean,'correlacion',z.loc[test&(z.n>0),'S'].corr(z.loc[test&(z.n>0),'Q']))
assert z.notna().all().all() and len(z)==618 and test.sum()==365
pred={}
diag=[]
for month in range(1,13):
    ids=np.flatnonzero(test & (z.index.month==month))
    n=ids[0]
    for name,cols in design.items():
        if ('Q' in cols)!=(mode=='qwen'):continue
        for p in [.05,.01]:
            q,ok,spread=fit_cav(z.y.to_numpy()[:n],z.lag.to_numpy()[:ids[-1]+1],z[cols].to_numpy()[:ids[-1]+1],n,p)
            diag.append([month,n,name,p,ok,spread])
            pred.setdefault(name+'_'+str(p),np.full(len(z),np.nan))[ids]=q[ids]
    print(month,flush=True)
daily=pd.DataFrame(pred,index=z.index).loc[test]
assert np.isfinite(daily.values).all()
daily.to_csv('pred_'+mode+'.csv',index_label='target_utc',float_format='%.17g')
pd.DataFrame(diag,columns=['mes','entrenamiento','modelo','alfa','inicios_validos','rango_objetivo']).to_csv('fit_'+mode+'.csv',index=False)
