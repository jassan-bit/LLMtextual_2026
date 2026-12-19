import audit as a
from audit import np,pd,put,cen,sq,pdist,squareform,auc,has
from scipy.special import softmax
from scipy.stats import spearmanr
patterns={
'deterioro':r'weak\w*|panic|meltdown|downturn|collapse\w*|loses?|bleed\w*',
'recuperacion':r'recover\w*|bounce\w*|reclaim\w*',
'estabilidad':r'stable|stabili[sz]\w*|flat|sideways|steady|unchanged|range.bound',
'incertidumbre':r'uncertain\w*|unclear|doubt\w*|ambigu\w*',
'prospectivo':r'could|might|expect\w*|will|forecast\w*',
'realizado':r'was|were|yesterday|last week|has been|after',
'liquidacion':r'liquidat\w*',
'crisis_liquidez':r'liquidity (?:crunch|crisis|squeeze|shock)|freeze\w* withdrawals|halt\w* withdrawals',
'regulacion':r'regulat\w*|sec|lawsuit\w*|ban\w{0,3}|enforcement',
'venta_institucional':r'(?:etfs?|institutions?|funds?|miners?) .{0,35}(?:sold|sells?|dump\w*|offload\w*)',
'ataque':r'hack\w*|exploit\w*|breach\w*|cyberattack\w*',
'tecnologia':r'outage\w*|bugs?|vulnerabilit\w*|network failure|quantum',
'macro':r'fed|interest rates?|inflation|cpi|gdp|tariffs?|fomc'}
def semantics():
    V=np.linalg.svd(cen(a.Y[a.T]),full_matrices=False)[2][:64]
    P=a.Y@V.T
    items={'X':a.X,'Y':a.Y,'eje':a.z[:,None],'filtro':a.g[:,None],**{str(k):P[:,:k] for k in [1,2,4,8,16,32,64]}}
    r=a.ref[a.ref.isin(list('DUBA'))]
    assert len(r)==116 and a.d.seed_free[r.index].sum()==65
    for subset,h in [('principal',r),('sin_anclas',r[a.d.seed_free[r.index]])]:
        for task,group in [('direccion','DB'),('horizonte','AB')]:
            b=h.isin(list(group)).to_numpy()
            for k,F in items.items():
                f=F[h.index];D=pdist(f);c=pdist(b[:,None].astype(float))
                G=squareform(D);np.fill_diagonal(G,np.inf)
                ties=G==G.min(1)[:,None]
                mismatch=(((b[:,None]!=b)&ties).sum(1)/ties.sum(1)).mean()
                put('semantica','modelo muestra tarea representacion n positivos auc_orientada auc_dist discordancia_vecino empates_cruzados',a.name,subset,task,k,len(b),sum(b),auc(b,f[:,0]) if k in ['eje','filtro'] and task=='direccion' else None,auc(c,D),mismatch,np.mean(D[c==1]==0))
    rng=np.random.default_rng(719)
    for topic,pat in patterns.items():
        mask=has(a.d.s,pat).values
        valid=~a.T&a.d.seed_free.values
        pos=np.flatnonzero(valid&mask)
        neg=[]
        for (year,src),h in a.d.loc[pos].groupby(['year','media_name']):
            pool=np.flatnonzero(valid&~mask&(a.d.year==year)&(a.d.media_name==src))
            neg.extend(rng.choice(pool,len(h),False))
        j=np.r_[pos,np.array(neg,int)]
        for k,F in items.items():
            val=auc(pdist(mask[j,None].astype(float)),pdist(F[j])) if len(pos)>=2 else None
            put('marcadores','modelo tema representacion n_marcados n_control auc_dist',a.name,topic,k,len(pos),len(neg),val)
def pooling():
    d=a.d
    for year,h in d.groupby('year'):
        i=h.index; z=a.z[i];g=a.g[i];B=cen(a.Y[i])
        ix=h.groupby('date').indices
        def keep(v):return sum(len(j)*sq(v[j].mean(0)) for j in ix.values())/sq(v)
        kz=keep(cen(z));kg=keep(cen(g))
        put('etapas','modelo periodo n dias modalidad eje_sobre_Y entre_dias_Y entre_dias_z entre_dias_g eje_y_media_sobre_Y energia_filtro',a.name,year,len(h),len(ix),h.modal.sum(),sq(cen(z))/sq(B),keep(B),kz,kg,kz*sq(cen(z))/sq(B),sq(g)/sq(z))
        for mode,v in [('eje',z),('filtro',g)]:
            rows=[]
            for j in ix.values():
                q=v[j];u=abs(q).max()
                if u==0:continue
                weight=softmax(abs(q)/a.z[a.T].std())
                rows.append([u,q[np.argmax(abs(q))],q.mean(),q.max(),np.median(q),pd.Series(q).groupby(h.media_name.values[j]).mean().mean(),np.quantile(q,.9),q@weight])
            M=np.array(rows)
            for j,method in enumerate(['media','max','mediana','fuentes','p90','saliencia'],2):
                r=M[:,j]
                put('agregacion','modelo periodo modo metodo dias_activos dias_sin_senal razon_mediana fraccion_cero signo_opuesto rho_media',a.name,year,mode,method,len(M),len(ix)-len(M),np.median(abs(r)/M[:,0]),np.mean(r==0),np.mean(r*M[:,1]<0),spearmanr(r,M[:,2]).statistic)
    for label in ['D','B','U','A']:
        j=a.ref.index[a.ref==label];v=a.g[j];m=a.daily(d,a.z).loc[d.date[j]].values
        b=v!=0
        put('dilucion','modelo grupo n pasa_filtro menor_magnitud signo_opuesto',a.name,label,len(j),sum(b),sum(abs(m[b])<abs(v[b])),sum(m[b]*v[b]<0))
a.init()
for a.name,key in [('Llama','M2-LL'),('Gemma','M2-LG')]:
    a.prepare(key)
    pooling();a.save();semantics();a.save()
