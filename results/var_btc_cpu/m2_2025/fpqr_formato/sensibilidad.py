"""Análisis posterior, sin alterar las decisiones del protocolo."""
from .datos import series,out,np,pd,check
from fpqr_estabilidad.piloto import direction
rows=[]
for name,z,d,x,frozen in series():
    y=z.hit05.to_numpy()
    X=pd.DataFrame(x).groupby(d.target).mean().loc[z.index].values
    hits=z.index[y==1]
    groups=np.split(hits,np.flatnonzero(np.diff(hits.values)>np.timedelta64(7,'D'))+1)
    for k,g in enumerate([None]+groups):
        keep=np.ones(len(y),bool) if g is None else (z.index<g[0])|(z.index>g[-1])
        a=keep&(z.index.year==2025);b=keep&(z.index.year==2026)
        u,_=direction(X[a],y[a]);v,_=direction(X[b],y[b])
        rows.append([name,k,y[a].sum(),y[b].sum(),u@v])
pd.DataFrame(rows,columns='metodo episodio_omitido excepciones_2025 excepciones_2026 coseno_temporal'.split()).to_csv(out/'sensibilidad.csv',index=False)
