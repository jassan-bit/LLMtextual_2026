"""Auditoría de pronósticos fijos. No carga modelos ni optimizadores."""
import sys,json,hashlib,math
from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import chi2,binomtest
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from regimen.diagnostico import inputs,check
a=.01
def read():
    x=inputs()[0]
    t=out.parent/'tres'
    sha=json.loads((t/'ejecucion.json').read_text())['sha256']
    p=dict(np.load(check(Path('privado_tres.npz').read_bytes(),sha['privado_tres.npz']),allow_pickle=False))
    m=pd.read_csv(check((t/'metricas.csv').read_bytes(),sha['metricas.csv'])).query('alfa==0.01').set_index('modelo')
    assert len(p)==4 and set(p)==set(m.index) and all(v.shape==(717,2) and np.isfinite(v).all() for v in p.values())
    q=np.stack([v[:,1] for v in p.values()],axis=1)
    hits=(x.y.values[:,None]<q).astype(int)
    assert (hits==hits[:,[0]]).all() and hits[:,0].sum()==11
    return x,q,hits[:,0],list(p),m
def stat(X,y):
    u,s,_=np.linalg.svd(X,full_matrices=False)
    r=np.linalg.matrix_rank(X)
    v=np.sum((u[:,:r].T@y)**2)/(a*(1-a))
    return v,r,chi2.sf(v,r)
def save(name,rows):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.11g')
def main():
    assert __debug__
    x,q,h,names,m=read()
    e=h-a
    n=len(h);z=e[4:]
    L=np.column_stack([e[4-i:n-i] for i in range(1,5)])
    near=np.flatnonzero((L>0).any(1)&(z>0))
    assert len(near)==2 and len(np.flatnonzero(np.diff(np.where(h)[0])<=4))==2
    rows=[];inf=[];reg=[];sensitivity=[]
    for j,k in enumerate(names):
        Q=q[:,j]
        X=np.column_stack([np.ones(len(z)),Q[4:],L])
        D,_,p=stat(X,z)
        np.testing.assert_allclose(p,m.loc[k,'p_DQ'],atol=1e-10,rtol=0)
        for label,cols in [('constante',[0]),('constante_q',[0,1]),('solo_rezagos_con_constante',[0,2,3,4,5]),('completo',list(range(6)))]:
            v,r,pv=stat(X[:,cols],z)
            rows.append(dict(modelo=k,prueba=label,n=len(z),DQ=v,gl=r,p_asintotico=pv,diferencia_con_completo=D-v))
        for lag in range(1,5):
            v,r,pv=stat(X[:,:2+lag],z)
            sensitivity.append(dict(modelo=k,rezagos=lag,DQ=v,p_asintotico=pv))
        for lab,ix in [('sin_segunda_enero_2026',near[:1]),('sin_segunda_diciembre_2026',near[1:]),('sin_ambas_segundas',near)]:
            mask=~np.isin(np.arange(len(z)),ix)
            v,r,pv=stat(X[mask],z[mask])
            inf.append(dict(modelo=k,omision=lab,n=mask.sum(),DQ=v,p_descriptivo=pv))
        for lab,mask in [('total',np.ones(n,bool)),('2025',x.index.year==2025),('2026',x.index.year==2026),('vol_alta',x.S.values>=.75),('vol_resto',x.S.values<.75)]:
            sel=mask&(h==1)
            reg.append(dict(modelo=k,grupo=lab,n=mask.sum(),excepciones=sel.sum(),esperadas=mask.sum()*a,tasa=h[mask].mean(),exceso_medio_pp=(Q-x.y.values)[sel].mean()))
    save('descomposicion',rows);save('influencia',inf);save('regimen',reg);save('rezagos',sensitivity)
    tab=[]
    for i in range(1,5):
        risk=h[:-i]==1
        tab.append(dict(rezago=i,expuestas=risk.sum(),coincidencias=h[i:][risk].sum(),otras=(~risk).sum(),excepciones_otras=h[i:][~risk].sum()))
    save('pares',tab)
    # Distribución exacta de brechas cortas dado el número de excepciones.
    # Elegir j separaciones internas y forzar cada distancia a >=5.
    K=int(h.sum());C=math.comb;den=C(n,K)
    p0=C(n-4*(K-1),K)/den
    p1=(K-1)*(C(n-4*(K-2),K)-C(n-4*(K-1),K))/den
    save('frecuencia',[dict(n=n,k=K,esperadas=n*a,p_binomial=binomtest(K,n,a).pvalue,p_dos_o_mas_brechas_cortas_condicional=1-p0-p1,
        dias_tras_excepcion=int((L>0).any(1).sum()),repeticiones=len(near),otras_excepciones=int((z>0).sum()-len(near)))])
if __name__=='__main__':main()
