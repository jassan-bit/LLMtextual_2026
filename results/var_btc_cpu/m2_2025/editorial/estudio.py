"""Auditoría de representaciones. Sin variables de retorno, inferencia de lenguaje ni modelos de riesgo."""
import json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from scipy.linalg import eigh
from itertools import combinations
out=Path('editorial')
sources=['bitcoin.com','newsbtc.com','yahoo.com']
def check(x):
    if not x:raise ValueError('control de integridad')
def read():
    for p,h in [('privado.json','f299c4b0c9e04355f39d3abcf0c694cf9db6fbe62c3fb1016ea5bcfc90a3b6db'),
        ('titulos26.json','e080c898a5af5bfb66e221383abf14164cb358410f9f9b6f35e8cbca9e32e3b3'),
        ('../training.json','3472155c5de3d9281362689d1e51b25dfce3d786aa5a69006aa00137c83103c0'),
        ('../training.npz','b58ecac081c604745cf2df62e028f1c51e53b3c9e33b4e652fce3feae853abbd'),
        ('test.npz','379de7dee9175bcf87c2e10c7f536c8cf75ff40f7d20e97bf11cb20fe854fb4e'),
        ('test26.npz','91e4dbf64e9101a529a6679ae990186351fab098aac7efc2bae263932fef688c'),
        ('base_pca.csv','e2ce523b8fa66ba7c128841a654400e44c5cacb01888348f937083810475b331')]:
        check(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h)
    news=json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text())
    prior=json.loads(Path('../training.json').read_text())
    check(len(prior)==2077 and all(all(r[k]==s[k] for k in r) for r,s in zip(news[:2077],prior)))
    d=pd.DataFrame(news)
    target=pd.to_datetime(d.publish_date)+pd.Timedelta(days=1)
    dates=pd.DatetimeIndex(sorted(target.unique()))
    i=dates.get_indexer(target)
    j=pd.Categorical(d.media_name,categories=sources).codes.astype(int)
    X=np.vstack([np.load(f,allow_pickle=False)['x'] for f in ['../training.npz','test.npz','test26.npz']]).astype(float)
    check(X.shape==(9908,1536) and min(j)>=0 and np.max(abs(np.linalg.norm(X,axis=1)-1))<1e-5)
    check([(dates.year==y).sum() for y in (2024,2025,2026)]==[250,364,242])
    check(np.array_equal(np.bincount(dates.year[i]-2024),[2077,3845,3986]))
    return dates,i,j,X
def summarize(dates,i,j,X):
    n=np.zeros((len(dates),3),int)
    m=np.zeros((*n.shape,X.shape[1]))
    np.add.at(n,(i,j),1);np.add.at(m,(i,j),X)
    return n,m/np.maximum(n[:,:,None],1)
def prep(dates,i,j,X,n,m):
    train=dates.year==2024
    used=train[i]
    shares=n/n.sum(1,keepdims=True)
    mean=np.einsum('ds,dsf->df',shares,m)
    source_mean=np.stack([X[used&(j==s)].mean(0) for s in range(3)])
    within=np.eye(3)[j[used],:2]-shares[i[used],:2]
    target=X[used]-mean[i[used]]
    check(np.linalg.matrix_rank(within)==2)
    fe=np.vstack([np.linalg.lstsq(within,target,rcond=None)[0],np.zeros(X.shape[1])])
    # La constante común se absorbe al centrar las medias de entrenamiento.
    result={'raw':np.zeros_like(fe),'centro':source_mean,'fecha':fe}
    for tag,cols in [('pre_N',[1]),('pre_NB',[1,0])]:
        design=np.column_stack([np.ones(len(n)),shares[:,cols]])
        b=np.linalg.lstsq(design[train],mean[train],rcond=None)[0]
        offsets=np.zeros_like(fe)
        offsets[cols]=b[1:]
        result[tag]=offsets
    return result
def mix(n,m,bal=False,omit=None):
    n=n.copy()
    if omit is not None:n[:,omit]=0
    if bal:n=(n>0).astype(float)
    s=n/np.maximum(n.sum(1,keepdims=True),1)
    return np.einsum('ds,dsf->df',s,m),s
def pc(X):
    mu=X.mean(0);a=X-mu
    e,u=eigh(a@a.T,subset_by_index=[len(a)-2,len(a)-1])
    check(e[-1]>e[-2])
    w=a.T@u[:,-1]/np.sqrt(e[-1])
    w*=np.sign(w[np.argmax(abs(w))])
    return mu,w,float(e[-1]/np.sum(a*a))
def score(x,y):
    a=x-x.mean();b=y-y.mean()
    return [np.mean(a*b)/np.sqrt(np.mean(a*a)*np.mean(b*b)),2*np.mean(a*b)/(np.var(a)+np.var(b)+(x.mean()-y.mean())**2)]
def sim(x,y):
    # Coseno de Frobenius de dos paneles diarios ya centrados en entrenamiento
    return (x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum())
def save(tag,rows,cols):
    frame=pd.DataFrame(rows,columns=cols.split())
    frame.to_csv(out/(tag+'.csv'),index=False,float_format='%.12g')
    return frame
