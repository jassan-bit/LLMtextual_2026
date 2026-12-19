from .muestra import draw,out,Path,np,pd,hashlib
from abstencion.piloto import counts,project,patch,div
from sklearn.metrics import confusion_matrix
def save(f,r):
    pd.DataFrame(r).to_csv(out/(f+'.csv'),index=False,float_format='%.8g')
def run():
    for f,key in [('abstencion/piloto.py','32766de0ef858fa39429bcd4f54ad9d12a53683c3b388d4e265cb327181203ec'),('horizonte/piloto.py','415b88b1e83f5d711dce13f3ad74cd2fcb150ef9a99dabf6d27fb66d5ad8593f'),('lectura_replica.txt','63523d815156352365e46ac53eaca1e2bcfa573a7bf423aee7d0f1129b3d062f')]:
        assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==key
    d,i,m=draw()
    with patch('horizonte.piloto.write'):
        project(d)
    cut=np.percentile(d.Qh[d.train].abs(),25)
    assert abs(cut-.09443802905)<1e-10
    h=d.loc[i].copy()
    assert h.date.nunique()==180
    h['c']=list(''.join(Path('lectura_replica.txt').read_text().split()))
    h['Q0']=np.where(h.Qh>0,1,-1)
    h['filtro']=np.where(h.modal,1,-1)
    h['Q25']=np.where(h.Qh.abs()>cut,h.Q0,0)
    h['consenso']=np.where(h.Q0==h.filtro,h.Q0,0)
    a=[];t=[];s=[];v=[];marg=[]
    for group,b in [('azar',h[m]),('deterioro',h[~m])]:
        g=b[b.c.isin(list('ABDU'))]
        other=b[~b.index.isin(g.index)]
        s.append(dict(muestra=group,n=len(b),**{c:(b.c==c).sum() for c in 'BD AUMX'.replace(' ','')},**b.media_name.value_counts().to_dict()))
        y=g.c.eq('B').to_numpy()
        base=(g.Q.gt(0)&g.Qh.gt(0)).to_numpy()
        rng=np.random.default_rng(4312)
        w=rng.multinomial(len(g),np.ones(len(g))/len(g),5000)
        for method in ['Q0','filtro','Q25','consenso']:
            p=g[method]
            alert=(p.eq(1)&g.Q.gt(0)).to_numpy()
            tn,fp,fn,tp=confusion_matrix(y,alert,labels=[False,True]).ravel()
            assert tp+fp==alert.sum()
            t.append(dict(muestra=group,regla=method,**counts(g.c.isin(['A','B']),p)))
            a.append(dict(muestra=group,regla=method,n=len(g),bajas=y.sum(),VP=tp,FP=fp,omitidas=fn,
               abstenciones_B=(y&p.eq(0)).sum(),precision=div(tp,tp+fp),sensibilidad=div(tp,tp+fn),
               **{'FP_'+c:((g.c==c)&alert).sum() for c in 'DAU'}))
            v.append(dict(muestra=group,regla=method,n=len(other),abstenciones=other[method].eq(0).sum(),
                  alertas_sin_referencia=(other[method].eq(1)&other.Q.gt(0)).sum()))
            if method in ['Q25','consenso']:
                assert not (alert&~base).any()
                for tag,den in [('precision',alert),('sensibilidad',y)]:
                    ref=base if tag=='precision' else y
                    ok=(w@den>0)&(w@ref>0)
                    z=w[ok]
                    delta=(z@(alert&y))/(z@den)-(z@(base&y))/(z@ref)
                    lo,hi=np.quantile(delta,[.025,.975])
                    marg.append(dict(muestra=group,regla=method,metrica=tag,replicas=len(delta),p025=lo,p975=hi))
    save('muestra',s);save('bajistas',a);save('horizonte',t);save('ambiguos',v);save('diferencias',marg)
if __name__=='__main__':run()
