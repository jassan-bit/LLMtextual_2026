"""Diagnóstico en CPU. Ejecutar desde M2 como python -m formato.analisis."""
import numpy as np,pandas as pd,re,unicodedata as ud
from pathlib import Path
from editorial.estudio import read,sources,summarize,mix,pc,score,sim,check
from eventos.estudio_eventos import inputs,boot,unit
out=Path('formato')
def features(x):
    words=re.findall('[A-Za-z]{2,}',x)[1:]
    return [sum(w[0].isupper() for w in words)/max(len(words),1),len(x),
            sum(ud.category(z).startswith('P') for z in x)/len(x),
            sum(z.isdigit() for z in x)/len(x),len(re.findall(r'\d+(?:[.,]\d+)*',x)),int('%' in x),int('$' in x)]
def r2(y,x):
    z=y-y.mean(axis=0)
    h=x-x.mean(axis=0)
    e=z-h@np.linalg.lstsq(h,z,rcond=None)[0]
    return 1-(e**2).sum()/(z**2).sum()
def save(name,data,cols):
    a=pd.DataFrame(data,columns=cols.split())
    check(not a.isnull().any().any())
    a.to_csv(out/(name+'.csv'),index=False,float_format='%.11g')
def run():
    dates,i,j,X=read()
    d,t,c=inputs()
    check(t.ok.sum()==80 and t.eligible.all() and (dates.year[i]==d.year).all())
    tr=dates.year==2024;T=tr[i]
    H=np.array([features(s) for s in d.title])
    Z=(H-H[T].mean(0))/H[T].std(0)
    n,m=summarize(dates,i,j,X)
    shares=mix(n,m)[1]
    base=pd.read_csv('base_pca.csv',float_precision='round_trip')
    axes=[];exc=[];diag=[];style=[];res=[];origin=[];stats=[]
    for k,nm in enumerate('iniciales longitud puntuacion digitos numeros porcentaje dolar'.split()):
        stats.append([nm,H[T,k].mean(),H[T,k].std(),r2(X[T],H[T,k:k+1]),np.corrcoef(H[T,k],X[T]@base.pc1.values)[0,1]])
    for method,p,bal in [('original',0,False),('iniciales',1,False),('sin_numericas',3,False),('completo',7,False),('completo_balance',7,True)]:
        A=Z[:,:p]
        B,_,rank,_=np.linalg.lstsq(A[T],X[T]-X[T].mean(0),rcond=None)
        check(rank==p)
        Y=X-A@B
        check(np.max(abs(A[T].T@Y[T]),initial=0)<1e-8)
        _,m=summarize(dates,i,j,Y)
        a,_=mix(n,m,bal)
        mu,w,var=pc(a[tr])
        if not p:
            np.testing.assert_allclose(w,base.pc1,rtol=0,atol=1e-10)
        q=(a-mu)@w;F=(Y-mu)@w
        axes.append([method,var,abs(w@base.pc1),q[tr].std(),1-Y[T].var(0).sum()/X[T].var(0).sum()])
        for year in [2025,2026,'total']:
            I=~tr if year=='total' else dates.year==year
            diag.append([method,year,I.sum(),r2(q[I],shares[I,:2]),r2(a[I],shares[I,:2]),r2(F[I[i]],H[I[i]]),q[I].std()/q[tr].std()])
            for col,src in enumerate(sources):
                J=I[i]&(j==col)
                if not J.any():continue
                style.append([method,year,src,J.sum(),np.corrcoef(H[J,0],F[J])[0,1],r2(F[J],H[J]),F[J].std()])
                if year=='total':continue
                other,_=mix(n,m,bal,col)
                keep=n.sum(1)>n[:,col]
                K=I&keep&(n[:,col]>0)
                metrics=[sim(a[K]-mu,other[K]-mu),*score(q[K],(other[K]-mu)@w)]
                exc.append([method,year,src,K.sum(),(I&~keep).sum(),*metrics,int(min(metrics)>=.80)])
        U=unit(Y-mu)
        u=t.copy()
        u['cos']=(U[u.p]*U[u.q]).sum(1)
        u['gap']=abs(F[u.p]-F[u.q])
        u['control']=[np.mean([U[l]@U[r] for l,r,_ in c[k]]) for k in t.index]
        u['gapcontrol']=[np.mean([abs(F[l]-F[r]) for l,r,_ in c[k]]) for k in t.index]
        u['delta']=u.cos-u.control
        if not p:ref=u.delta.copy()
        u['change']=u.delta-ref
        for name,f in [('revisado',u[u.ok]),('automatico',u),('moderado',u[u.ok&(u.lex<.5)])]:
            for tag,g in [('total',f),*list(f.groupby('pair')),*list(f.groupby('year'))]:
                res.append([method,name,tag,len(g),g.date.nunique(),g.cos.mean(),g.control.mean(),g.delta.mean(),*boot(g,g.delta),g.change.mean(),*boot(g,g.change),(g.delta>0).sum(),g.gap.mean(),g.gapcontrol.mean(),*score(F[g.p],F[g.q])])
        for pair,g in u[u.ok].groupby('pair'):
            D=Y[g.p]-Y[g.q];M=g.date.str[:7].values
            wins=sum(int(v@D[M!=mth].mean(0)>0) for v,mth in zip(D,M))
            origin.append([method,pair,len(g),wins,wins/len(g),F[g.q].std()/F[g.p].std()])
    save('ejes',axes,'metodo varianza_PC1 coseno_abs_original desv_train R2_formato_vector_train')
    save('exclusiones',exc,'metodo periodo fuente dias perdidos vector pearson lin aprobado')
    save('dependencia',diag,'metodo periodo dias R2_cuotas_PC1 R2_cuotas_vector R2_formato_PC1_titular desv_relativa')
    save('estilo',style,'metodo periodo medio n corr_iniciales R2_formato desv_PC1')
    save('eventos',res,'metodo grupo bloque n dias coseno control ventaja p025 p975 cambio cambio025 cambio975 positivos distancia_PC1 distancia_control pearson lin')
    save('origen',origin,'metodo medios n aciertos fraccion razon_desv_B_A')
    save('variables',stats,'variable media_2024 desv_2024 R2_simple_vector corr_PC1_original')
if __name__=='__main__':run()