modes={'pre_N':('pre_N',False,[]),'pre_NB':('pre_NB',False,[]),'simple':('raw',False,[]),'post_N':('raw',False,[1]),'post_NB':('raw',False,[1,0]),
       'centrado':('centro',False,[]),'residual':('fecha',False,[]),'balance':('raw',True,[]),
       'centro_bal':('centro',True,[]),'resid_bal':('fecha',True,[])}
def main():
    dates,i,j,X=read()
    n,m=summarize(dates,i,j,X)
    tr=dates.year==2024
    effects=prep(dates,i,j,X,n,m)
    raw,s=mix(n,m)
    base=pd.read_csv('base_pca.csv',float_precision='round_trip')
    coverage=[];quality=[];drop=[];pairs=[];axes=[];equal=[]
    for yr in (2024,2025,2026):
        I=dates.year==yr
        for col,src in enumerate(sources):
            H=I&(n[:,col]>0)
            coverage.append([yr,src,n[I,col].sum(),H.sum(),(H&((n>0).sum(1)>1)).sum(),(H&((n>0).sum(1)==1)).sum()])
    for method,(adj,bal,reg) in modes.items():
        y=m-effects[adj]
        a,_=mix(n,y,bal)
        mu,w,var=pc(a[tr])
        if adj=='raw' and not bal:
            np.testing.assert_allclose(mu,base['mean'],atol=1e-11,rtol=0)
            np.testing.assert_allclose(w,base.pc1,atol=1e-11,rtol=0)
        def design(S):return np.column_stack([np.ones(len(S)),S[:,reg]])
        pre=(a-mu)@w
        beta=np.linalg.lstsq(design(s)[tr],pre[tr],rcond=None)[0] if reg else np.zeros(1)
        q=pre-design(s)@beta
        if method=='post_N':
            np.testing.assert_allclose([beta[1],beta[0]],[-.13240964,.09718851],atol=1e-8,rtol=0)
        if reg:
            B=np.linalg.lstsq(design(s)[tr],(a-mu)[tr],rcond=None)[0]
            err=np.max(abs(q-(a-mu-design(s)@B)@w))
        else:
            _,weights=mix(n,m,bal)
            err=np.max(abs(q-((np.einsum('ds,dsf->df',weights,m)-mu)@w-weights@(effects[adj]@w))))
        check(err<1e-10)
        equal.append([method,err])
        axes.append([method,var,abs(w@base.pc1),np.std(q[tr])])
        for yr in (2025,2026,'total'):
            I=~tr if yr=='total' else dates.year==yr
            Z=np.column_stack([np.ones(I.sum()),s[I,:2]])
            resid=q[I]-Z@np.linalg.lstsq(Z,q[I],rcond=None)[0]
            C=a[I]-a[I].mean(0)
            rv=C-Z@np.linalg.lstsq(Z,C,rcond=None)[0]
            quality.append([method,yr,I.sum(),1-np.var(resid)/np.var(q[I]),1-(rv*rv).sum()/(C*C).sum(),
                            np.std(q[I])/np.std(q[tr]),score(q[I],s[I,1])[0]])
        for col,src in enumerate(sources):
            other,so=mix(n,y,bal,col)
            qo=(other-mu)@w-design(so)@beta
            remain=n.sum(1)>n[:,col]
            for yr in (2025,2026,'total'):
                I=~tr if yr=='total' else dates.year==yr
                for group,mask in [('afectados',I&remain&(n[:,col]>0)),('comunes',I&remain)]:
                    if not mask.any() or not n[I,col].sum():continue
                    check(mask.sum()>=3)
                    drop.append([method,src,yr,group,mask.sum(),(I&~remain).sum(),sim(a[mask]-mu,other[mask]-mu),
                                  *score(q[mask],qo[mask]),np.sqrt(np.mean((q[mask]-qo[mask])**2))/np.std(q[mask])])
        # Concordancia de medios sin titulares compartidos. Cada uno aporta su media por día.
        single=(y-mu)@w-design(np.eye(3))@beta
        for l,r in combinations(range(3),2):
            for yr in (2025,2026):
                mask=(dates.year==yr)&(n[:,l]>0)&(n[:,r]>0)
                if mask.sum()<3:continue
                pairs.append([method,yr,sources[l],sources[r],mask.sum(),*score(single[mask,l],single[mask,r])])
    save('cobertura',coverage,'objetivo fuente titulares dias mixtos exclusivos')
    save('dependencia',quality,'metodo periodo n R2_factor R2_vector razon_desv corr_NewsBTC')
    save('ejes',axes,'metodo varianza_PC1 coseno_absoluto_PC1_original desv_factor_entrenamiento')
    save('pares',pairs,'metodo objetivo fuente1 fuente2 n pearson concordancia')
    save('equivalencia',equal,'metodo error_max')
    d=save('exclusiones',drop,'metodo fuente periodo grupo n perdidos similitud_vector pearson concordancia RMSE_relativo')
    comp=d[(d.grupo=='afectados')&(d.periodo!='total')].copy()
    comp['pasa']=(comp[['similitud_vector','pearson','concordancia']].min(axis=1)>=.8).astype(int)
    agg=comp.groupby('metodo').agg(pruebas=('pasa','size'),superadas=('pasa','sum'),min_vector=('similitud_vector','min'),min_pearson=('pearson','min'),min_concordancia=('concordancia','min'))
    check(agg.pruebas.eq(5).all())
    print(agg)
    agg.to_csv(out/'resumen.csv',float_format='%.12g')
if __name__=='__main__':main()
