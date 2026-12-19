from .datos import read,np,pd,Path,hashlib,out
from .reglas import classify
def cases():
    d=read()
    d['clase']=d.s.map(lambda t:classify(t)[0])
    rng=np.random.default_rng(191226)
    return pd.concat([d[d.clase.isin(['negacion','recuperacion'])],d.loc[rng.choice(d.index[d.clase=='incertidumbre'],30,replace=False)]]).reset_index(drop=True)
if __name__=='__main__':
    for i,t in enumerate(cases().itertuples()):print(i,t.clase[:3],t.title)
