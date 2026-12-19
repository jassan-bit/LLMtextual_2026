"""Certificados independientes, sin seleccionar parámetros en evaluación."""
from auditar import *
from math import comb
from scipy.stats import chi2
z=data()
def read(f):return pd.read_csv(out/(f+'.csv'))
p=read('perfil');l=read('limite');sep=read('individual')
assert len(p)==156 and len(l)==13 and len(sep)==26
for name,h in p.groupby('modelo'):
    assert max(np.diff(h.suma))<1e-10 and max(np.diff(h.precio))<1e-8
    assert h.iloc[-1].precio<1e-8
assert np.allclose(l.precio,l.derivada_der_ahorro,atol=1e-7) and (l.precio>0).all()
assert np.allclose(sep[sep.nivel==.99][['a','b','c']],[.1,0,0])
n=365
for name in l.modelo:
    q=z['q'][:n,1];y=z['y'][:n];s=z['s'][:n];u=z['u_'+name][:n];v=u/max(abs(u))
    H=np.c_[s,v,s*v]
    residual=y-q*(1+.1*s)
    assert abs(residual).min()>1e-9
    terms=H*((((residual<0)-.01)*q)[:,None])
    def gap(U):return -U[...,0]-np.max(abs(U[...,1:]),axis=-1)
    g=terms.sum(0)
    assert gap(g)>0
    margins=gap(g-terms)/(n-1)
    flag=y<q
    row('vertice99','modelo margen margen_min_sin_dia omisiones_no_optimas omisiones_no_optimas_excepciones_base',name,gap(g)/n,min(margins),sum(margins<=0),sum(margins[flag]<=0))
# Para cada secuencia factible el DQ completo domina a su submodelo sin cuantil.
q=z['q'][365:,1];y=z['y'][365:];n=len(y)
lo=y<1.1*q;hi=y<.9*q
assert sum(hi^lo)==3
for i,choices in enumerate(product([0,1],repeat=3)):
    h=lo.copy();h[lo^hi]=choices
    X=np.column_stack([np.ones(n-4)]+[h[4-j:n-j]-.01 for j in range(1,5)])
    e=h[4:]-.01
    value=np.linalg.norm(np.linalg.qr(X,mode='reduced')[0].T@e)**2/.0099
    assert np.linalg.matrix_rank(X)==5
    np.testing.assert_allclose(value,e@X@np.linalg.lstsq(X,e,rcond=None)[0]/.0099)
    row('envolvente','escenario excepciones cota_inferior_DQ cota_superior_p_asintotica',i+1,sum(h),value,chi2.sf(value,6))
k=sum(y<q)
assert k==6 and sum(sum((y<q)[j:]&(y<q)[:-j]) for j in range(1,5))==2
# Ningún par cercano o un único intervalo corto entre días consecutivos de excepción.
zero=comb(n-4*(k-1),k)
one=(k-1)*sum(comb(n-j-4*(k-2),k-1) for j in range(1,5))
exact=1-(zero+one)/comb(n,k)
a=read('base').query("modelo=='AS_M2-L' and periodo==2026 and nivel==0.99").iloc[0]
assert abs(exact-a.p_pares_MC)<.003
row('pares','dias excepciones distancia_max pares p_condicional_exacta p_MC',n,k,4,2,exact,a.p_pares_MC)
save()
