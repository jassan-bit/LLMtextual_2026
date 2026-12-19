from conjunto import *
from fijo import digest

def inputs(market):
    z,coef=history(market)
    assert digest('conjunto/conjunto.py')=='988cf771867737561ee3ede97c3ca5b691dede0933e24c314e357e23b64fc620'
    assert digest('conjunto/protocolo.md')=='5f901ad49a5c3a1ed947fa14e20a33327ff8512d416cdeabfa5e3dab65d9b619'
    meta=json.loads((out/'ejecucion26.json').read_text())
    assert digest('test26.npz')==meta['sha256'] and digest('conjunto/protocolo.md')==meta['design']
    assert digest('titulos26.json')=='e080c898a5af5bfb66e221383abf14164cb358410f9f9b6f35e8cbca9e32e3b3'
    assert digest('cierres.csv')=='6d1e93a4472a9d1dded7225198f32c9ca936112ddc14bc7d6439a96d999d6622'
    prices=pd.read_csv('cierres.csv',index_col=0).BTCUSDT
    prices.index=pd.to_datetime(prices.index,utc=True).tz_localize(None)
    assert prices.index.equals(pd.date_range('2026-01-01','2026-08-31')) and prices.gt(0).all()
    start=pd.read_csv(market).query("symbol=='BTCUSDT'").iloc[-1]
    assert str(start.date).startswith('2025-12-31') and start.complete
    ret=100*np.diff(np.log(np.r_[start.close,prices.values]))
    df=pd.DataFrame(json.loads(Path('titulos26.json').read_text()))
    df['target']=pd.to_datetime(df.publish_date)+pd.Timedelta(days=1)
    x=np.load('test26.npz',allow_pickle=False)['x'].astype(float)
    assert x.shape==(3986,1536) and np.isfinite(x).all() and np.max(abs(np.linalg.norm(x,axis=1)-1))<1e-5
    P=pd.read_csv('base_pca.csv',float_precision='round_trip')
    df['q']=(x-P['mean'].values)@P.pc1.values
    df['s']=df.media_name.eq('newsbtc.com').astype(float)
    agg=df.groupby('target')
    means=agg[['q','s']].mean()
    other=(pd.DataFrame(x).groupby(df.target).mean().values-P['mean'].values)@P.pc1.values
    np.testing.assert_allclose(other,means.q,atol=1e-12,rtol=0)
    f=pd.DataFrame(index=prices.index)
    f['n']=agg.size().reindex(f.index,fill_value=0)
    f['R']=(means.q-np.polyval(coef,means.s)).reindex(f.index,fill_value=0.)
    f['Q']=means.q
    f['S']=means.s
    assert f.n.sum()==3986 and f.n.eq(0).sum()==1 and f.R.notna().all()
    f['logn']=np.log1p(f.n)
    f['y']=ret
    f['lag']=np.r_[z.y.iloc[-1],ret[:-1]]
    f.to_csv('privado_panel26.csv')
    summary=pd.crosstab(df.target.dt.month,df.media_name)
    summary['dias_activos']=means.groupby(means.index.month).size()
    summary['n']=f.n.groupby(f.index.month).sum()
    summary.to_csv(out/'cobertura26.csv',index_label='mes_objetivo')
    print('coef',coef,'corr',f.Q.corr(f.S),f.R.corr(f.S),'gap',f.index[f.n==0])
    allz=pd.concat([z,f[z.columns]])
    assert allz.index.equals(pd.date_range('2024-04-23','2026-08-31'))
    assert np.array_equal(allz.y.values[:-1],allz.lag.values[1:])
    return allz
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Usar Python sin -O')
    run(inputs(sys.argv[1]),2026,'r26_')
