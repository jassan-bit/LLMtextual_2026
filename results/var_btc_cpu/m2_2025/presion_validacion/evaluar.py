"""Lectura temporal y dependencia de un medio. Sin resultados de mercado."""
from .muestra import cohort,np,pd,Path,hashlib,out
from presion.piloto import scores,auc
def save(name,rows,cols):
    pd.DataFrame(rows,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
def lin(x,y):
    a=x-x.mean(axis=-1,keepdims=True);b=y-y.mean(axis=-1,keepdims=True)
    return 2*(a*b).mean(-1)/(np.mean(a*a,-1)+np.mean(b*b,-1)+(np.mean(x,-1)-np.mean(y,-1))**2)
def label(d,ids,m):
    path=Path('lectura_temporal_btc.txt')
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='6c9fa34eb3d59e66390bb12b7412cb399a0beb00ea023735e4e62e53ca28f93d'
    h=d.loc[ids].copy()
    h['code']=list(''.join(path.read_text().split()))
    h['label']=h.code.map(dict(A=-1,B=1,D=1,U=-1,M=0,X=0))
    assert h.label.notna().all()
    h['fut']=h.code.isin(['A','B'])
    rows=[];counts=[];flags=[]
    for part,p in [('principal',h[m]),('complemento',h[~m])]:
        counts.append([part,len(p),*[(p.code==x).sum() for x in 'DU BAMX'.replace(' ','')]])
        g=p[p.label!=0]
        for flag in ['modal','past']:
            goal=g.fut if flag=='modal' else ~g.fut
            pred=g[flag]
            flags.append([part,flag,len(g),(goal&pred).sum(),(~goal&pred).sum(),(goal&~pred).sum(),(~goal&~pred).sum()])
        for name,b in [('total',g),('vigente',g[~g.fut]),('futuro',g[g.fut]),('sin_anclas',g[g.seed_free]),('sin_listas',g[g.seed_free&g.alt_free]),('futuro_sin_anclas',g[g.fut&g.seed_free]),('sin_NewsBTC',g[g.media_name!='newsbtc.com']),*list(g.groupby('year')),*list(g.groupby('media_name'))]:
            rows.append([part,name,*auc(b)])
    save('lectura',counts,'muestra n baja_actual alza_actual baja_futura alza_futura mixto incierto')
    save('horizonte',flags,'muestra filtro n VP FP FN VN')
    save('auc',rows,'muestra grupo bajistas alcistas dias Q T diferencia p025 p975')
def editorial(d):
    sims=[];coverage=[]
    for period,yr in [('2025',[2025]),('2026',[2026]),('total',[2025,2026])]:
        b=d[d.year.isin(yr)].copy()
        b['N']=b.media_name=='newsbtc.com'
        days=b.groupby('date').N.agg(['size','sum'])
        dates=days.index[days['sum'].between(1,days['size']-1)]
        coverage.append([period,len(b),b.N.sum(),len(days),len(dates),(days['sum']==days['size']).sum(),(days['sum']==0).sum(),(days.loc[dates,'sum']/days.loc[dates,'size']).mean()])
        groups=[g for _,g in b[b.date.isin(dates)].groupby('date')]
        rng=np.random.default_rng(191226)
        draws=[rng.random((2000,len(g))).argsort(axis=1)[:,:int((~g.N).sum())] for g in groups]
        for method in ['Q','T']:
            a=np.array([g[method].mean() for g in groups])
            r=np.array([g.loc[~g.N,method].mean() for g in groups])
            n=np.array([g.loc[g.N,method].mean() for g in groups])
            bal=np.array([g.groupby('media_name')[method].mean().mean() for g in groups])
            balother=np.array([g[~g.N].groupby('media_name')[method].mean().mean() for g in groups])
            alt=np.column_stack([g[method].values[k].mean(1) for g,k in zip(groups,draws)])
            dist=lin(a,alt)
            sims.append([period,method,len(groups),lin(a,r),np.corrcoef(a,r)[0,1],lin(n,r),np.corrcoef(n,r)[0,1],lin(bal,balother),lin(a,bal),*np.quantile(dist,[.025,.5,.975]),(dist<=lin(a,r)).sum(),abs(a-r).mean(),np.mean(abs(a-alt))])
    save('soporte',coverage,'periodo titulares NewsBTC dias compartidos exclusivos_N sin_N cuota_media_compartidos')
    save('newsbtc',sims,'periodo metodo dias lin_retiro pearson_retiro lin_sin_solapar r_sin_solapar lin_equilibrado lin_base_vs_equilibrada p025 mediana p975 sorteos_menores cambio_abs cambio_aleatorio')
def main():
    d,ids,m=cohort()
    scores(d)
    if Path('lectura_temporal_btc.txt').exists():label(d,ids,m)
    editorial(d)
if __name__=='__main__':main()
