"""Contabilidad, sensibilidades y rango. Sin ajuste de parámetros ni pronósticos nuevos."""
import sys,io,hashlib,json,zipfile
from pathlib import Path
from collections import defaultdict
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent/'tres'))
from procesar import docs,direction,np,pd
from scipy.special import softmax
from scipy.stats import spearmanr
assert __debug__
tables=defaultdict(list)
def row(f,cols,*vals):
    assert len(cols.split())==len(vals)
    tables[f].append(dict(zip(cols.split(),vals)))
def verified(data,h):
    assert hashlib.sha256(data).hexdigest()==h
    return io.BytesIO(data)
def file(f,h):return verified(Path(f).read_bytes(),h)
dates=pd.date_range('2025-01-01','2025-12-31')
market=pd.read_csv(file('market.csv','29365e4453e209e1e217cf29136ecdc5eb1025066a7fe59f86d2bbeda4ceaec0')).query("symbol=='BTCUSDT' and complete").set_index('date').close
market.index=pd.to_datetime(market.index,utc=True).tz_localize(None)
ret=100*np.log(market.asfreq('D')).diff()
vol=ret.rolling(20).std().shift(1).loc['2024-04-23':'2025-12-31'].values
assert len(vol)==618 and np.isfinite(vol).all()
S=np.array([((vol[:i]<vol[i]).sum()+.5*(vol[:i]==vol[i]).sum())/i for i in range(253,618)])
s=2*S-1
with zipfile.ZipFile('BTC_transicion_20260901_20261218.zip') as f:
    x=pd.read_csv(verified(f.read('privado_transicion/predictores.csv'),'4b14deaf5c26338aec972462e67826e24c804dd23501a4a6970b5ab3a3219a8b'),index_col=0,parse_dates=True,nrows=618).loc[dates]
q=np.load(file('BTC_ASX_717.npz','e24a170c32c8cdcf26d2e161455b8823b0ceca6a061004028f29b694b0d43a41'))['AS_M2-L'][:365]
assert q.shape==(365,2) and (q[:,1]<=q[:,0]).all() and (q<0).all()
d=docs().iloc[:5922].copy()
assert d.date.max()==dates[-1] and d.train.sum()==2077
bydate=d.groupby('date').indices
groups=[bydate.get(t,np.array([],int)) for t in dates]
N=np.array(list(map(len,groups)))
pi=np.array([d.modal.values[j].mean() if len(j) else 0 for j in groups])
assert np.allclose(np.log1p(N),x.logn) and N.sum()==3845
multi=N>=2
for label,j in [('total',N>=0),('estres',S>=.75),('resto',S<.75)]:
    for k,alpha in enumerate([.05,.01]):
        exc=ret.loc[dates].values<q[:,k]
        row('soporte','grupo nivel dias titulares vacios uno multiples esperadas observadas con_eleccion',label,1-alpha,sum(j),N[j].sum(),sum(j&(N==0)),sum(j&(N==1)),sum(j&multi),alpha*sum(j),sum(exc&j),sum(exc&j&multi))
control=np.c_[s,x.logn,pi,x.D,x.L]
def norm(v):
    return (v-v.mean(0))/v.std(0)
def design(A):return np.c_[np.ones(len(A)),norm(A)]
def rankcheck(A):
    h=np.linalg.svd(A,compute_uv=False)
    return int(sum(h>h[0]*max(A.shape)*np.finfo(float).eps)),h[0]/h[-1]
def diag(tag,V):
    H=design(np.column_stack([control,V]))
    rank,cond=rankcheck(H)
    W=H*np.linalg.norm(q,axis=1)[:,None]
    assert rankcheck(W)[0]==rank
    # La diagonal de QQ' da la palanca sin ajustar respuestas.
    lev=(np.linalg.qr(W,mode='reduced')[0]**2).sum(1)
    assert np.isclose(lev.sum(),rank)
    H0=H[:,:-1]
    U=np.linalg.qr(H0,mode='reduced')[0]
    b=H[:,-1]
    fraction=np.linalg.norm(b-U@(U.T@b))**2/len(H)
    sub=[rankcheck(H[dates.quarter!=i]) for i in range(1,5)]
    row('rango','modelo columnas_texto p rango condicion condicion_ponderada palanca_max fraccion_ultima_unica rango_min_omision_trimestre condicion_max_omision',name,tag,H.shape[1],rank,cond,rankcheck(W)[1],lev.max(),fraction,min(i[0] for i in sub),max(i[1] for i in sub))
def pool(z,t):
    w=softmax(t*abs(z))
    f=w@z
    # Derivada respecto de t, con saliencia absoluta congelada.
    der=w@((z-f)*abs(z))
    return f,w,der
