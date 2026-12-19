"""Ejecutar como módulo desde M2. Solo se exportan agregados."""
from .pares import select,tokens,out,np,pd,Path,TfidfVectorizer
from editorial.estudio import read,summarize,prep,pc,mix,score,check
import hashlib
def inputs():
    d,t=select()
    check(len(t)==126)
    file=Path('seleccion_privada.txt')
    if file.exists():
        check(hashlib.sha256(file.read_bytes()).hexdigest()=='1c02dafa85e728e9efcc8754dfbcbcbd06b7d661cdc48ccdb765aa6dd303a62f')
        ids=list(map(int,file.read_text().split()))
        check(len(set(ids))==80)
        t['ok']=t.index.isin(ids)
    else:
        print('Sin selección privada, solo se reproduce la cohorte automática.')
        t['ok']=False
    v=TfidfVectorizer(analyzer=tokens).fit(d.title[d.year==2024]).transform(d.title)
    controls={}
    for k,row in t.iterrows():
        controls[k]=[]
        for a,b in [(row.p,row.q),(row.q,row.p)]:
            idx=d.index[(d.s==d.s[b])&(d.publish_date==row.date)].values
            z=(v[a]@v[idx].T).toarray().ravel()
            valid=np.flatnonzero(z<.32)
            if len(valid):
                h=valid[np.argmax(z[valid])]
                check(idx[h]!=b)
                controls[k].append((a,idx[h],z[h]))
    t['eligible']=[bool(controls[k]) for k in t.index]
    t['pair']=t.a+'-'+t.b
    return d,t,controls
def boot(g,val):
    z=pd.DataFrame({'date':g.date,'v':val}).groupby('date').v.agg(['sum','count']).values
    r=np.random.default_rng(20261218).integers(len(z),size=(5000,len(z)))
    b=z[r].sum(1)
    return np.quantile(b[:,0]/b[:,1],[.025,.975])
def unit(x):return x/np.linalg.norm(x,axis=1,keepdims=True)
def run():
    d,t,c=inputs()
    dates,i,j,X=read()
    check((d.year.values==dates.year[i]).all())
    n,m=summarize(dates,i,j,X)
    train=dates.year==2024
    offsets=prep(dates,i,j,X,n,m)
    mu,w,_=pc(mix(n,m)[0][train])
    rows=[];orig=[];cov=[]
    for (y,a,b),g in t.groupby(['year','a','b']):
        h=d[d.year==y].groupby(['publish_date','s']).size().unstack(fill_value=0)
        cov.append([y,a,b,((h[a]*h[b])>0).sum(),(h[a]*h[b]).sum(),len(g),g.ok.sum() if t.ok.any() else None,(g.ok&g.eligible).sum() if t.ok.any() else None])
    for method in ['original','centrado_global','centrado_fuente','efecto_fecha']:
        k={'original':'raw','centrado_global':'raw','centrado_fuente':'centro','efecto_fecha':'fecha'}[method]
        Y=X-offsets[k][j]
        loc=mu-(offsets[k][j[train[i]]]*((1/n.sum(1)[i[train[i]]])[:,None])).sum(0)/train.sum()
        Z=unit(Y if method=='original' else Y-loc)
        F=(Y-loc)@w
        u=t[t.eligible].copy()
        u['cos']=(Z[u.p]*Z[u.q]).sum(1)
        u['gap']=abs(F[u.p]-F[u.q])
        for name,fn in [('ctrl',lambda a,b,l: Z[a]@Z[b]),('gapctrl',lambda a,b,l:abs(F[a]-F[b])),('lexctrl',lambda a,b,l:l)]:
            u[name]=[np.mean([fn(*r) for r in c[idx]]) for idx in u.index]
        for tag,f in [('automatico',u),('revisado',u[u.ok]),('moderado',u[u.ok&(u.lex<.5)])]:
            if f.empty:continue
            for part,g in [('total',f),*list(f.groupby('pair')),*list(f.groupby('year'))]:
                delta=g.cos-g.ctrl
                rows.append([method,tag,part,len(g),g.date.nunique(),g.lex.mean(),g.lexctrl.mean(),g.cos.mean(),g.ctrl.mean(),delta.mean(),*boot(g,delta),(delta>0).mean(),g.gap.mean(),g.gapctrl.mean(),*score(F[g.p],F[g.q])])
        if method=='original':continue
        for tag,f in [('automatico',t),('revisado',t[t.ok])]:
            for pair,g in f.groupby('pair'):
                diff=Y[g.p]-Y[g.q]
                month=g.date.str[:7].values
                margins=np.array([r@diff[month!=mo].mean(0) for r,mo in zip(diff,month)])
                a=F[g.p];b=F[g.q]
                orig.append([method,tag,pair,len(g),g.date.nunique(),len(set(month)),(margins>0).sum(),(margins>0).mean(),a.std(),b.std(),b.std()/a.std(),*score(a,b)])
    def save(name,rows,cols):
        pd.DataFrame(rows,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
    save('cobertura',cov,'periodo a b dias_comunes combinaciones candidatos revisados_aceptados con_control')
    save('contrastes',rows,'metodo grupo bloque pares dias lex lex_control cos cos_control diferencia p025 p975 fraccion_positiva distancia_PC1 distancia_control_PC1 pearson_PC1 lin_PC1')
    save('origen',orig,'metodo grupo fuentes pares dias meses aciertos fraccion desv_A desv_B razon_B_A pearson_PC1 lin_PC1')
if __name__=='__main__':run()
