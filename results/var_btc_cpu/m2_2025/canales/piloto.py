"""CPU. No pronósticos, precios ni modelos nuevos. Ejecutar desde la carpeta privada."""
import sys,json,hashlib,platform
from pathlib import Path
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent/'geo'))
import audit as a
from audit import np,pd,scipy,sklearn,matplotlib
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
# Muestreo de replica_abstencion/muestra.py con el corpus privado ya verificado.
from cohorte import cohort,sample,anterior
from sklearn.feature_extraction.text import TfidfVectorizer

def draw(data):
    d,k,_=cohort(data)
    blocked=np.unique(np.r_[k,sample(d),anterior(d),d.index[d.train]])
    ix=d.index[~d.date.isin(d.loc[blocked,'date'])]
    canon=d.title.str.lower().str.replace(r'[^a-z0-9]+',' ',regex=True).str.strip()
    X=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,4),dtype=np.float32).fit_transform(canon)
    def similar(rows,ref):
        return np.asarray((X[rows]@X[ref].T).max(axis=1).toarray()).ravel()>=.85
    ix=ix[~similar(ix,blocked)]
    pool=d.loc[ix].copy()
    # Cribado temático sin consultar la proyección, ni exigir modalidad.
    danger=pool.s.str.contains(r'\b(?:bear\w*|crash\w*|down\w*|drop\w*|fall\w*|lower|declin\w*|plung\w*|dump\w*|pullback\w*|correct\w*|sell[ -]?off\w*|loss\w*|bleed\w*|slid\w*|dip\w*|weak\w*|collapse\w*|breakdown\w*|tumble\w*|sink\w*|slip\w*|retreat\w*|capitulat\w*|plummet\w*)\b')
    rng=np.random.default_rng(240126)
    ids=[]
    for sub,n in [(pool,100),(pool[danger],80)]:
        before=len(ids)
        for i in rng.permutation(sub.index):
            if ids and (d.date[i] in set(d.date[ids]) or similar([i],ids)[0]):continue
            ids.append(i)
            if len(ids)==before+n:break
        assert len(ids)==before+n,(len(pool),pool.date.nunique(),danger.sum(),len(ids))
    order=rng.permutation(len(ids))
    assert not set(ids).intersection(blocked)
    return d,np.array(ids)[order],order<100

a.init()
d=a.d
_,ids,group=draw(d)
raw=Path('lectura_replica.txt').read_bytes()
assert a.sha(raw)=='63523d815156352365e46ac53eaca1e2bcfa573a7bf423aee7d0f1129b3d062f'
r=pd.Series(list(''.join(raw.decode().split())),index=ids)
assert d.date[ids].nunique()==180 and not set(d.date[ids])&set(d.date[a.ref.index])
samples={'inicial':a.ref,'azar':r[group],'deterioro':r[~group]}
for sample,expected in zip(samples.values(),[[12,42,28,34,13,71],[12,23,15,13,5,32],[17,37,6,4,10,6]]):
    assert sample.value_counts().reindex(list('BDAUMX')).tolist()==expected
    assert not d.train[sample.index].any()
cal=pd.date_range('2024-04-23','2026-12-18')
def total(x):return pd.Series(x,index=d.index).groupby(d.date).sum().reindex(cal,fill_value=0)
def divide(x,n):return x.div(n.where(n>0)).fillna(0)
n=total(np.ones(len(d),int));m=total(d.modal.astype(int));c=n-m
pi=divide(m,n)
assert sum(n==0)==5 and n.sum()==11053
def export(name,rows):pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
def result(rows,cols,*v):
    assert len(cols.split())==len(v)
    rows.append(dict(zip(cols.split(),v)))
horizon=[];daily=[];scores=[];tests=[];coverage=[]
for label,ref in samples.items():
    h=ref[ref.isin(list('ABDU'))]
    b=d.modal[h.index];f=h.isin(list('AB'))
    tp,fp,fn,tn=[sum(v) for v in (b&f,b&~f,~b&f,~b&~f)]
    result(horizon,'muestra n claros VP FP FN VN precision sensibilidad especificidad omisiones_bajistas futuros_bajistas',label,len(ref),len(h),tp,fp,fn,tn,tp/(tp+fp),tp/(tp+fn),tn/(tn+fp),sum(~b&(h=='B')),sum(h=='B'))
for year in [0,2024,2025,2026]:
    j=cal.year==year if year else np.ones(len(cal),bool)
    result(coverage,'periodo dias titulares modales ambos solo_M solo_C vacios un_modal un_complementario',year,sum(j),n[j].sum(),m[j].sum(),sum(j&(m>0)&(c>0)),sum(j&(m>0)&(c==0)),sum(j&(m==0)&(c>0)),sum(j&(n==0)),sum(j&(m==1)),sum(j&(c==1)))
