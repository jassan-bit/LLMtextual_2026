from .estimar import panel,save,out,cfg,np,pd,Path,sys,json,A,loss
from piloto import backtest
from scipy.stats import binomtest
pairs=[('M2-L','M2-Q'),('M0','M1'),('M1','M1-D'),('M1-D','M2-L'),('M1-D','M2-Q'),('M2-Q','M2-C'),('placebo7','M2-Q'),('M1','M2-Q'),('M0','M2-Q')]
def gain(x,y):return 100*(1-y.mean()/x.mean()) if x.mean()>0 else np.nan
def main(market):
    z=panel(market).iloc[253:]
    assert z.index.equals(pd.date_range('2025-01-01','2026-12-18'))
    y=z.y.values
    q=dict(np.load('privado_transicion/pronosticos_exploratorios.npz',allow_pickle=False))
    assert list(q)==list(cfg['modelos'])+['placebo7']
    d=pd.DataFrame(sum([json.loads(Path(f).read_text()) for f in ['privado.json','titulos26.json','privado_transicion/textos.json']],[]))
    date=pd.to_datetime(d.publish_date)+pd.Timedelta(days=1)
    share=d.media_name.eq('newsbtc.com').groupby(date).mean().reindex(z.index)
    np.testing.assert_allclose(np.log1p(date.value_counts().reindex(z.index,fill_value=0)),z.logn,rtol=0,atol=1e-12)
    spans=dict(total=np.ones(len(y),bool),desarrollo=z.index<'2026-09-01',transicion=z.index>='2026-09-01',
               anual2025=z.index.year==2025,enero_agosto_2026=(z.index.year==2026)&(z.index.month<=8))
    cuts={str(t):z.index.to_period('Q')==t for t in z.index.to_period('Q').unique()}
    cuts.update(NewsBTC_mayoria=share.values>.5,otras_fuentes=share.values<=.5,vacio=share.isna().values)
    rows=[];groups=[];comp=[]
    for j,p in enumerate(A):
        L={k:loss(y,v[:,j],p) for k,v in q.items()}
        for name,x in L.items():
            np.testing.assert_allclose(x,np.maximum(p*(y-q[name][:,j]),(p-1)*(y-q[name][:,j])),rtol=0,atol=1e-12)
        for tag,m in spans.items():
            n=int(m.sum())
            for name,v in q.items():
                t=v[m,j];r=y[m]
                h=(r<t).astype(int)
                k,uc,ind,cc,dq,ex=backtest(r,t,p)
                counts=np.bincount(2*h[:-1]+h[1:],minlength=4)
                if min(counts[:2].sum(),counts[2:].sum())==0:ind=cc=np.nan
                X=np.column_stack([np.ones(n-4),t[4:]]+[h[4-i:-i]-p for i in range(1,5)])
                if np.linalg.matrix_rank(X)<6:dq=np.nan
                rows.append(dict(periodo=tag,modelo=name,alfa=p,n=n,QL=L[name][m].mean(),excepciones=k,
                    cobertura=1-k/n,p_binomial=binomtest(k,n,p).pvalue,p_UC=uc,p_IND=ind,p_CC=cc,p_DQ=dq,
                    exceso=ex,n11=counts[-1],cruces_brutos=(v[m,1]>v[m,0]).sum(),cruces=(v[m,1]-v[m,0]>1e-8).sum()))
            for block in [14,7,28]:
                rng=np.random.default_rng(cfg['semilla'])
                ix=((rng.integers(n,size=(cfg['replicas'],(n+block-1)//block,1))+np.arange(block))%n).reshape(cfg['replicas'],-1)[:,:n]
                means={k:x[m][ix].mean(1) for k,x in L.items()}
                for base,cand in pairs:
                    ok=means[base]>0
                    delta=100*(1-means[cand][ok]/means[base][ok])
                    lo,hi=np.percentile(delta,[2.5,97.5])
                    comp.append(dict(periodo=tag,alfa=p,bloque=block,base=base,candidato=cand,n=n,
                        ganancia=gain(L[base][m],L[cand][m]),inferior=lo,superior=hi,replicas=ok.sum()))
        for tag,m in cuts.items():
            if m.sum():
                for name,x in L.items():
                    groups.append(dict(grupo=tag,alfa=p,modelo=name,n=m.sum(),QL=x[m].mean(),
                         ganancia_vs_L=gain(L['M2-L'][m],x[m])))
    save('metricas',rows);save('contrastes',comp);save('subgrupos',groups)
if __name__=='__main__':main(sys.argv[1])
