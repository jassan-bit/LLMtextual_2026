"""Reproducción por bloques de consultas, TF-IDF manual y regresión con intercepto."""
from .piloto import inputs,np,pd,check,save,out,cor,r2,hashlib,Path
from editorial.estudio import read
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import normalize
from scipy.linalg import lstsq
import re,html,unicodedata
def eq(a,b):np.testing.assert_allclose(a,b,atol=1e-8,rtol=0)
def audit(d):
    raw=[]
    for row in pd.read_csv('conjunto/insumos.csv').itertuples():
        if row.archivo=='counts26.csv':continue
        path=Path('mc26')/row.archivo
        check(hashlib.sha256(path.read_bytes()).hexdigest()==row.sha256)
        raw.append(pd.read_csv(path,dtype=str))
    import sys
    root=Path(sys.argv[1])
    manifest=Path(sys.argv[2])
    for row in pd.read_csv(manifest).itertuples():
        if not row.archivo.startswith(('mc_2024','mc_2025')):continue
        path=root/row.archivo
        check(hashlib.sha256(path.read_bytes()).hexdigest()==row.sha256)
        raw.append(pd.read_csv(path,dtype=str))
    g=pd.concat(raw,ignore_index=True)
    check(g.indexed_date.str.contains(r'(?:Z|[+-]\d\d:\d\d)$').all())
    stamp=pd.to_datetime(g.indexed_date,format='mixed',utc=True)
    day=pd.to_datetime(g.publish_date,utc=True)
    g=g[(stamp.dt.floor('D')==day)&(stamp+pd.Timedelta(minutes=30)<day+pd.Timedelta(days=1))]
    fields=['publish_date','media_name','title']
    ok=d.merge(g[fields].drop_duplicates().assign(verified=1),how='left',on=fields)
    check(len(ok)==len(d))
    check(ok.verified.eq(1).all())
    keys=d.title.map(lambda t:' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',html.unescape(t)).casefold())))
    check(keys.is_unique)
    save('auditoria',[[len(d),keys.duplicated().sum(),ok.verified.count(),ok.verified.isna().sum()]],'titulares repetidos_norm indexacion_revisada seleccion_heredada')
def run():
    d,day,j,T,Q,L,vd=inputs()
    audit(d)
    dates,i,_,X=read()
    cap=[]
    for t in d.title:
        a=re.findall('[A-Za-z]{2,}',t)[1:]
        cap.append(sum(x[0].isupper() for x in a)/max(len(a),1))
    G=np.column_stack([np.ones(len(X)),cap])
    X-=G@lstsq(G[T],X[T],lapack_driver='gelsy')[0]
    X=normalize(X-pd.DataFrame(X[T]).groupby(i[T]).mean().mean().values)
    eq(X,Q['iniciales'])
    C=CountVectorizer(token_pattern=r'(?u)\b\w+\b').fit(d.title[T]).transform(d.title)
    H=normalize(C.multiply(1+np.log(2078/(1+C[T].getnnz(axis=0)))))
    check(abs(H-L).max()<1e-10)
    stats=pd.read_csv(out/'descriptivos.csv')
    old=pd.read_csv(out/'contrastes.csv')
    R=np.full((len(X),3,2),np.nan)
    noB=np.full((len(X),2),np.nan)
    for a in range(T.sum(),len(X),128):
        b=min(a+128,len(X))
        start=np.searchsorted(day,day[a]-90)
        lag=day[a:b,None]-day[None,start:b]
        for k,S in enumerate([X[a:b]@X[start:b].T,(H[a:b]@H[start:b].T).toarray()]):
            for c,W in enumerate([7,30,90]):
                allowed=(lag>0)&(lag<=W)
                R[a:b,c,k]=1-np.where(allowed,S,-np.inf).max(1)
                if W==30:noB[a:b,k]=1-np.where(allowed&(j[None,start:b]!=0),S,-np.inf).max(1)
    rows=[]
    for c,W in enumerate([7,30,90]):
        B=pd.DataFrame(R[~T,c]).groupby(i[~T]).mean()
        for k,key in enumerate(['iniciales','tfidf']):
            r=stats.query("ventana==@W and periodo=='total' and metodo==@key").iloc[0]
            eq([r.media,r.desv],[B[k].mean(),B[k].std()])
        r=old.query("ventana==@W and periodo=='total'").iloc[0]
        eq(r.pearson,cor(B[0],B[1]))
    common=(~T)&np.isin(i,np.unique(i[~T&(j!=0)]))
    for lab,K in [('todos',~T),('comunes',common),('solo_retirar_actual',~T&(j!=0)),('solo_retirar_historia',common),('sin_bitcoin_com',~T&(j!=0))]:
        m=pd.DataFrame(R[:,1] if lab in ['todos','comunes','solo_retirar_actual'] else noB)[K].groupby(i[K]).mean()
        sh=pd.crosstab(i[K],j[K],normalize='index')
        for yr in [2025,2026]:
            idx=m.index[dates[m.index].year==yr]
            q=m.loc[idx,0];l=m.loc[idx,1]
            rows.append([lab,yr,len(idx),q.mean(),l.mean(),cor(q,l),r2(q.values,sh.loc[idx].values),r2(l.values,sh.loc[idx].values)])
    save('composicion',rows,'muestra periodo dias media_Q media_T pearson R2_medios_Q R2_medios_T')
    print('Verificación completada')
if __name__=='__main__':run()
