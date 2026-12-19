from .muestra import muestra,inputs,np,pd
from formato.analisis import features,unit,boot,score,pc,mix,summarize,read,check,Path,sim
from eventos.pares import TfidfVectorizer,tokens
import hashlib
out=Path('cobertura')
def audit(d,t):
    path=Path('revision_cobertura.txt')
    check(hashlib.sha256(path.read_bytes()).hexdigest()=='b3e50a1874ef05c61c36cc28ae678842e5702923046751cdf4b75201157aecbf')
    groups=muestra(d,t)
    cats=np.full(len(d),-1)
    for g,line in zip(groups,path.read_text().splitlines(),strict=True):
        cats[g.index]=2
        for k,part in enumerate(line.split('|')):
            ids=g.index[list(map(int,part.split()))]
            check((cats[ids]==2).all())
            cats[ids]=k
    return groups,cats
def save(name,rows,columns):
    z=pd.DataFrame(rows,columns=columns.split())
    z.to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
def ranks(A):
    vv=np.stack([A,A.T])
    diff=np.diag(A)[None,:,None]-vv
    b=diff[:,~np.eye(len(A),dtype=bool)].reshape(2,len(A),-1)
    return [(b.min(2)>1e-10).sum(),(b>1e-10).sum(),(abs(b)<=1e-10).sum(),(b>1e-10).mean(),(1+(b< -1e-10).sum(2)+.5*(abs(b)<=1e-10).sum(2)).mean()]
def run():
    dates,i,j,X=read()
    d,t,c=inputs();check(t.ok.sum()==80)
    groups,cats=audit(d,t)
    labels=['compartido','exclusivo_aparente','incierto']
    tr=dates.year==2024;T=tr[i]
    H=np.array([features(s) for s in d.title])
    Z=(H-H[T].mean(0))/H[T].std(0)
    e=t.loc[[46,56,70,76,83,105,107,111]]
    check(e.ok.all() and e.date.nunique()==8 and e.pair.eq('bitcoin-yahoo').all())
    lex=TfidfVectorizer(analyzer=tokens).fit(d.title[T]).transform(d.title)
    L=(lex[e.p]@lex[e.q].T).toarray()
    rr=[['TFIDF','lexico',*ranks(L)]]
    total=[];events=[];sources=[];support=[];extra=[]
    for name,g in [('revisado',t[t.ok]),('operaciones',e)]:
        for tag,regex in [('digitos',r'\d'),('dolar',r'\$'),('porcentaje','%')]:
            a=d.title[g.p].str.contains(regex).values;b=d.title[g.q].str.contains(regex).values
            support.append([name,tag,len(g),(a|b).sum(),(a&b).sum()])
    for method,p in [('original',0),('iniciales',1),('tres',3)]:
        A=Z[:,:p]
        Y=X-A@np.linalg.lstsq(A[T],X[T]-X[T].mean(0),rcond=None)[0]
        n,m=summarize(dates,i,j,Y)
        D=mix(n,m)[0];mu,w,_=pc(D[tr])
        f=(Y-mu)@w;U=unit(Y-mu)
        q=(D-mu)@w
        rr.extend([[method,'vector',*ranks(U[e.p]@U[e.q].T)],[method,'PC1',*ranks(-abs(f[e.p,None]-f[e.q]))]])
        records=[]
        for g in groups:
            idx=g.index.values
            for src in np.unique(j[idx]):
                rem=idx[j[idx]==src];keep=idx[j[idx]!=src]
                avg=f[keep].mean()
                parts=[]
                for k,label in enumerate(labels):
                    sub=rem[cats[rem]==k]
                    part=(f[sub]-avg).sum()/len(idx)
                    parts.append(part)
                    gap=f[idx].mean()-f[np.setdiff1d(idx,sub)].mean()
                    records.append([src,label,len(sub),part,gap,f[idx].mean()-avg])
                check(abs(sum(parts)-(f[idx].mean()-avg))<1e-10)
        rec=pd.DataFrame(records,columns='src tag n part gap delta'.split())
        for src,r in [('total',rec),*list(rec.groupby('src'))]:
            for tag,g in r.groupby('tag'):
                total.append([method,src,tag,g.n.sum(),len(g),(g.n>0).sum(),abs(g.part).sum()/abs(r.part).sum(),abs(g.part).mean(),abs(g.gap).mean(),abs(g.delta).mean(),(g.part*g.delta).sum()/(g.delta*g.delta).sum()])
        u=t.copy()
        u['cos']=(U[u.p]*U[u.q]).sum(1)
        u['diff']=abs(f[u.p]-f[u.q])
        u['n']=n.sum(1)[i[u.p]]
        u['replace']=u['diff']/u.n
        u['control']=[np.mean([abs(f[a]-f[b]) for a,b,_ in c[k]]) for k in u.index]
        u['rc']=u.control/u.n
        u['drop']=[np.mean([abs(q[i[a]]-f[(i==i[a])&(j!=j[a])].mean()) for a in (r.p,r.q)]) for r in u.itertuples()]
        u['cosctrl']=[np.mean([U[a]@U[b] for a,b,_ in c[k]]) for k in u.index]
        u['amount']=d.title[u.p].str.contains(r'\$').values & d.title[u.q].str.contains(r'\$').values
        for name,g in [('revisado',u[u.ok]),('automatico',u),('moderado',u[u.ok&(u.lex<.5)]),('ambos_dolar',u[u.ok&u.amount]),('resto',u[u.ok&~u.amount])]:
            for block,h in [('total',g),*list(g.groupby('pair'))]:
                if len(h)<3:continue
                z=h.rc-h['replace']
                events.append([method,name,block,len(h),h.date.nunique(),h.cos.mean(),h.cosctrl.mean(),*score(f[h.p],f[h.q]),h['diff'].mean(),h.control.mean(),h['replace'].mean(),h.rc.mean(),h['drop'].mean(),z.mean(),*boot(h,z),(z>0).sum()])
        # Comparación conservadora con hechos específicos de otro tipo del mismo día.
        arr=[]
        for r in u[u.ok].itertuples():
            if cats[r.p]<0:continue
            for a,b in [(r.p,r.q),(r.q,r.p)]:
                h=np.where((i==i[b])&(j==j[b])&(cats==1))[0]
                if not len(h):continue
                check(cats[a]==cats[b]==0)
                near=h[(lex[a]@lex[h].T).toarray().argmax()]
                arr.append([i[a],U[a]@U[b],U[a]@U[near],abs(f[a]-f[b]),abs(f[a]-f[near])])
        b=pd.DataFrame(arr,columns='day sim other gap ctrl'.split())
        extra.append([method,len(b),b.day.nunique(),*b.iloc[:,1:].mean(),(b.sim>b.other).sum(),(b.gap<b.ctrl).sum()])
    save('descomposicion',total,'metodo medio clase titulares exclusiones activas fraccion_bruta aporte_abs retirar_solo_abs retirada_total_abs fraccion_cuadratica')
    save('sustitucion',events,'metodo grupo bloque pares dias cos control_cos pearson lin distancia control_dist sustitucion control_sust retirar_medio ventaja_sust p025 p975 positivos')
    save('operaciones',rr,'metodo medida top1_16 victorias_112 empates_112 tasa rango_medio')
    save('soporte',support,'grupo rasgo pares alguno ambos')
    save('control_auditado',extra,'metodo direcciones dias cos control_cos distancia control_dist victorias_cos victorias_dist')
if __name__=='__main__':run()
