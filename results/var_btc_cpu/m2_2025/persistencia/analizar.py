"""Descomposición pareada de pérdidas archivadas, sin ajuste ni inferencia textual."""
import sys,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
out=Path(__file__).resolve().parent
root=out.parent
sys.path.insert(0,str(root))
from regimen.diagnostico import inputs,check,resample
ref=root/'comparacion_asx'
keys=['M2-L','M2-LQ','M2-LL','M2-LG']
def read():
    h=inputs()[0]
    data={}
    for name,folder in [('BTC_ASX_717.npz',ref),('privado_tres.npz',root/'tres')]:
        sha=json.loads((folder/'ejecucion.json').read_text())['sha256']
        with np.load(check(Path(name).read_bytes(),sha if isinstance(sha,str) else sha[name]),allow_pickle=False) as z:
            data.update({('SIM_'+k if folder!=ref else k):v for k,v in z.items()})
    adj=pd.read_csv(check((ref/'ajustes.csv').read_bytes(),'866e0a2bd0c1610564751ca0989c973c47fd79e87b0232d914252bd247b80b4c'))
    assert len(adj)==96 and h.index.equals(pd.date_range('2025-01-01','2026-12-18'))
    mon=h.index.strftime('%Y-%m').to_numpy()
    def daily(c):return adj.pivot(index='mes',columns='modelo',values=c).loc[mon,keys].to_numpy()
    s,b,a=map(daily,['rho_sim','rho_control','rho_as'])
    assert (s==s[:,[0]]).all() and (b==a[:,[0]]).all()
    assert set(data)=={tag+k for tag in ['SIM_','FIJO_','BASE_','AS_'] for k in keys}
    for v in data.values():assert v.shape==(717,2) and np.isfinite(v).all() and np.max(v[:,1]-v[:,0])<1e-8
    for i,k in enumerate(keys):
        for u,v,l,r in [('FIJO_','BASE_',s,b),('AS_','BASE_',a,b),('AS_','FIJO_',a,s)]:
            ix=l[:,i]==r[:,i]
            np.testing.assert_array_equal(data[u+k][ix],data[v+k][ix])
    assert (a[:,:3]==b[:,:3]).all()
    ch=a[:,-1]!=b[:,-1]
    assert ch.sum()==91 and (s[ch,-1]==a[ch,-1]).all()
    return h.y.values,data,mon,s[:,0],b[:,0],ch

def save(name,rows):pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def terms(L,k):
    S,F,B=[L[t+'M2-L'] for t in ('SIM_','FIJO_','AS_')]
    T,U,V,W=[L[t+k] for t in ('SIM_','FIJO_','BASE_','AS_')]
    D={'texto_comun':B-V,'seleccion':V-W,'total':B-W,
       'texto_alternativo':F-U,'interaccion_rho':(B-V)-(F-U),
       'texto_simetrico':S-T,'interaccion_asimetria':(F-U)-(S-T),
       'asimetria_control':S-F,'persistencia_control':F-B,'cambio_global':S-W}
    np.testing.assert_allclose(D['total'],D['texto_comun']+D['seleccion'],atol=1e-14)
    np.testing.assert_allclose(S-W,(S-F)+(F-B)+(B-V)+(V-W),atol=1e-14)
    np.testing.assert_allclose(B-W,(S-T)+D['interaccion_asimetria']+D['interaccion_rho']+D['seleccion'],atol=1e-14)
    return B,D
def main():
    assert __debug__
    y,p,m,s,b,ch=read()
    stats=[];by=[];month=[];omit=[];counter=[]
    groups={'2025':m<'2026','2026':m>='2026','cambio_gemma':ch,'resto':~ch,
            'calendarios_distintos':s!=b,'calendarios_iguales':s==b}
    for j,a in enumerate([.05,.01]):
        L={k:(y-q[:,j])*(a-(y<q[:,j]).astype(float)) for k,q in p.items()}
        for k in keys[1:]:
            B,D=terms(L,k)
            for g,ix in groups.items():
                for t in ['texto_comun','seleccion','total','texto_alternativo','interaccion_rho']:
                    by.append(dict(modelo=k,alfa=a,grupo=g,n=ix.sum(),termino=t,ganancia_grupo=100*D[t][ix].sum()/B[ix].sum(),aporte_pp=100*D[t][ix].sum()/B.sum()))
            for mo in np.unique(m):
                ix=m==mo
                for t in ['texto_comun','seleccion','total','interaccion_rho']:
                    month.append(dict(modelo=k,alfa=a,mes=mo,n=ix.sum(),termino=t,aporte_pp=100*D[t][ix].sum()/B.sum()))
                    omit.append(dict(modelo=k,alfa=a,mes_omitido=mo,termino=t,ganancia=100*D[t][~ix].sum()/B[~ix].sum()))
            if k=='M2-LG':
                for tag in ['FIJO_M2-L','AS_M2-L','FIJO_M2-LG','BASE_M2-LG']:
                    counter.append(dict(alfa=a,serie=tag,rho=.5 if tag.startswith('FIJO') else .8,n=ch.sum(),QL=L[tag][ch].mean(),excepciones=(y[ch]<p[tag][ch,j]).sum()))
        for size in [14,7,28]:
            W=resample(717,size)
            assert W.shape==(5000,717) and (W.sum(1)==717).all()
            for k in keys[1:]:
                B,D=terms(L,k)
                den=W@B
                for t,v in D.items():
                    lo,hi=np.percentile(100*(W@v)/den,[2.5,97.5])
                    stats.append(dict(modelo=k,alfa=a,bloque=size,termino=t,delta_QL=v.mean(),aporte_pp=100*v.sum()/B.sum(),inferior=lo,superior=hi))
    for name,rows in [('descomposicion',stats),('grupos',by),('meses',month),('omision',omit),('factorial_gemma',counter)]:save(name,rows)
if __name__=='__main__':main()
