"""Comparación residual condicional sobre pronósticos congelados. Directorio actual privado."""
from pathlib import Path
import sys,json,hashlib
out=Path(__file__).resolve().parent
sys.path[:0]=[str(out.parent/'tres'),str(out.parent)]
from procesar import docs,direction,daily
from regimen.diagnostico import inputs,check
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.special import softmax
from itertools import product
import numpy as np,pandas as pd
from scipy.optimize import linprog
from scipy.sparse import eye,hstack
from scipy.special import xlogy
from scipy.stats import chi2,binomtest
alpha=np.array([.05,.01])
def fit(y,q,H):
    B=(q[:,:,None]*H[:,None,:]).reshape(-1,3)
    e=(y[:,None]-q).ravel()
    a=np.tile(alpha,len(y));n=len(e)
    G=np.array(list(product([-1.,1.],repeat=3)))
    lp=linprog(np.r_[np.zeros(3),a,1-a],A_ub=np.c_[G,np.zeros((8,2*n))],b_ub=np.full(8,.1),
       A_eq=hstack([B,eye(n),-eye(n)]),b_eq=e,bounds=[(None,None)]*3+[(0,None)]*(2*n),
       method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    assert lp.success
    b=lp.x[:3]
    # Restricciones que son igualdades para todo óptimo por complementariedad.
    eq=(lp.lower.marginals[3:3+n]>1e-7)&(lp.lower.marginals[3+n:]>1e-7)
    active=lp.ineqlin.marginals< -1e-7
    C=np.vstack([B[eq],G[active]])
    rank=np.linalg.matrix_rank(C)
    assert rank==3 and np.linalg.norm(b,1)<=.100000001
    loss=np.maximum(a*(e-B@b),(a-1)*(e-B@b)).sum()
    assert abs(loss-lp.fun)<1e-8 and loss<=np.maximum(a*e,(a-1)*e).sum()+1e-8
    return b,rank,loss/len(y)
def test(y,q,a):
    h=(y<q).astype(int);k=h.sum();n=len(h)
    def ll(u,v):return xlogy(u,u/(u+v))+xlogy(v,v/(u+v)) if u+v else 0.
    uc=2*(ll(k,n-k)-k*np.log(a)-(n-k)*np.log1p(-a))
    u,v,w,z=np.bincount(2*h[:-1]+h[1:],minlength=4)
    ind=2*(ll(u,v)+ll(w,z)-ll(u+w,v+z))
    X=np.column_stack([np.ones(n-4),q[4:]]+[h[4-i:n-i]-a for i in range(1,5)])
    e=h[4:]-a
    dq=np.linalg.norm(np.linalg.qr(X,mode='reduced')[0].T@e)**2/(a*(1-a))
    assert np.linalg.matrix_rank(X)==6
    return [k,1-k/n,binomtest(k,n,a).pvalue,chi2.sf(uc,1),chi2.sf(ind,1),chi2.sf(ind+uc,2),chi2.sf(dq,6),np.maximum(q-y,0).sum()/k]
assert __debug__
def save(name,rows,cols):
    pd.DataFrame(rows,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.13g')
h,_,_,r=inputs()
dates=h.index
assert dates.equals(pd.date_range('2025-01-01','2026-12-18'))
with np.load(check(Path('BTC_ASX_717.npz').read_bytes(),'e24a170c32c8cdcf26d2e161455b8823b0ceca6a061004028f29b694b0d43a41')) as ar:
    q=ar['AS_M2-L']
assert q.shape==(717,2) and (q[:,1]<=q[:,0]).all() and (q<0).all()
s=2*h.S.values-1
assert np.max(abs(s))<=1
y=h.y.values
d=docs();meta=json.loads((out.parent/'tres/ejecucion.json').read_text())
groups=d.groupby('date').indices
days=[groups.get(t,[]) for t in dates]
assert sum(map(len,days[:365]))==3845 and sum(map(len,days[365:]))==5131
n=365
pred={'Base':q[n:]};coeff=[];signals={};checks=[]
def correct(label,u):
    scale=max(abs(u[:n]))
    z=np.clip(u/scale,-1,1)
    H=np.c_[s,z,s*z]
    assert np.linalg.matrix_rank(H[:n])==3
    b,rank,loss=fit(y[:n],q[:n],H[:n])
    fac=1+H@b
    assert fac.min()>=.9-1e-9 and fac.max()<=1.1+1e-9
    pred[label]=q[n:]*fac[n:,None]
    signals[label]=u
    coeff.append([label,scale,*b,abs(b).sum(),rank,loss,fac[n:].min(),fac[n:].max(),sum(abs(u[n:])>scale)])
correct('Financiera',r.shift().loc[dates].values)
for tag,key in [('TFIDF','L'),('Llama','M2-LL'),('Gemma','M2-LG')]:
    if key=='L':
        vec=TfidfVectorizer(token_pattern=r'(?u)\b\w+\b').fit(d.title[d.train])
        X=vec.transform(d.title)
        assert (X.getnnz(1)>0).all()
        X=X.toarray()
        old=h.L
    else:
        X=np.load(key+'.npz',allow_pickle=False)['x']
        assert hashlib.sha256(X.tobytes()).hexdigest()==meta['modelos'][key]['sha256_matriz']
        old=pd.read_csv(check(Path(key+'.csv').read_bytes(),meta['sha256'][key+'.csv']),index_col=0,parse_dates=True).loc[dates].signal
    raw=direction(d,X)
    width=X.shape[1];del X
    delta=abs(daily(d,raw).loc[dates]-old).max()
    assert delta<1e-10
    sd=raw[d.train].std()
    z=raw/sd
    checks.append([tag,width,sd,delta])
    correct(tag+'_Historica',old.values)
    for label,weight in [('Mean',np.zeros(717)),('Attention',np.ones(717)),('Cross',1+s)]:
        u=np.array([softmax(t*np.abs(z[j]))@z[j] if len(j) else 0. for j,t in zip(days,weight)])
        if label=='Mean':np.testing.assert_allclose(u,pd.Series(z).groupby(d.date).mean().reindex(dates,fill_value=0))
        correct(tag+'_'+label,u)
save('calibracion',coeff,'modelo escala a b c norma1 rango_optimo QL_suma_2025 factor_min factor_max recortes')
save('integridad',checks,'modelo d sd_eje_2024 error_historico')
np.savez('pool_reservado.npz',fechas=dates.values,y=y,q=q,s=s,**{'u_'+k:v for k,v in signals.items()},**pred)
assert len(pred)==14
names=list(pred)
Y=y[n:]
metrics=[];pairs=[];robust=[]
for j,a in enumerate(alpha):
    L={}
    for k,F in pred.items():
        assert F.shape==(352,2) and (F[:,1]<=F[:,0]).all() and (F<0).all()
        e=Y-F[:,j];L[k]=e*(a-(e<0))
        metrics.append([k,a,len(e),L[k].mean(),*test(Y,F[:,j],a),sum((e<0)!=(Y<q[n:,j]))])
    tests=[]
    for ag in ['Mean','Attention','Cross']:
        for tag in ['TFIDF','Llama','Gemma']:
            k=tag+'_'+ag
            if tag!='TFIDF':tests.append(('LLM_vs_TFIDF','TFIDF_'+ag,k))
            if ag!='Mean':tests.append(('vs_media',tag+'_Mean',k))
            for base in ['Base','Financiera',tag+'_Historica']:tests.append(('vs_control',base,k))
    for group,B,K in tests:
        for month in range(1,13):
            m=dates[n:].month!=month
            robust.append([a,B,K,month,100*(1-L[K][m].sum()/L[B][m].sum())])
    for block in [14,7,28]:
        starts=np.random.default_rng(20261218).integers(352,size=(5000,(351+block)//block,1))
        ix=((starts+np.arange(block))%352).reshape(5000,-1)[:,:352]
        W=np.bincount((ix+352*np.arange(5000)[:,None]).ravel(),minlength=5000*352).reshape(5000,352)
        S={k:W@v for k,v in L.items()}
        for family,B,K in tests:
            gain=100*(1-L[K].sum()/L[B].sum())
            low,up=np.percentile(100*(1-S[K]/S[B]),[2.5,97.5])
            diff=(L[B]-L[K]).mean()
            p=(1+sum(abs((S[B]-S[K])/352-diff)>=abs(diff)))/5001
            pairs.append([a,block,family,B,K,gain,low,up,diff,p])
save('metricas',metrics,'modelo alfa n QL excepciones cobertura p_binomial p_UC p_IND p_CC p_DQ exceso_medio cambios_excepciones')
save('omision',robust,'alfa base candidato mes_excluido ganancia')
P=pd.DataFrame(pairs,columns='alfa bloque familia base candidato ganancia inferior superior ahorro_QL p_centrada'.split())
for _,g in P.groupby(['bloque','familia']):
    p=g.p_centrada.sort_values()
    P.loc[p.index,'p_Holm']=np.minimum(1,np.maximum.accumulate(p.values*np.arange(len(p),0,-1)))
P.to_csv(out/'contrastes.csv',index=False,float_format='%.13g')
print(P.query("bloque==14 and familia=='LLM_vs_TFIDF'").round(4).to_string(index=False))
