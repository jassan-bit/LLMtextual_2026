"""Rangos, recuentos temporales, concordancia original y error exacto al reducir volumen."""
from .evaluar import cohort,pd,np,Path,out,scores,save
from scipy.stats import rankdata
def run():
    d,k,m=cohort()
    scores(d)
    a=pd.read_csv(out/'auc.csv')
    r=pd.read_csv(out/'newsbtc.csv')
    old=pd.read_csv('presion/retiros.csv')
    h=d.loc[k].copy()
    h['c']=list(''.join(Path('lectura_temporal_btc.txt').read_text().split()))
    h['dir']=h.c.isin(['D','B'])
    h['future']=h.c.isin(['A','B'])
    g=h[m & h.c.isin(['A','B','D','U'])].copy()
    for key,sub in [('total',g),('sin_anclas',g[g.seed_free]),('sin_listas',g[g.seed_free&g.alt_free]),('futuro',g[g.future]),('vigente',g[~g.future])]:
        row=a[(a.muestra=='principal')&(a.grupo==key)].iloc[0]
        n=sub.dir.sum();v=len(sub)-n
        for col in ['Q','T']:
            val=(rankdata(sub[col])[sub.dir].sum()-n*(n+1)/2)/(n*v)
            np.testing.assert_allclose(val,row[col],atol=1e-9,rtol=0)
    rows=[]
    for col in ['Q','T']:
        for tag,yr in [('2025',[2025]),('2026',[2026]),('total',[2025,2026])]:
            b=d[d.year.isin(yr)]
            days=b.groupby('date')[col].agg(['size','mean','var'])
            keep=b[b.media_name!='newsbtc.com'].groupby('date')[col].agg(['size','mean'])
            w=days.join(keep,rsuffix='_k').dropna()
            w=w[w['size']>w.size_k]
            mse=(w['mean']-w.mean_k)**2
            rand=(1/w.size_k-1/w['size'])*w['var']
            val=1-mse.mean()/(w['mean'].var(ddof=0)+w.mean_k.var(ddof=0)+(w['mean'].mean()-w.mean_k.mean())**2)
            rr=r[(r.periodo==tag)&(r.metodo==col)].iloc[0]
            prev=old[(old.periodo==('aplicacion' if tag=='total' else tag))&(old.medio=='newsbtc.com')&(old.metodo==col)].iloc[0]
            np.testing.assert_allclose([rr.lin_retiro,prev.lin],[val,val],rtol=0,atol=1e-9)
            rows.append([tag,col,len(w),mse.mean(),rand.mean(),mse.mean()/rand.mean()])
    save('volumen',rows,'periodo metodo dias ECM_retiro ECM_azar_exacto razon')
if __name__=='__main__':run()
