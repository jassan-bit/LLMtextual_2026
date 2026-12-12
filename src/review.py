"""Training-only retrieval pilot. No semantic encoder weights or outside data."""
from .common import *
from .inventory import shingles
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from sklearn.neighbors import NearestNeighbors
from .evaluation import agreement
def main():
    c,_=data()
    op=optech(c)
    train=op.query("stage=='train' and idioma=='en'").reset_index(drop=True)
    x=TfidfVectorizer(min_df=2,sublinear_tf=True,ngram_range=(1,2)).fit_transform(train.texto_entregado)
    z=normalize(TruncatedSVD(32,random_state=SEED).fit_transform(x))
    sets=[shingles(s) for s in train.texto_entregado]
    pairs=set()
    for a in [x,z]:
        near=NearestNeighbors(n_neighbors=6,metric='cosine').fit(a).kneighbors(a,return_distance=False)
        pairs.update(tuple(sorted([i,j])) for i,row in enumerate(near) for j in row if i!=j)
    info=[]
    for i,j in sorted(pairs):
        jac=len(sets[i]&sets[j])/len(sets[i]|sets[j])
        first,second=train.iloc[i],train.iloc[j]
        info.append(dict(A=first.id_version,B=second.id_version,same=int(first.id_noticia==second.id_noticia),
             jac=jac,cos=x[i].multiply(x[j]).sum(),lsa=z[i]@z[j]))
    data0=pd.DataFrame(info)
    trainpairs=pd.concat([data0.query('same==0').nlargest(3,'jac'),data0.query('same==0').nlargest(3,'lsa'),
                          data0.query('same==1').nsmallest(3,'jac'),data0.query('same==1').nlargest(2,'jac')]).drop_duplicates()
    save(trainpairs,DIA/'review_train.csv')
    print(len(train),len(data0),data0.groupby('same').jac.agg(['min','max','size']))
    frames=train.set_index('id_version')
    for r in trainpairs.itertuples():print(r.A[:9],r.B[:9],frames.loc[r.A].titular[-4:],frames.loc[r.B].titular[-4:],round(r.jac,4),round(r.lsa,3))
    primary=train[train['first']]
    effects=[]
    for name,pattern in [('default_software',r'\b(?:by default|default (?:setting|value|config|option|policy|behavior|limit|fee|dust|size|parameter))\b'),
         ('formula_editorial',r"this week.s newsletter"),('boilerplate',r'releases and release candidates')]:
        hits=primary.texto_entregado.str.contains(pattern,flags=re.I,regex=True)
        effects.append(dict(indicator=name,docs=hits.sum(),n=len(hits)))
    save(effects,DIA/'shortcuts.csv')
if __name__=='__main__':main()

