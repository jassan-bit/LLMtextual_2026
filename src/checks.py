"""Reproducible diagnostics and paired planning for S. No model predictions."""
from .common import *
from .evaluation import demo,holm
from scipy import stats as st

def power_s():
    # Same strata across the five signals in a family, perfect within-family dependence.
    # Discordance probabilities conditional on stratum are equal. Null variance plug-in.
    rng=np.random.default_rng(SEED)
    rows=[]
    for q in (.1,.2,.4):
        for delta in (.01,.02,.03,.05):
            zcrit=st.norm.ppf(1-.05/6)
            n=4*int(np.ceil(((zcrit*np.sqrt(q)+st.norm.ppf(.8)*np.sqrt(q-delta**2))/delta)**2/3))
            for size in sorted({40,86,n,int(np.ceil(n*1.05))}):
                total=np.zeros(10000); var=total.copy()
                for m in [size//4,size-size//4]:
                    x,y,_=rng.multinomial(m,[(q+delta)/2,(q-delta)/2,1-q],size=10000).T
                    total+=(x-y)/(2*m)
                    var+=(x+y)/(4*m*m)
                ok=abs(total)>zcrit*np.sqrt(var)
                rows.append(dict(delta=delta,q=q,approx=n,n=size,mean_delta=total.mean(),power=ok.mean(),
                        mc_se=np.sqrt(ok.mean()*(1-ok.mean())/len(ok))))
    save(rows,STA/'planning_S.csv')
def run():
    print(demo())
    power_s()
    f=read(TAB/'documents.csv')
    save([dict(flag=col,count=f[col].sum(),n=len(f)) for col in f.columns[17:]],TAB/'qc.csv')
    d=read(TAB/'days.csv')
    d['gap']=d.versions.eq(0)
    g=pd.to_datetime(d.fecha_objetivo_utc).diff().dt.days.ne(1)|d.gap.ne(d.gap.shift())
    runs=d.groupby(g.cumsum().rename('i')).agg(start=('fecha_objetivo_utc','min'),end=('fecha_objetivo_utc','max'),length=('gap','size'),empty=('gap','min'))
    save(runs[runs['empty']].sort_values('length',ascending=False).head(12),TAB/'gaps.csv')
    ar=read(TAB/'archive.csv')
    rows=[]
    for k in DIM:
        for val,fr in ar.groupby(k):
            rows.append(dict(signal=k,grade=val,**stats(fr.length)))
    save(rows,STA/'length_grade.csv')
    bymodel=read(TAB/'token_counts.csv')
    summaries=read(TAB/'token_summary.csv').set_index('id')
    info=read(PRO/'tokenizers.csv')
    summary=[]
    for r in info.itertuples():
        if r.id in set(bymodel.id):
            got=bymodel.loc[bymodel.id.eq(r.id),'tokens']
            summary.append(dict(id=r.id,status='native',**stats(got),over=int((got>r.entrada_con_reserva).sum()),
                reserve=r.contexto-r.entrada_con_reserva,capacity=r.entrada_con_reserva,bytes16=2*r.parametros,
                baseline_TFLOP=2*r.parametros*got.sum()/1e12))
        else:
            for kind in ['min','median','max']:
                v=bymodel.groupby('version').tokens.agg(kind)
                summary.append(dict(id=r.id,status='proxy_'+kind,**stats(v),over=int((v>r.entrada_con_reserva).sum()),
                 reserve=1024,capacity=r.entrada_con_reserva,bytes16=2*r.parametros,baseline_TFLOP=2*r.parametros*v.sum()/1e12))
    save(summary,TAB/'budget.csv')
    # Validate every sentence and contiguous pair against ranges of the common segmentation.
    for r in read(TAB/'segments.csv').itertuples():
        spans=[tuple(map(int,x.split('-'))) for x in r.rangos.split()]
        assert {i for start,end in spans for i in range(start,end+1)}==set(range(1,r.oraciones+1))
        assert {i for start,end in spans for i in range(start,end)}==set(range(1,r.oraciones))
    for r in read(PRO/'split_manifest.csv').itertuples():
        assert digest(SPL/(r.stage+'.csv'))==r.sha256
    assert not len(read(DIA/'review_crossing.csv'))
    print('verified all ranges, pairs, hashes and structural screening')
if __name__=='__main__':run()

