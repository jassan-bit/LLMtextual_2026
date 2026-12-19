from .datos import read,np,pd
from .reglas import screen,classify
def sample(d):
    rng=np.random.default_rng(181226)
    keep=d.s.map(lambda s:screen(s) or bool(classify(s)[2]))
    return rng.permutation(np.r_[d.index[keep],rng.choice(d.index[~keep],50,replace=False)])
if __name__=='__main__':
    d=read()
    for k,i in enumerate(sample(d)):print(k,d.title[i])
