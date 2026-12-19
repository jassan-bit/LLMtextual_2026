"""Ajuste de formato exclusivo del bloque inicial de 2024."""
from formato.analisis import features
from editorial.estudio import read,summarize,mix,pc
from fpqr_estabilidad.piloto import read as panel,check
import numpy as np,pandas as pd,json
from pathlib import Path
out=Path('fpqr_formato')
methods={'original':0,'iniciales':1,'tres':3}
def arrays():
    z,d,x=panel()
    dates,i,j,X=read()
    tr=dates.year==2024
    T=tr[i]
    check(T.sum()==2077 and np.array_equal(X[~T],x) and dates[~tr].equals(z.index))
    check((dates[i[~T]]==d.target).all())
    news=json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text())
    H=np.array([features(r['title'])[:3] for r in news])
    return z,d,dates,i,j,X,H,tr,T
def series():
    z,d,dates,i,j,X,H,tr,T=arrays()
    Z=(H-H[T].mean(0))/H[T].std(0)
    for tag,p in methods.items():
        A=Z[:,:p]
        B,_,rank,_=np.linalg.lstsq(A[T],X[T]-X[T].mean(0),rcond=None)
        check(rank==p)
        Y=X-A@B
        mu,w,var=pc(mix(*summarize(dates,i,j,Y))[0][tr])
        ref=pd.read_csv('formato/ejes.csv').set_index('metodo')
        np.testing.assert_allclose(var,ref.loc['sin_numericas' if p==3 else tag,'varianza_PC1'],atol=1e-9,rtol=0)
        yield tag,z,d,Y[~T],w
