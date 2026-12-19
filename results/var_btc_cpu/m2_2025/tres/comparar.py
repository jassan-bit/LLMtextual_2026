"""Comparación pareada. Mantiene los pronósticos originales de TF-IDF y Qwen."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
sys.path.insert(0,str(here.parent/'incremental'))
from evaluar import data,backtest,A,np,pd,loss,resample
from operativo.motor import fit
from m2_lq.auditar import panel
from procesar import docs,check,MODELS,daily,direction
def verify_text(d,z):
    from sklearn.feature_extraction.text import TfidfVectorizer
    v=TfidfVectorizer(token_pattern=r'(?u)\b\w+\b').fit(d.title[d.train])
    L=v.transform(d.title)
    check((L.getnnz(1)>0).all())
    np.testing.assert_allclose(daily(d,direction(d,L.toarray())),z.L,atol=1e-10,rtol=0)
    np.testing.assert_allclose(np.log1p(d.groupby('date').size().reindex(z.index,fill_value=0)),z.logn)
def predict(z,s,r):
    X=np.column_stack([z[['logn','D','L']].values,s])
    ret=r.reindex(z.index).values
    q=np.full((717,2),np.nan)
    for t in pd.period_range('2025-01','2026-12',freq='M'):
        ids=np.flatnonzero(z.index.to_period('M')==t)
        n=ids[0];end=ids[-1]+1
        options=[(fit(ret[:n],z.abs_lag.values[:end],X[:end],rho),rho) for rho in [0.,.5,.8,.9,.95]]
        (obj,f,b,sc),rho=min(options,key=lambda x:(x[0][0],x[1]))
        q[ids-253]=f[ids]
    check(np.isfinite(q).all() and (q[:,1]<=q[:,0]+1e-8).all())
    return q
def report(h,p):
    rows=[];gains=[]
    for j,a in enumerate(A):
        y=h.y.values
        L={k:loss(y,q[:,j],a) for k,q in p.items()}
        for k,q in p.items():
            exc,uc,ind,cc,dq,ex=backtest(y,q[:,j],a)
            rows.append([k,a,len(y),L[k].mean(),exc,1-exc/len(y),uc,ind,cc,dq])
        for size in (14,7,28):
            w=resample(len(y),size)
            for base in ['M2-L','M2-LQ']:
                for cand in p:
                    if cand==base or cand=='M2-L':continue
                    x,v=L[base],L[cand]
                    lo,hi=np.percentile(100*(1-(w@v)/(w@x)),[2.5,97.5])
                    gains.append([a,size,base,cand,100*(1-v.mean()/x.mean()),lo,hi])
    return pd.DataFrame(rows,columns='modelo alfa n QL excepciones cobertura p_UC p_IND p_CC p_DQ'.split()),pd.DataFrame(gains,columns='alfa bloque base candidato ganancia inferior superior'.split())
def run(test_only):
    assert __debug__
    from regimen.diagnostico import inputs
    d=docs();z=panel();h,p=data();r=inputs()[-1]
    verify_text(d,z)
    pred={k:p[k] for k in ['M2-L','M2-LQ']}
    if test_only:
        np.testing.assert_allclose(predict(z,z.Q.values,r),pred['M2-LQ'],rtol=0,atol=1e-8)
        print('Control Qwen reproducido')
    else:
        for k,(_,rev) in MODELS.items():
            with np.load(k+'.npz',allow_pickle=False) as f:
                x=f['x']
                check(str(f['revision'])==rev and x.shape[0]==len(d) and np.max(abs(np.linalg.norm(x,axis=1)-1))<1e-5)
                pred[k]=predict(z,daily(d,direction(d,x)).values,r)
        np.savez('privado_tres.npz',**pred)
    met,gain=report(h,pred)
    print(met.to_string(index=False));print(gain[gain.bloque==14].to_string(index=False))
    if not test_only:
        met.to_csv(here/'metricas.csv',index=False);gain.to_csv(here/'contrastes.csv',index=False)
if __name__=='__main__':run('--control' in sys.argv)
