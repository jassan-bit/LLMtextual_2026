"""Geometría y factibilidad de AS-X, sin ajuste, optimización ni pronóstico."""
from pathlib import Path
import sys,json
from itertools import product
import pandas as pd
import numpy as np
from scipy.signal import lfilter
from scipy.linalg import block_diag
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
from m2_lq.auditar import panel,checked
from regimen.diagnostico import inputs
from operativo.motor import design

grid=(0.,.5,.8,.9,.95)
def read():
    x=panel()
    hist,_,_,r=inputs()
    key=json.loads((out.parent/'tres'/'ejecucion.json').read_text())['sha256']
    for k in ('M2-LL','M2-LG'):
        f=k+'.csv'
        s=pd.read_csv(checked(Path(f).read_bytes(),key[f]),index_col=0,parse_dates=True,float_precision='round_trip')
        assert s.index.equals(x.index)
        x[k]=s.signal
    x['lag']=r.shift().reindex(x.index)
    assert hist.index.equals(x.index[253:]) and np.isfinite(x.values).all()
    np.testing.assert_array_equal(x.abs_lag,abs(x.lag))
    np.testing.assert_array_equal(x.lag.values[1:],r.reindex(x.index).values[:-1])
    pr=dict(np.load(checked(Path('privado_tres.npz').read_bytes(),key['privado_tres.npz']),allow_pickle=False))
    assert set(pr)=={'M2-L','M2-LQ','M2-LL','M2-LG'}
    for q in pr.values():
        assert q.shape==(717,2) and np.isfinite(q).all()
    return x,pr,hist.y.to_numpy()

def save(name,rows):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.11g')

def geometry(H):
    # Proyección sobre la constante filtrada y escalado de cada columna.
    u=H[:,0]/np.linalg.norm(H[:,0])
    Z=H[:,1:]-np.outer(u,u@H[:,1:])
    Z/=np.linalg.norm(Z,axis=0)
    return np.linalg.cond(Z),np.diag(np.linalg.inv(Z.T@Z))

def constraints(m):
    vertices=[[1,0,0,*v] for v in product([0,1],*([[-1,1]]*(m-1)))]
    rays=[[0,1,0]+[0]*m,[0,0,1]+[0]*m]
    C=np.array(vertices+rays,float)
    return np.block([[C,np.zeros_like(C)],[-C,C]])

def main():
    assert __debug__
    x,pr,y=read()
    rows=[];support=[];observed=[];checks=[]
    periods=x.index.to_period('M')
    for month in pd.period_range('2025-01','2026-12',freq='M'):
        n=int((periods<month).sum())
        h=x.iloc[:n]
        assert h.index[-1]<month.start_time and x.index[n]==month.start_time
        lag=h.lag.to_numpy()
        pos=np.maximum(lag,0);neg=np.maximum(-lag,0)
        assert np.array_equal(pos+neg,abs(lag)) and not (pos*neg).any()
        support.append(dict(mes=str(month),n=n,subidas=(lag>0).sum(),caidas=(lag<0).sum(),ceros=(lag==0).sum(),
           nominal_05=n*.05,nominal_01=n*.01,nominal_01_subidas=.01*(lag>0).sum(),nominal_01_caidas=.01*(lag<0).sum()))
        for model,extra in [('M2-L',[]),('M2-LQ',['Q']),('M2-LL',['M2-LL']),('M2-LG',['M2-LG'])]:
            X=h[['logn','D','L']+extra].values
            m=X.shape[1];k=m+3
            sc=np.max(abs(X),axis=0)
            assert min(sc)>0 and min(X[:,0])>=0
            B=np.column_stack([np.ones(n),pos,neg,X/sc])
            G=constraints(m)
            # Ejemplo algebraico en escala de cuantiles negativos. No se aplica a retornos.
            b=np.r_[-2.,-.4,-.7,np.full(m,.1)]
            witness=np.r_[b,2*b]
            assert np.max(G@witness)<0 and G.shape==(2*(2**m+2),2*k)
            if n==253:
                checks.append(dict(modelo=model,coeficientes=2*k,desigualdades=len(G),holgura_minima=-max(G@witness)))
            for rho in grid:
                H=lfilter([1],[1,-rho],B,axis=0)
                old,_,scale=design(lag,X,rho,n)
                np.testing.assert_array_equal(sc,scale)
                nested=np.column_stack([H[:,0],H[:,1]+H[:,2],H[:,3:]])
                err=abs(nested-old).max()
                assert err<1e-10
                rank=np.linalg.matrix_rank(H)
                joint=np.linalg.matrix_rank(block_diag(H,H))
                assert rank==k and joint==2*k and np.linalg.matrix_rank(old)==k-1
                assert np.linalg.matrix_rank(H[:,:6])==6
                cond,v=geometry(H)
                # Fracción de variación del contraste que sobrevive al control simétrico.
                diff=H[:,1]-H[:,2]
                U=np.linalg.qr(old,mode='reduced')[0]
                res=diff-U@(U.T@diff)
                ctr=diff-U[:,0]*(U[:,0]@diff)
                frac=res@res/(ctr@ctr)
                # Eliminar cada mes como bloque de filas, sin alterar la recursión histórica.
                F=np.linalg.qr(H,mode='reduced')[0]
                start=np.r_[0,1+np.flatnonzero(np.diff(periods[:n].asi8)),n]
                weights=[np.linalg.norm(F[a:z],ord=2)**2 for a,z in zip(start,start[1:])]
                assert max(weights)<1-1e-10
                rows.append(dict(modelo=model,mes=str(month),n=n,rho=rho,k=k,rango=rank,rango_conjunto=joint,
                    condicion=cond,vif_pos=v[0],vif_neg=v[1],vif_max=max(v),vif_llm=v[-1] if extra else np.nan,
                    frac_contraste=frac,frac_llm=1/v[-1] if extra else np.nan,
                    peso_max_mes=max(weights),meses_retirados=len(weights),error_anidacion=err))
    for model,q in pr.items():
        for j,alpha in enumerate((.05,.01)):
            hit=y<q[:,j]
            for tag,mask in [('subida',x.lag.values[253:]>0),('caida',x.lag.values[253:]<0),('cero',x.lag.values[253:]==0)]:
                observed.append(dict(modelo=model,alfa=alpha,rezago=tag,dias=mask.sum(),excepciones=hit[mask].sum(),esperadas=mask.sum()*alpha))
    df=pd.DataFrame(rows)
    assert len(df)==480 and df.n.min()==253 and df.n.max()==952
    summary=df.groupby('modelo',sort=False).agg(disenos=('k','size'),rango_min=('rango','min'),rango_conjunto_min=('rango_conjunto','min'),
        condicion_max=('condicion','max'),vif_pos_max=('vif_pos','max'),vif_neg_max=('vif_neg','max'),vif_max=('vif_max','max'),
        vif_llm_max=('vif_llm','max'),frac_contraste_min=('frac_contraste','min'),frac_llm_min=('frac_llm','min'),
        peso_mes_max=('peso_max_mes','max'),omisiones=('meses_retirados','sum'),error_max=('error_anidacion','max')).reset_index()
    for name,data in [('resumen',summary),('ventanas',rows),('soporte',support),('restricciones',checks),('excepciones_previas',observed)]:save(name,data)
if __name__=='__main__':main()
