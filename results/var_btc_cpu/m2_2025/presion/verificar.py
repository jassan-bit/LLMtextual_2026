"""Cálculo alternativo y sensibilidad posterior sin corrección de formato."""
from .piloto import *
from scipy.linalg import lstsq
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import normalize
def run():
    d=data();dates,i,j,X=vectors()
    T=d.train.values
    H=np.column_stack([np.ones(len(d)),np.array([features(t) for t in d.title])])
    C=CountVectorizer(token_pattern=r'(?u)\b\w+\b').fit(d.title[T]).transform(d.title)
    L=normalize(C.multiply(1+np.log(2078/(1+C[T].getnnz(axis=0))))).toarray()
    weight=np.zeros(len(d))
    for src in [1,2]:
        for lab in [-1,1]:
            K=(j==src)&(d.seed.values==lab)&T
            weight[K]=lab/(2*K.sum())
    idx=sample(d)
    y=np.zeros(len(idx))
    path=Path('lectura_presion.json')
    if path.exists():
        z=json.loads(path.read_text())
        y[z['bajista']]=1;y[z['alcista']]=-1
    tbl=pd.read_csv(out/'discriminacion.csv')
    res=[]
    for p in [8,1]:
        for name,B in [('Q',X),('T',L)]:
            R=normalize(B-H[:,:p]@lstsq(H[T,:p],B[T],lapack_driver='gelsy')[0])
            a=R@unit(R.T@weight)
            K=np.where(~T&d.seed_free&d.alt.ne(0))[0]
            for ref,ids,labels in [('lexico',K,d.alt.values[K]),('lectura',idx,y)]:
                if not labels.any():continue
                b=a[ids]
                val=np.mean((1+np.sign(b[labels==1,None]-b[labels==-1]))/2)
                if p==8:
                    r=tbl[(tbl.referencia==ref)&(tbl.grupo=='total')].iloc[0]
                    np.testing.assert_allclose(val,r['auc_'+name],atol=1e-9,rtol=0)
                res.append([name,p-1,ref,val])
            if p==8:d[name]=a
    g=d.groupby('date')[['Q','T']].mean()
    np.testing.assert_allclose(g.iloc[250:].corr().iloc[0,1],pd.read_csv(out/'diario.csv').iloc[-1].corr_T,atol=1e-9,rtol=0)
    save('sensibilidad',res,'metodo controles_formato referencia auc')
if __name__=='__main__':run()
