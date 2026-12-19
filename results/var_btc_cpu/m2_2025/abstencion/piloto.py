"""Abstención temporal sobre proyecciones congeladas. Solo tablas agregadas."""
from horizonte.piloto import cohort,project,np,pd,Path,hashlib
from scipy.stats import hypergeom
from unittest.mock import patch
out=Path('abstencion')
def save(name,rows):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
def div(n,d):
    return n/d if d else np.nan
def counts(y,p):
    tp,fp,fn,tn,ap,an=[int(x.sum()) for x in (y&(p==1),~y&(p==1),y&(p==-1),~y&(p==-1),y&(p==0),~y&(p==0))]
    n=len(y)
    assert tp+fp+fn+tn+ap+an==n
    return dict(n=n,VP=tp,FP=fp,FN_decididos=fn,VN=tn,abs_futuro=ap,abs_vigente=an,
                cobertura=1-(ap+an)/n,precision=div(tp,tp+fp),sensibilidad=div(tp,tp+fn+ap),
                omitidas=fn+ap,exactitud_selectiva=div(tp+tn,n-ap-an),exactitud_total=(tp+tn)/n)
def paired(g):
    dates,k=np.unique(g.date,return_inverse=True)
    w=np.random.default_rng(1812).multinomial(len(dates),np.ones(len(dates))/len(dates),5000)[:,k]
    y=g.future.values
    def pp(a):
        n=w@a
        return np.divide(w@(a&y),n,out=np.full(len(w),np.nan),where=n>0)
    q=g.Qh.values>0
    rows=[]
    for name in rules:
        if name in ('Q0','modal'):continue
        p=g[name].values==1
        assert not (p&~q).any()
        diff=pp(p)-pp(q)
        l,u=np.nanquantile(diff,[.025,.975])
        rows.append(dict(regla=name,replicas=np.isfinite(diff).sum(),delta_precision=y[p].mean()-y[q].mean(),
            p025=l,p975=u,FP_azar=p.sum()*(~y[q]).mean(),
            prob_cola_azar=hypergeom.cdf((p&~y).sum(),q.sum(),(q&~y).sum(),p.sum())))
    save('contrastes',rows)
rules=['Q0','modal','Q25','Q10','Q40','Q_T','Q_modal']
def run():
    assert hashlib.sha256(Path('horizonte/piloto.py').read_bytes()).hexdigest()=='415b88b1e83f5d711dce13f3ad74cd2fcb150ef9a99dabf6d27fb66d5ad8593f'
    d,k,m=cohort()
    # Inhibir la escritura de la tabla del estudio original.
    with patch('horizonte.piloto.write'):
        project(d)
    assert d.train.sum()==2077
    d['Q0']=np.where(d.Qh>0,1,-1)
    d['modal']=np.where(d.modalh>0,1,-1)
    d['Q_T']=np.where((d.Qh>0)==(d.Th>0),d.Q0,0)
    d['Q_modal']=np.where(d.Q0==d.modal,d.Q0,0)
    cuts=[]
    for a in [10,25,40]:
        cut=np.percentile(d.Qh[d.train].abs(),a)
        d['Q'+str(a)]=np.where(d.Qh.abs()>cut,d.Q0,0)
        cuts.append(dict(percentil=a,umbral=cut))
    save('bandas',cuts)
    active=d[~d.train]
    rows=[]
    for name in rules:
        for year,g in [('total',active),*active.groupby('year')]:
            p=g[name]
            t=pd.DataFrame({str(j):g.Q*(p==j) for j in [-1,0,1]}).groupby(g.date).mean()
            np.testing.assert_allclose(t.sum(axis=1),g.groupby('date').Q.mean(),rtol=0,atol=1e-12)
            x=pd.crosstab(g.date,p).reindex(columns=[-1,0,1],fill_value=0)
            rows.append(dict(regla=name,periodo=year,n=len(g),futuro=(p==1).sum(),vigente=(p==-1).sum(),
                abstenciones=(p==0).sum(),cobertura=(p!=0).mean(),dias=len(x),
                dias_ambos=((x[1]>0)&(x[-1]>0)).sum(),dias_sin_decision=((x[1]+x[-1])==0).sum()))
    save('diario',rows)
    f=Path('lectura_temporal_btc.txt')
    if not f.exists():return
    assert hashlib.sha256(f.read_bytes()).hexdigest()=='6c9fa34eb3d59e66390bb12b7412cb399a0beb00ea023735e4e62e53ca28f93d'
    h=d.loc[k].copy()
    h['c']=list(''.join(f.read_text().split()))
    h['future']=h.c.isin(['A','B'])
    h['down']=h.c.isin(['B','D'])
    metrics=[];other=[];joint=[]
    for part,b in [('principal',h[m]),('complemento',h[~m])]:
        g=b[b.c.isin(list('ABDU'))]
        if part=='principal':
            assert len(g)==116
            paired(g)
        for name in rules:
            for tag,s in [('total',g),*g.groupby('year'),*g.groupby('media_name'),('baja',g[g.down]),('alza',g[~g.down])]:
                metrics.append(dict(muestra=part,grupo=tag,regla=name,**counts(s.future,s[name])))
            for tag,s in b[b.c.isin(['M','X'])].groupby('c'):
                other.append(dict(muestra=part,clase=tag,regla=name,n=len(s),abs_n=(s[name]==0).sum(),futuro=(s[name]==1).sum()))
            alert=(g[name]==1)&(g.Q>0)
            pos=g.c=='B'
            joint.append(dict(muestra=part,regla=name,bajas_futuras=pos.sum(),alertas=alert.sum(),VP=(pos&alert).sum(),
                FP=(~pos&alert).sum(),precision=div((pos&alert).sum(),alert.sum()),sensibilidad=(pos&alert).sum()/pos.sum()))
    save('metricas',metrics);save('ambiguos',other);save('conjunta',joint)
    a=pd.DataFrame(metrics).query("muestra=='principal' and grupo=='total'").set_index('regla')
    assert tuple(a.loc['Q0',['VP','FP']])==(31,30) and tuple(a.loc['modal',['VP','FP']])==(22,9)
if __name__=='__main__':run()
