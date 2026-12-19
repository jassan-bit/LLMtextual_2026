"""Solo texto, sin objetivos financieros. Desde M2, python -m presion.piloto risk_lexicon.csv"""
from .diseno import *
from editorial.estudio import read as vectors
from formato.analisis import features,r2
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import roc_auc_score
import sys,hashlib,json
def save(name,r,cols):
    pd.DataFrame(r,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
def unit(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
def scores(d):
    dates,i,j,X=vectors()
    assert (dates[i]==d.date).all()
    T=d.train.values
    H=np.array([features(t) for t in d.title])
    Z=np.column_stack([np.ones(len(d)),(H-H[T].mean(0))/H[T].std(0)])
    v=TfidfVectorizer(token_pattern=r'(?u)\b\w+\b').fit(d.title[T])
    L=v.transform(d.title)
    assert (L.getnnz(1)>0).all()
    for key,Y in [('Q',X),('T',L.toarray())]:
        Y=unit(Y-Z@np.linalg.lstsq(Z[T],Y[T],rcond=None)[0])
        parts=[]
        for src in [1,2]:
            a=Y[T&(j==src)&(d.seed.values==1)].mean(0)
            b=Y[T&(j==src)&(d.seed.values==-1)].mean(0)
            parts.append(a-b)
        w=unit(np.mean(parts,axis=0))
        d[key]=Y@w
        assert np.isfinite(d[key]).all()
    return H
def auc(g):
    y=g.label.values
    a,b=np.where(y==1)[0],np.where(y==-1)[0]
    if not len(a)*len(b):return [len(a),len(b),g.date.nunique()]+[np.nan]*5
    dates,idx=np.unique(g.date.values,return_inverse=True)
    rng=np.random.default_rng(181226)
    q,t=g.Q.values,g['T'].values
    est=[roc_auc_score(y,x) for x in [q,t]]
    wins=lambda x:(np.sign(x[a,None]-x[b])+1)/2
    err=wins(q)-wins(t)
    assert abs(err.mean()-(est[0]-est[1]))<1e-10
    W=rng.multinomial(len(dates),np.ones(len(dates))/len(dates),5000)
    l=W[:,idx[a]];r=W[:,idx[b]]
    pairs=l.sum(1)*r.sum(1);ok=pairs>0
    v=((l@err)*r).sum(1)[ok]/pairs[ok]
    return [len(a),len(b),len(dates),*est,err.mean(),*np.quantile(v,[.025,.975])]
def run(lex):
    d=data()
    assert hashlib.sha256(Path(lex).read_bytes()).hexdigest()=='98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880'
    terms=set(pd.read_csv(lex).term)
    def density(t):
        a=re.findall('[a-z]+',t.lower())
        return 1000*sum(v in terms for v in a)/len(a)
    d['D']=d.title.map(density)
    H=scores(d)
    g=d[~d.train&d.seed_free&d.alt.ne(0)].copy()
    g['label']=g.alt
    rows=[]
    for tag,B in [('total',g),('sin_movimiento',g[~g.past]),('modal',g[g.modal]),*list(g.groupby('year')),*list(g.groupby('media_name'))]:
        rows.append(['lexico',tag,*auc(B)])
    path=Path('lectura_presion.json')
    if path.exists():
        assert hashlib.sha256(path.read_bytes()).hexdigest()=='1684d45d0666dfd756db5cf165baddaa5a3c76ab20dc9a06a4a682e59e4c4065'
        h=d.iloc[sample(d)].reset_index(drop=True)
        assert h.seed_free.all() and not h.train.any() and len(h)==130
        z=json.loads(path.read_text())
        h['label']=0
        h.loc[z['bajista'],'label']=1;h.loc[z['alcista'],'label']=-1
        h['pros']=h.index.isin(z['prospectivo'])
        h=h[h.label!=0]
        for tag,B in [('total',h),('prospectivo',h[h.pros]),('resto',h[~h.pros]),('sin_movimiento',h[~h.past]),('sin_ambos_vocabularios',h[h.alt_free]),*list(h.groupby('year'))]:
            rows.append(['lectura',tag,*auc(B)])
    save('discriminacion',rows,'referencia grupo bajistas alcistas dias auc_Q auc_T diferencia p025 p975')
    daily=d.groupby('date')[['D','T','Q']].mean()
    daily['n']=d.groupby('date').size()
    S=pd.crosstab(d.date,d.media_name,normalize='index')
    log=[];ret=[]
    for tag,yr in [('calibracion',[2024]),('2025',[2025]),('2026',[2026]),('aplicacion',[2025,2026])]:
        B=daily[daily.index.year.isin(yr)]
        A=np.column_stack([np.ones(len(B)),np.log1p(B.n),B.D,B['T']])
        C=np.column_stack([A,B.Q])
        pick=d.year.isin(yr)
        log.append([tag,len(B),B.Q.nunique(),np.linalg.matrix_rank(A),np.linalg.matrix_rank(C),B.Q.corr(B['T']),B.Q.corr(B.D),r2(B.Q.values,S.loc[B.index].values),r2(d.loc[pick,'Q'].values,H[pick]),1-r2(B.Q.values,np.column_stack([A,S.loc[B.index].values]))])
        if tag=='calibracion':continue
        for src in S:
            I=B.index[S.loc[B.index,src].between(0,1,inclusive='neither')]
            if len(I)==0:continue
            for key in ['Q','T']:
                a=B.loc[I,key];b=d[d.media_name!=src].groupby('date')[key].mean().loc[I]
                ret.append([tag,src,key,len(a),a.corr(b),2*np.cov(a,b,ddof=0)[0,1]/(a.var(ddof=0)+b.var(ddof=0)+(a.mean()-b.mean())**2)])
    save('diario',log,'periodo dias distintos rango_base rango_Q corr_T corr_D R2_fuente R2_formato residual_Q')
    save('retiros',ret,'periodo medio metodo dias pearson lin')
    d.groupby(['year','media_name','seed']).size().unstack(fill_value=0).to_csv(out/'anclas.csv')
if __name__=='__main__':run(sys.argv[1])
