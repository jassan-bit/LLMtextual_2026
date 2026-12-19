"""Piloto de horizonte. Ejecutar desde M2. Solo se guardan agregados."""
from presion_validacion.muestra import cohort, np, pd, Path, hashlib
from presion.piloto import scores, vectors, unit, TfidfVectorizer
from sklearn.metrics import roc_auc_score, balanced_accuracy_score
out=Path('horizonte')
def write(name, rows):
    pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.9g')

def project(d):
    H=scores(d)
    dates,i,j,X=vectors()
    tr=d.train.values
    Z=np.column_stack([np.ones(len(d)),(H-H[tr].mean(0))/H[tr].std(0)])
    v=TfidfVectorizer(token_pattern=r'(?u)\b\w+\b').fit(d.title[tr])
    rows=[]
    for key,Y in [('Q',X),('T',v.transform(d.title).toarray())]:
        Y=unit(Y-Z@np.linalg.lstsq(Z[tr],Y[tr],rcond=None)[0])
        def centroid(mask):
            groups=[tr&(j==src)&mask for src in (1,2)]
            assert min(g.sum() for g in groups)>0
            return np.mean([Y[g].mean(0) for g in groups],axis=0)
        a,b=[centroid(d[c].values) for c in ('modal','past')]
        w=unit(a-b)
        threshold=(a+b)@w/2
        d[key+'h']=Y@w-threshold
        direction=unit(centroid(d.seed.values==1)-centroid(d.seed.values==-1))
        np.testing.assert_allclose(Y@direction,d[key],atol=1e-10)
        rows.append(dict(metodo=key,coseno=w@direction,umbral=threshold,
                         n_modal=(tr&(j!=0)&d.modal).sum(),n_past=(tr&(j!=0)&d.past).sum()))
    write('ejes',rows)
    d['modalh']=d.modal.astype(float)-.5
    assert np.isfinite(d[['Qh','Th']]).all().all()

def compare(h):
    rows=[];boot=[];joint=[]
    g=h[h.c.isin(list('ABDU'))].copy()
    assert len(g[g.main])==116
    for label,s in [('principal',g[g.main]),('complemento',g[~g.main])]:
        cuts=[('total',s),*s.groupby('year'),*s.groupby('media_name'),
              ('baja',s[s.down]),('alza',s[~s.down]),('sin_modal',s[~s.modal]),
              ('sin_marcadores',s[~s.modal&~s.past])]
        for tag,b in cuts:
            if not len(b):continue
            y=b.future.values
            pred={}
            for method in ['modal','Q','T']:
                z=b[method+'h'].values
                p=pred[method]=z>0
                tp,fp,fn,tn=[int(x.sum()) for x in (p&y,p&~y,~p&y,~p&~y)]
                div=lambda x,n:x/n if n else np.nan
                rec=div(tp,tp+fn);spec=div(tn,tn+fp)
                ba=(rec+spec)/2
                if np.isfinite(ba):assert abs(ba-balanced_accuracy_score(y,p))<1e-10
                rows.append(dict(muestra=label,grupo=tag,metodo=method,n=len(b),VP=tp,FP=fp,FN=fn,VN=tn,
                                 sensibilidad=rec,precision=div(tp,tp+fp),especificidad=spec,
                                 F1=div(2*tp,2*tp+fp+fn),BA=ba,
                                 AUC=roc_auc_score(y,z) if len(set(y))==2 else np.nan))
                if tag=='total':
                    q=b.Q.values>0
                    assert (b.Q!=0).all()
                    for code in 'BD AU'.replace(' ',''):
                        mask=b.c.values==code
                        joint.append(dict(muestra=label,horizonte=method,real=code,n=mask.sum(),
                            **{c:int((mask&(p==(c in 'AB'))&(q==(c in 'BD'))).sum()) for c in 'BDAU'}))
            if tag=='total':
                dates,k=np.unique(b.date,return_inverse=True)
                W=np.random.default_rng(221226).multinomial(len(dates),np.ones(len(dates))/len(dates),5000)[:,k]
                W=W[(W@y>0)&(W@(~y)>0)]
                for ref in ('modal','T'):
                    delta=(pred['Q']==y).astype(int)-(pred[ref]==y).astype(int)
                    vals=sum((W@(delta*m))/(W@m) for m in (y,~y))/2
                    l,r=np.quantile(vals,[.025,.975])
                    boot.append(dict(muestra=label,referencia=ref,dias=len(dates),replicas=len(vals),
                        delta_BA=(delta[y].mean()+delta[~y].mean())/2,p025=l,p975=r))
    write('metricas',rows);write('conjunta',joint);write('contrastes',boot)
    write('ambiguos',[dict(clase=c,n=len(b),asignados_futuro=(b.Qh>0).sum()) for c,b in h[h.main&~h.c.isin(list('ABDU'))].groupby('c')])

def daily(d):
    b=d[~d.train].copy()
    b['f']=b.Qh>0
    b['prospectiva']=b.Q*b.f
    b['realizada']=b.Q*(~b.f)
    x=b.groupby('date')[['prospectiva','realizada','Q','f']].mean()
    np.testing.assert_allclose(x.prospectiva+x.realizada,x.Q,atol=1e-12,rtol=0)
    assert len(x)==606 and len(b)==7831
    rows=[]
    for year,g in [('total',b),*b.groupby('year')]:
        t=x.loc[g.date.unique()]
        rows.append(dict(periodo=year,n=len(g),futuros=g.f.sum(),dias=len(t),ambos=t.f.between(0,1,inclusive='neither').sum(),
             solo_futuro=(t.f==1).sum(),solo_realizado=(t.f==0).sum(),corr_diaria=t.prospectiva.corr(t.realizada),
             corr_ejes=g.Q.corr(g.Qh),sd_prospectiva=t.prospectiva.std(),sd_realizada=t.realizada.std()))
    write('soporte',rows)
    return x

def run():
    d,k,m=cohort()
    project(d)
    daily(d)
    path=Path('lectura_temporal_btc.txt')
    if not path.exists():return
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='6c9fa34eb3d59e66390bb12b7412cb399a0beb00ea023735e4e62e53ca28f93d'
    h=d.loc[k].copy()
    h['main']=m
    h['c']=list(''.join(path.read_text().split()))
    h['future']=h.c.isin(['A','B'])
    h['down']=h.c.isin(['B','D'])
    compare(h)
if __name__=='__main__':run()
