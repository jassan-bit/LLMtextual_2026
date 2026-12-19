from diagnostico99 import *
from itertools import combinations
def main():
    x,q,h,names,m=read()
    ix=np.flatnonzero(h)
    v=-q
    tab=[];pairs=[]
    for j,k in enumerate(names):
        f=v[:,j]
        assert (ix+2<len(h)).all()
        tab.append(dict(modelo=k,n=len(ix),amplian_dia1=(f[ix+1]>f[ix]).sum(),moderan_dia2=(f[ix+2]<f[ix+1]).sum(),
            media_dia0=f[ix].mean(),media_dia1=f[ix+1].mean(),media_dia2=f[ix+2].mean(),
            margen_minimo=(-x.y.values[ix]-f[ix]).min()))
        for l in range(j):
            pairs.append(dict(modelo1=names[l],modelo2=k,correlacion=np.corrcoef(f,v[:,l])[0,1],
                  diferencia_abs_media=abs(f-v[:,l]).mean(),mismas_excepciones=int(h.sum())))
    save('respuesta',tab);save('similitud',pairs)
    # Comprobación de la cuenta combinatoria en una muestra pequeña exhaustiva.
    n=18;K=4;C=math.comb
    cases=sum(sum(b-a<=4 for a,b in zip(u,u[1:]))>=2 for u in combinations(range(n),K))
    assert cases==C(n,K)-C(n-4*(K-1),K)-(K-1)*(C(n-4*(K-2),K)-C(n-4*(K-1),K))
    for i in (1,2):
        t=ix[:-1][np.diff(ix)==i]
        assert len(t)==1
        assert (v[t[0]+1]>v[t[0]]).all() and (i==1 or (v[t[0]+2]<v[t[0]+1]).all())
if __name__=='__main__':main()
