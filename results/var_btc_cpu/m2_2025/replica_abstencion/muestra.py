from presion_validacion.muestra import cohort,sample,anterior,np,pd,Path,hashlib
from sklearn.feature_extraction.text import TfidfVectorizer
out=Path('replica_abstencion')
def draw():
    d,k,_=cohort()
    blocked=np.unique(np.r_[k,sample(d),anterior(d),d.index[d.train]])
    ix=d.index[~d.date.isin(d.loc[blocked,'date'])]
    canon=d.title.str.lower().str.replace(r'[^a-z0-9]+',' ',regex=True).str.strip()
    X=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,4),dtype=np.float32).fit_transform(canon)
    def similar(rows,ref):
        return np.asarray((X[rows]@X[ref].T).max(axis=1).toarray()).ravel()>=.85
    ix=ix[~similar(ix,blocked)]
    pool=d.loc[ix].copy()
    # Cribado temático sin consultar la proyección, ni exigir modalidad.
    danger=pool.s.str.contains(r'\b(?:bear\w*|crash\w*|down\w*|drop\w*|fall\w*|lower|declin\w*|plung\w*|dump\w*|pullback\w*|correct\w*|sell[ -]?off\w*|loss\w*|bleed\w*|slid\w*|dip\w*|weak\w*|collapse\w*|breakdown\w*|tumble\w*|sink\w*|slip\w*|retreat\w*|capitulat\w*|plummet\w*)\b')
    rng=np.random.default_rng(240126)
    ids=[]
    for sub,n in [(pool,100),(pool[danger],80)]:
        before=len(ids)
        for i in rng.permutation(sub.index):
            if ids and (d.date[i] in set(d.date[ids]) or similar([i],ids)[0]):continue
            ids.append(i)
            if len(ids)==before+n:break
        assert len(ids)==before+n,(len(pool),pool.date.nunique(),danger.sum(),len(ids))
    order=rng.permutation(len(ids))
    assert not set(ids).intersection(blocked)
    return d,np.array(ids)[order],order<100
if __name__=='__main__':
    d,i,_=draw()
    for j,t in enumerate(d.loc[i,'title']):print(j,t)
