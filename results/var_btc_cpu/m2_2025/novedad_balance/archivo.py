from novedad.piloto import inputs,cor,r2,residual,np,pd,Path,check
from scipy.special import comb
from scipy.stats import spearmanr
from itertools import combinations,product
out=Path('novedad_balance')
def save(name,r,cols):
    pd.DataFrame(r,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.11g')
def expected(A,s,k):
    # Estadístico de orden. En caso de empate, la masa combinada queda en el mismo valor.
    if s is None:
        n=A.shape[1]
        return 1-np.sort(A,axis=1)@(comb(np.arange(n),k-1)/comb(n,k))
    order=A.argsort(axis=1)
    values=np.take_along_axis(A,order,axis=1)
    y=(s[order]==2).cumsum(axis=1);n=np.arange(1,A.shape[1]+1)-y
    check(min(n[0,-1],y[0,-1])>=k)
    F=(comb(n,k)/comb(n[0,-1],k))*(comb(y,k)/comb(y[0,-1],k))
    return 1-(values*np.diff(F,axis=1,prepend=0)).sum(1)
def test():
    rng=np.random.default_rng(88)
    for n,m,k in [(5,4,2),(6,7,5),(10,10,9)]:
        s=np.repeat([1,2],[n,m])
        A=rng.uniform(-1,1,(5,n+m)).round(1)
        for strat in [False,True]:
            pool=[a+b for a,b in product(combinations(range(n),k),combinations(range(n,n+m),k))] if strat else list(combinations(range(n+m),k))
            np.testing.assert_allclose(expected(A,s if strat else None,k),1-A[:,pool].max(2).mean(1,dtype=np.longdouble),atol=1e-12,rtol=0)
def compute():
    test()
    d,day,j,T,Q,L,vd=inputs()
    R=Q['iniciales'];lst=[]
    for t in np.unique(day[day>=30]):
        a,b,c=day.searchsorted([t-30,t,t+1])
        check(day[b-1]<t and day[a]>=t-30)
        s=j[a:b];ok=s!=0
        g={'date':pd.Timestamp('2024-04-23')+pd.Timedelta(days=int(t)),'src':j[b:c],'archivo':b-a,'histN':(s==1).sum(),'histY':(s==2).sum()}
        for lab,A in [('Q',R[b:c]@R[a:b].T),('T',(L[b:c]@L[a:b].T).toarray())]:
            B=A[:,ok]
            g[lab+'base']=1-A.max(1)
            g[lab+'diez']=expected(A,None,10)
            g[lab+'dos']=expected(B,None,10)
            for k in [5,9]:g[lab+str(k)]=expected(B,s[ok],k)
            check((g[lab+'5']+1e-10>=g[lab+'9']).all() and (g[lab+'9']+1e-10>=g[lab+'base']).all())
        lst.append(pd.DataFrame(g))
    return pd.concat(lst,ignore_index=True),vd
def evaluate(f,vd):
    a=f.groupby('date').mean()
    check(len(a)==827 and len(a.loc['2025':])==606)
    a['n']=f.groupby('date').size()
    a['D']=vd.D
    shares=pd.crosstab(f.date,f.src,normalize='index')
    rows=[];rob=[];support=[]
    for yr,B in [('2024',a.loc['2024']),('2025',a.loc['2025']),('2026',a.loc['2026']),('total',a.loc['2025':])]:
        support.append([yr,len(B),B.n.sum(),B.histN.min(),B.histY.min(),B.archivo.min(),B.archivo.max()])
        if yr=='2024':continue
        S=shares.loc[B.index,[0,1]].values;H=np.log1p(B[['n','archivo']].values);C=np.c_[S,H]
        for tag in ['base','diez','dos','5','9']:
            q=B['Q'+tag].values;t=B['T'+tag].values
            rows.append([yr,tag,len(q),q.mean(),t.mean(),r2(q,S),r2(t,S),cor(q,H[:,1]),cor(t,H[:,1]),cor(q,H[:,0]),cor(q,t),spearmanr(q,t).statistic,cor(q,B.D),cor(residual(q,C),residual(t,C)),1-r2(q,np.c_[C,t,B.D])])
            for s in [0,1,2]:
                K=B.index[shares.loc[B.index,s].between(0,1,inclusive='neither')]
                if not len(K):continue
                other=f[f.src!=s].groupby('date')[['Q'+tag,'T'+tag]].mean().loc[K]
                for lab in ['Q','T']:
                    x=B.loc[K,lab+tag];y=other[lab+tag]
                    rob.append([yr,tag,lab,s,len(K),cor(x,y),2*np.cov(x,y,ddof=0)[0,1]/(x.var(ddof=0)+y.var(ddof=0)+(x.mean()-y.mean())**2),abs(x-y).mean()])
    save('senal',rows,'periodo archivo dias Q T R2_medios_Q R2_medios_T corr_arch_Q corr_arch_T corr_n_Q pearson spearman corr_Q_D parcial var_residual_Q')
    save('retiros',rob,'periodo archivo metodo medio dias correlacion lin cambio_abs')
    save('soporte',support,'periodo dias titulares min_N min_Y min_total max_total')
    pd.testing.assert_index_equal(a.loc['2025':].index,vd.index[vd.n>0],check_names=False)
    np.testing.assert_allclose(a.loc['2025':,['Qbase','Tbase']].mean(),[.4453349736,.703774957],atol=1e-9,rtol=0)
if __name__=='__main__':evaluate(*compute())