def evaluate(label,task,h,values,pairs):
    if h.empty:return
    y=h.isin(['D','B']).values
    dates,ix=np.unique(d.date[h.index],return_inverse=True)
    if y.all() or not y.any():
        result(scores,'modelo muestra tarea medida n dias bajas validas auc inferior superior',name,label,task,'sin_dos_clases',len(y),len(dates),sum(y),0,None,None,None)
        return
    rng=np.random.default_rng(602)
    wt=rng.multinomial(len(dates),np.ones(len(dates))/len(dates),5000)[:,ix].astype(float)
    den=wt[:,y].sum(1)*wt[:,~y].sum(1)
    keep=den>0;wt=wt[keep]
    res={}
    for k,v in values.items():
        x=v.loc[h.index].values
        assert np.isfinite(x).all()
        mat=(1+np.sign(x[y,None]-x[~y]))/2
        assert np.isclose(mat.mean(),roc_auc_score(y,x))
        res[k]=(mat.mean(),((wt[:,y]@mat)*wt[:,~y]).sum(1)/den[keep])
    for k,l in pairs:
        res[k+'_menos_'+l]=(res[k][0]-res[l][0],res[k][1]-res[l][1])
    for k,(v,reps) in res.items():
        result(scores,'modelo muestra tarea medida n dias bajas validas auc inferior superior',name,label,task,k,len(y),len(dates),sum(y),sum(keep),v,*np.quantile(reps,[.025,.975]))
for name,key in [('Llama','M2-LL'),('Gemma','M2-LG')]:
    a.name=name;a.prepare(key)
    z=pd.Series(a.z)
    M=divide(total(z*d.modal),m);C=divide(total(z*(~d.modal)),c)
    H=pi*M;F=divide(total(z),n)
    old=pd.read_csv(key+'.csv',parse_dates=True,index_col=0).signal
    e1=abs(H-old).max();e2=abs(F-H-(1-pi)*C).max()
    assert max(e1,e2)<1e-12 and (M[m==0]==0).all() and (C[c==0]==0).all()
    frame=pd.DataFrame(dict(n=n,nM=m,nC=c,pi=pi,M=M,C=C,hay_M=m>0,hay_C=c>0))
    assert frame.index.equals(old.index) and not frame.isna().any().any()
    f=Path('canales_'+key+'.csv')
    frame.to_csv(f)
    result(tests,'modelo error_historico error_media sha256_privado',name,e1,e2,a.sha(f.read_bytes()))
    for year in [0,2024,2025,2026]:
        j=(m>0)&(c>0)
        if year:j&=cal.year==year
        X=frame.loc[j,['M','C']]
        result(daily,'modelo periodo ambos signos_opuestos rho_MC sd_M sd_C sd_historica rango_centrado',name,year,sum(j),sum(M[j]*C[j]<0),spearmanr(M[j],C[j]).statistic,M[j].std(),C[j].std(),H[j].std(),np.linalg.matrix_rank(X-X.mean()))
    def expand(x):return d.date.map(x)
    # Resumen diario simétrico, sin elegir un canal según el titular evaluado.
    E=divide(M+C,(m>0).astype(int)+(c>0).astype(int))
    assert np.allclose(E[n>0],frame[['M','C']].where(frame[['M','C']].ne(0)).mean(axis=1)[n>0])
    v=expand(M).where(d.modal,expand(C))
    count=expand(m).where(d.modal,expand(c))
    assert (count>0).all()
    other=(v*count-z)/(count-1).where(count>1)
    for label,ref in samples.items():
        h=ref[ref.isin(list('ABDU'))]
        # Proxies con una referencia parcial por fecha, no etiquetas del día completo.
        methods=dict(equilibrada=expand(E),M=expand(M),C=expand(C),historica=expand(H),libre=expand(F),canal_propio=v,titular=z)
        diffs=[('equilibrada','historica'),('equilibrada','libre'),('canal_propio','historica'),('canal_propio','libre')]
        for task,b in [('claros',h),('sin_anclas',h[d.seed_free[h.index]]),('modal',h[d.modal[h.index]]),('complemento',h[~d.modal[h.index]])]:
            evaluate(label,task,b,methods,diffs)
        for task,b in [('futuro',h[h.isin(['A','B'])]),('vigente',h[h.isin(['D','U'])])]:
            evaluate(label,task,b,dict(equilibrada=expand(E),historica=expand(H),M=expand(M),C=expand(C),libre=expand(F)),[('M','historica'),('C','historica'),('M','C')])
        k=h[count[h.index]>1]
        evaluate(label,'sin_titular',k,dict(resto=other,con_titular=v),[('resto','con_titular')])
export('cobertura',coverage);export('horizonte',horizon);export('diario',daily);export('pruebas',tests);export('direccion',scores)
