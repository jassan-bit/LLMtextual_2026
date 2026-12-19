from estimar_as import *
sys.path.insert(0,str(out.parent/'incremental'))
from evaluar import backtest,resample
from m2_lq.auditar import checked
def data():
    x,old,y=read()
    key=json.loads((out/'ejecucion.json').read_text())['sha256']
    p=dict(np.load(checked(Path('BTC_ASX_717.npz').read_bytes(),key),allow_pickle=False))
    p.update({'SIM_'+k:v for k,v in old.items()})
    return x.iloc[253:],y,p
def run():
    assert __debug__
    x,y,p=data()
    metrics=[];stats=[];groups=[];delta=[]
    pairs=[]
    for k in models:
        pairs.extend([('asimetria','SIM_'+k,'AS_'+k),('asimetria_rho_comun','SIM_'+k,'FIJO_'+k)])
        if k!='M2-L':
            pairs.extend([('incremento','AS_M2-L','AS_'+k),('incremento_rho_comun','AS_M2-L','BASE_'+k)])
    subsets={'2025':x.index.year==2025,'2026':x.index.year==2026,'tras_subida':x.lag.values>0,'tras_caida':x.lag.values<0}
    for j,a in enumerate(A):
        L={k:loss(y,v[:,j],a) for k,v in p.items()}
        for k,v in p.items():
            r=v[:,j];hit=(y<r).astype(int)
            exc,uc,ind,cc,dq,ex=backtest(y,r,a)
            assert len(set(hit[:-1]))==2
            metrics.append(dict(modelo=k,alfa=a,n=len(y),QL=L[k].mean(),excepciones=exc,cobertura=1-exc/len(y),
                p_UC=uc,p_IND=ind,p_CC=cc,p_DQ=dq,exceso_medio=ex,cruces=int((v[:,1]>v[:,0]+1e-8).sum()),
                pares_1=hit[1:]@hit[:-1],pares_2=hit[2:]@hit[:-2]))
            if k.startswith(('AS_','SIM_')):
                for tag,m in subsets.items():
                    groups.append(dict(modelo=k,alfa=a,grupo=tag,n=m.sum(),excepciones=hit[m].sum(),QL=L[k][m].mean()))
        for b in [14,7,28]:
            W=resample(len(y),b)
            assert W.shape==(5000,717) and (W.sum(axis=1)==717).all()
            sims={k:W@v for k,v in L.items()}
            for tag,base,cand in pairs:
                g=100*(1-L[cand].mean()/L[base].mean())
                lo,hi=np.percentile(100*(1-sims[cand]/sims[base]),[2.5,97.5])
                stats.append(dict(prueba=tag,alfa=a,bloque=b,base=base,candidato=cand,ganancia=g,inferior=lo,superior=hi))
            for k in list(models)[1:]:
                def diff(v):
                    return (v['AS_M2-L']-v['AS_'+k])-(v['SIM_M2-L']-v['SIM_'+k])
                lo,hi=np.percentile(diff(sims)/len(y),[2.5,97.5])
                delta.append(dict(modelo=k,alfa=a,bloque=b,cambio_aporte_QL=diff(L).mean(),inferior=lo,superior=hi))
    for name,rows in [('metricas',metrics),('contrastes',stats),('subgrupos',groups),('interaccion',delta)]:save(name,rows)
if __name__=='__main__':run()
