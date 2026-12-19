"""Verificación independiente de la medida principal y diagnósticos posteriores."""
from .estudio_eventos import inputs,read,check,np,pd,out
from scipy.spatial.distance import cosine
from scipy.optimize import linear_sum_assignment
import re
def run():
    d,t,c=inputs()
    dates,i,j,X=read()
    mu=np.mean([X[i==k].mean(0) for k in range(250)],0)
    _,_,vt=np.linalg.svd(np.stack([X[i==k].mean(0)-mu for k in range(250)]),full_matrices=False)
    w=vt[0]*np.sign(vt[0,np.argmax(abs(vt[0]))])
    Y=X-mu
    f=Y@w
    t['sim']=[1-cosine(Y[r.p],Y[r.q]) for r in t.itertuples()]
    t['control']=[np.mean([1-cosine(Y[a],Y[b]) for a,b,_ in c[k]]) if c[k] else np.nan for k in t.index]
    results=pd.read_csv(out/'contrastes.csv')
    for r in results[results.metodo=='centrado_global'].itertuples():
        g=t[t.eligible]
        if r.grupo!='automatico':g=g[g.ok]
        if r.grupo=='moderado':g=g[g.lex<.5]
        if r.bloque!='total':g=g[(g.pair==r.bloque)|(g.year.astype(str)==r.bloque)]
        check(len(g)==r.pares and np.allclose([g.sim.mean(),g.control.mean(),abs(f[g.p]-f[g.q]).mean()],[r.cos,r.cos_control,r.distancia_PC1],atol=1e-9,rtol=0))
    print('Coseno y PC1 verificados')
    def cap(x):
        words=re.findall('[A-Za-z]{2,}',x)[1:]
        return sum(z[0].isupper() for z in words)/max(1,len(words))
    h=d.title.map(cap).values
    length=d.title.str.len().values
    def partial(a,b,z):
        A=np.column_stack([np.ones(len(a)),z])
        R=np.column_stack([a,b])
        return np.corrcoef((R-A@np.linalg.lstsq(A,R,rcond=None)[0]).T)[0,1]
    rec=[]
    for (year,s),g in d[d.year>2024].groupby(['year','s']):
        k=g.index
        rec.append([str(year),s,len(k),np.corrcoef(h[k],f[k])[0,1],partial(h[k],f[k],length[k])])
    u=t[t.ok]
    if len(u):
        for pair,g in u.groupby('pair'):
            a=h[g.p]-h[g.q];b=f[g.p]-f[g.q]
            rec.append(['pares',pair,len(g),np.corrcoef(a,b)[0,1],partial(a,b,length[g.p]-length[g.q])])
    pd.DataFrame(rec,columns='grupo fuente n correlacion parcial_longitud'.split()).to_csv(out/'estilo.csv',index=False)
    if not len(u):return
    # Emparejar candidatos aceptados y descartados sin reemplazo, en el mismo año y par de fuentes.
    rec=[]
    for (y,p),g in t.groupby(['year','pair']):
        a=g[g.ok];b=g[~g.ok]
        cost=abs(a.lex.values[:,None]-b.lex.values)
        x,z=linear_sum_assignment(np.where(cost<=.05,cost,100))
        for l,r in zip(x,z):
            if cost[l,r]<=.05:
                A,B=a.iloc[l],b.iloc[r]
                rec.append([A.lex,B.lex,A.sim,B.sim,A.sim-B.sim])
    tmp=pd.DataFrame(rec,columns='lex_aceptado lex_descartado sim_aceptado sim_descartado diferencia'.split())
    pd.DataFrame([dict(n=len(tmp),**tmp.mean().to_dict(),positivos=(tmp.diferencia>0).sum())]).to_csv(out/'control_lexico.csv',index=False)
if __name__=='__main__':run()
