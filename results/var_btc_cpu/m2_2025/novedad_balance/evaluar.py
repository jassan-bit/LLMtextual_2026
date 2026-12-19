"""Réplica mensual con el motor conjunto original. No se guardan series individuales."""
import sys,re,json
from .archivo import compute,save,pd,np,Path,check,out
from conjunto import panel,fit,loss,backtest,grid,gain,ci,digest
def run(market,lexicon):
    check(__debug__ and digest('conjunto/conjunto.py')=='988cf771867737561ee3ede97c3ca5b691dede0933e24c314e357e23b64fc620')
    check(digest(lexicon)=='98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880')
    check(digest('privado_panel26.csv')=='cec50c51c5c430b4ae8b7c135c5cfbb3d2001bcb9e802120cb340230ca215693')
    cols=['y','lag','logn','n']
    z=pd.concat([panel(market)[cols],pd.read_csv('privado_panel26.csv',index_col=0,parse_dates=True,float_precision='round_trip')[cols]])
    check(z.index.equals(pd.date_range('2024-04-23','2026-08-31')) and np.array_equal(z.y.values[:-1],z.lag.values[1:]))
    f,vd=compute()
    words=set(pd.read_csv(lexicon).term)
    def density(t):
        w=re.findall('[a-z]+',t.lower())
        return 1000*sum(k in words for k in w)/len(w)
    docs=pd.DataFrame(json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text()))
    dt=pd.to_datetime(docs.publish_date)+pd.Timedelta('1d')
    z['D']=docs.title.map(density).groupby(dt).mean().reindex(z.index,fill_value=0.)
    np.testing.assert_allclose(z.D.iloc[253:],vd.D,atol=1e-10,rtol=0)
    z['uno']=1.
    for name in ['T','Q']:
        a=f.groupby('date')[name+'5'].mean()
        z[name]=(a-a.loc['2024'].mean()).reindex(z.index,fill_value=0.)
    base=['logn','D']
    specs={'M0':['uno'],'M1':['logn'],'M1-D':base,'M2-T':base+['T'],'M2-Q':base+['Q'],'M2-QT':base+['T','Q']}
    preds={key:np.full((861,2),np.nan) for key in specs}
    logs=[];error=0.
    for month in pd.period_range('2025-01','2026-08',freq='M'):
        ix=np.flatnonzero(z.index.to_period('M')==month);n=ix[0];end=ix[-1]+1
        y=z.y.values[:n];lag=z.lag.values[:end]
        for name,cols in specs.items():
            X=z[cols].values[:end]
            opts=[(fit(y,lag,X,r),r) for r in grid if r<=.95]
            (val,q,b,scale),rho=min(opts,key=lambda v:(v[0][0],v[1]))
            state=np.quantile(y,[.05,.01])
            check(np.max(q[:,1]-q[:,0])<1e-8)
            Z=np.clip(X/scale,-1,1)
            for i in range(end):
                state=rho*state+b[0]+abs(lag[i])*b[1]+Z[i]@b[2:]
                error=max(error,float(np.max(abs(state-q[i]))))
            preds[name][ix]=q[ix]
            logs.append([str(month),name,n,rho,val,int((abs(X[ix])>scale).any(axis=1).sum())])
        print(month,flush=True)
    check(error<1e-8)
    ref=pd.read_csv('privado_vd608.csv',float_precision='round_trip')[['q05','q01']].values
    gap=abs(preds['M1-D'][253:]-ref).max()
    check(gap<1e-8)
    z=z.iloc[253:]
    met=[];compar=[];quarter=[]
    for lab,I in [('total',np.ones(608,bool)),('2025',z.index.year==2025),('2026',z.index.year==2026)]:
        for j,p in enumerate([.05,.01]):
            L={}
            for key,P in preds.items():
                pairs=P[253:][I];q=pairs[:,j];y=z.y.values[I]
                check(np.isfinite(q).all())
                L[key]=loss(y,q,p)
                met.append([lab,key,p,len(y),L[key].mean(),*backtest(y,q,p),int((pairs[:,1]>pairs[:,0]+1e-8).sum())])
            for a,b in [('M0','M1'),('M1','M1-D'),('M1-D','M2-T'),('M1-D','M2-Q'),('M2-T','M2-Q'),('M2-T','M2-QT'),('M1-D','M2-QT')]:
                for block in [7,14,28]:
                    compar.append([lab,a,b,p,block,gain(L[a],L[b]),*ci(L[a],L[b],block)])
            if lab=='total':
                for period in z.index.to_period('Q').unique():
                    K=z.index.to_period('Q')==period
                    quarter.append([str(period),p,K.sum(),gain(L['M2-T'][K],L['M2-QT'][K])])
    save('ajustes',logs,'mes modelo n rho objetivo dias_recortados')
    save('metricas',met,'periodo modelo alfa dias QL excepciones p_UC p_IND p_CC p_DQ exceso cruces')
    save('contrastes',compar,'periodo control candidato alfa bloque mejora_pct inferior superior')
    save('trimestres',quarter,'periodo alfa n mejora_QT_vs_T')
    save('verificacion',[[len(logs),error,gap]],'ajustes max_error_recursion max_error_VD')
if __name__=='__main__':run(*sys.argv[1:])
