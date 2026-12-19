"""Soporte textual sin retornos ni calibración de riesgo."""
from .datos import *
from .muestra import sample
from .reglas import classify,screen
from editorial.estudio import read as vectors
from formato.analisis import features
from novedad_balance.archivo import expected
from sklearn.feature_extraction.text import TfidfVectorizer
def save(name,rows,cols):
    pd.DataFrame(rows,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.11g')
def sets(d):
    idx=sample(d)
    assert len(idx)==241 and len(set(idx))==241 and d.s.map(screen).sum()==191
    assert set(d.index[d.A==1])<=set(idx)
    path=Path('revision_adversa.json')
    ans={'regla':d.A.values}
    if not path.exists():return ans
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='0892ab2abfe08da220e2cbbe78052aebe5054d20ebd62f48f3bb09641a0cefae'
    r=json.loads(path.read_text())
    labels=np.zeros(len(idx),int)
    labels[r['positivo']]=1;labels[r['dudoso']]=2
    assert sorted(sum(r['grupos'],[]))==sorted(r['positivo'])
    auto=d.A.values[idx]
    review=[]
    for key,k in [('filtro',d.s.map(screen).values[idx]),('aleatorio',~d.s.map(screen).values[idx]),('total',np.ones(len(idx),bool))]:
        review.append([key,k.sum(),*[(k&(auto==a)&(labels==l)).sum() for a in [1,0] for l in [1,2,0]]])
    save('revision',review,'grupo revisados marcados_compatibles marcados_dudosos marcados_descartados omitidos_compatibles omitidos_dudosos omitidos_descartados')
    for label,allowed in [('estricto',[1]),('incluye_dudosos',[1,2])]:
        ans[label]=np.isin(d.index,idx[np.isin(labels,allowed)]).astype(int)
    sizes=[len(g) for g in r['grupos']]
    save('familias',[[len(sizes),max(sizes),sum(sizes),sum(a*a for a in sizes)/sum(sizes)**2]],'grupos_aproximados max_titulares titulares HHI')
    return ans
def signals(d):
    dates,i,j,X=vectors()
    assert np.array_equal(dates[i],d.date)
    train=i<250
    H=np.array([features(t)[0] for t in d.title])
    z=(H-H[train].mean())/H[train].std()
    X-=z[:,None]*((z[train]@X[train])/train.sum())
    X-=np.average(X[train],axis=0,weights=1/np.bincount(i)[i[train]])
    X/=np.linalg.norm(X,axis=1)[:,None]
    L=TfidfVectorizer(token_pattern=r'(?u)\b\w+\b').fit(d.title[train]).transform(d.title)
    day=(dates[i]-dates.min()).days.values
    R=np.full((len(X),2),np.nan)
    for k in np.unique(day[day>=30]):
        a,b,c=day.searchsorted([k-30,k,k+1])
        h=np.arange(a,b)[j[a:b]!=0]
        assert day[h].max()<k and day[h].min()>=k-30
        for u,S in enumerate([X[b:c]@X[h].T,(L[b:c]@L[h].T).toarray()]):
            R[b:c,u]=expected(S,j[h],5)
    d[['Q','T']]=R
    base=d[~train].groupby('date')[['Q','T']].mean()
    np.testing.assert_allclose(base.mean(),[.68261424006,.89773956352],atol=1e-9,rtol=0)
    assert len(base)==606
def run():
    d=read()
    d[['clase','canal','A','neg','rec','inc','mov']]=pd.DataFrame(d.s.map(classify).tolist())
    scenarios=sets(d)
    d.groupby(['year','clase']).size().unstack(fill_value=0).to_csv(out/'clases.csv')
    d[d.A==1].groupby(['year','canal']).size().unstack(fill_value=0).to_csv(out/'canales.csv')
    signals(d)
    counts=[];support=[];media=[];stats=[]
    for method,mask in scenarios.items():
        x=d.assign(a=mask)
        g=x[x.Q.notna()].copy()
        means=g.groupby('date')[['a','Q','T']].transform('mean')
        for key in ['Q','T']:
            g['C'+key]=(g.a-means.a)*(g[key]-means[key])
        daily=g.groupby('date')[['CQ','CT','a']].mean()
        mix=daily.a.between(0,1,inclusive='neither')
        for date,w in g.groupby('date'):
            p=w.a.mean()
            for v in ['Q','T']:
                val=p*(1-p)*(w.loc[w.a==1,v].mean()-w.loc[w.a==0,v].mean()) if 0<p<1 else 0
                assert abs(val-daily.loc[date,'C'+v])<1e-12
        for lab,yr in [('2024',[2024]),('2025',[2025]),('2026',[2026]),('aplicacion',[2025,2026]),('total',[2024,2025,2026])]:
            v=x[x.year.isin(yr)]
            counts.append([method,lab,len(v),v.a.sum(),v.date.nunique(),v[v.a>0].date.nunique()])
            z=daily[daily.index.year.isin(yr)]
            b=z[mix.loc[z.index]]
            episodes=0 if b.empty else 1+(np.diff(b.index.values)>np.timedelta64(7,'D')).sum()
            support.append([method,lab,len(z),len(b),len(b)/len(z),episodes,(b.CQ.abs()>1e-12).sum(),(b.CT.abs()>1e-12).sum(),(b.CQ>0).sum(),(b.CT>0).sum()])
            if len(b)>=3:
                stats.append([method,lab,len(b),b.CQ.corr(b.CT),z.CQ.corr(z.CT),b.CQ.abs().max()/b.CQ.abs().sum(),(np.sign(b.CQ)==np.sign(b.CT)).sum()])
        for source,h in x.groupby('media_name'):
            media.append([method,source,len(h),h.a.sum(),h.loc[h.a==1,'date'].nunique()])
    save('conteos',counts,'regla periodo titulares positivos dias_activos dias_positivos')
    save('soporte',support,'regla periodo dias_con_historia mixtos fraccion bloques_7d Q_no_cero T_no_cero Q_positivo T_positivo')
    save('medios',media,'regla medio titulares positivos dias_positivos')
    save('concentracion',stats,'regla periodo mixtos r_mixtos r_con_ceros mayor_peso_absoluto_Q signos_iguales')
if __name__=='__main__':run()