def resample(block):
    rng=np.random.default_rng(1701+block)
    starts=rng.integers(365,size=(5000,(365+block-1)//block,1))
    ids=((starts+np.arange(block))%365).reshape(5000,-1)[:,:365]
    return np.bincount((ids+365*np.arange(5000)[:,None]).ravel(),minlength=5000*365).reshape(5000,365).astype(float)
weights={l:resample(l) for l in (7,14,28)}
meta=json.loads((out.parent/'tres/ejecucion.json').read_text())
for name,key in [('Llama','M2-LL'),('Gemma','M2-LG')]:
    A=np.load(key+'.npz',allow_pickle=False)['x']
    verified(A.tobytes(),meta['modelos'][key]['sha256_matriz'])
    # Se reproduce el eje validado de 2024, sin modificarlo.
    raw=direction(d,A[:len(d)])
    sd=raw[d.train].std()
    z=raw/sd
    old=pd.read_csv(file(key+'.csv',meta['sha256'][key+'.csv']),index_col=0,parse_dates=True,nrows=618).loc[dates].signal
    h=np.array([(raw[j]*d.modal.values[j]).mean() if len(j) else 0 for j in groups])
    assert abs(h-old).max()<1e-12
    B=np.zeros((365,A.shape[1]))
    for i,j in enumerate(groups):
        if len(j):B[i]=A[j].mean(axis=0,dtype=float)
    rank=rankcheck(B[N>0])[0]
    row('denso','modelo d rango_medias nulidad_min_lineal error_historico sd_2024',name,A.shape[1],rank,A.shape[1]-rank,abs(h-old).max(),sd)
    saved={}
    for method,level in [('Mean',0)]+[(m,t) for m in ['Attention','Cross'] for t in [.5,1,2]]:
        scale=np.ones(365) if method!='Cross' else 2*S
        values=np.zeros((365,6))
        for i in np.flatnonzero(N):
            u=z[groups[i]];t=level*scale[i]
            f,w,der=pool(u,t)
            assert np.isclose(w.sum(),1) and u.min()-1e-10<=f<=u.max()+1e-10
            delta=0
            if len(u)>1:
                loo=np.array([pool(np.delete(u,k),t)[0] for k in range(len(u))])
                delta=max(abs(f-loo))
                if method=='Mean':assert np.isclose(delta,max(abs(u-u.mean()))/(len(u)-1))
                if level==1:
                    numerical=(pool(u,t+1e-5)[0]-pool(u,t-1e-5)[0])/2e-5
                    assert np.isclose(numerical,der,atol=1e-7)
            values[i]=[f,1/(w@w),max(w),delta,der*scale[i],w@d.modal.values[groups[i]]]
        F,ne,peak,delta,J,modal=values.T
        if level in [0,1]:
            saved[method]=values
            diag(method,F)
            if level==1:diag(method+'+derivada',np.c_[F,J])
        base=saved['Mean']
        for label,j in [('total',multi),('estres',multi&(S>=.75)),('resto',multi&(S<.75))]:
            row('sensibilidad','modelo metodo beta grupo dias mediana_N mediana_efectiva mediana_fraccion mediana_maximo mediana_cambio p95_cambio media_cambio rho_media signos_distintos peso_modal_medio',name,method,level,label,sum(j),np.median(N[j]),np.median(ne[j]),np.median(ne[j]/N[j]),np.median(peak[j]),np.median(delta[j]),np.quantile(delta[j],.95),delta[j].mean(),spearmanr(F[j],base[j,0]).statistic,sum(F[j]*base[j,0]<0),modal[j].mean())
        if level==1:
            for l,W in weights.items():
                b=W[:,multi]
                diff=(delta-base[:,3])[multi]
                draws=b@diff/b.sum(1)
                row('bloques','modelo metodo bloque replicas diferencia_media p025 p975',name,method,l,len(draws),diff.mean(),*np.quantile(draws,[.025,.975]))
    M,T,C=[saved[k][:,0] for k in ('Mean','Attention','Cross')]
    # Solapamiento de subespacios al omitir trimestres o retirar controles.
    for tag,A0 in [('Attention',T),('Mean',M)]:
        for period in range(5):
            j=dates.quarter!=period
            for full in [0,1]:
                H=design(np.c_[control[j],A0[j],s[j]*A0[j]]) if full else design(np.c_[s[j],A0[j],s[j]*A0[j]])
                U=np.linalg.qr(H,mode='reduced')[0]
                v=norm(C[j])
                frac=np.linalg.norm(v-U@(U.T@v))**2/len(v)
                assert 0<=frac<=1
                row('solapamiento','modelo comparador trimestre_excluido controles dias fraccion_cross_ortogonal',name,tag,period,full,sum(j),frac)
    diag('Mean+Attention',np.c_[M,T])
    diag('Mean+Attention+Cross',np.c_[M,T,C])
    diag('Attention+estado_por_Attention+Cross',np.c_[T,s*T,C])
    diag('Mean+estado_por_Mean+Cross',np.c_[M,s*M,C])
for name,D in [('Qwen',1536),('Llama',2048),('Gemma',2304)]:
    for m,p in [('Mean_fija',1),('Attention_fija',1),('Cross_fija',1),('Attention_beta',2),('Cross_beta',2),('Mean_densa',D),('Attention_densa',2*D),('Cross_densa_h8',16*D+16)]:
        row('complejidad','modelo variante d parametros_texto parametros_con_controles p_texto_por_dia bytes_fp32',name,m,D,p,p+6,p/365,4*p)
for f,rows in tables.items():pd.DataFrame(rows).to_csv(out/(f+'.csv'),index=False,float_format='%.10g')
