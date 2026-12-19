from analizar_q import *
def main():
    assert __debug__
    h,src=prepare()
    g=h[h.anio==2026]
    ids=g.dif.nlargest(2).index
    assert set(ids.month)=={6,12} and g.loc[ids,'hit'].all()
    rows=[]
    for field,mask in [('estres',g.stress),('resto',~g.stress),('estres_largo',g.largo>=.75),
                       ('mayoria_bitcoin',g.principal=='bitcoin.com'),
                       *[(k,g[k+'_mod']>0) for k in src],*[(k,g[k]>0) for k in themes]]:
        u=g[mask];v=u.drop(ids,errors='ignore')
        rows.append(dict(grupo=field,n=len(u),excepciones=u.hit.sum(),ganancia=gain(u),dias_retirados=len(u)-len(v),
                         ganancia_sin_dos=gain(v),excepciones_restantes=v.hit.sum()))
    save('concentracion',rows)
    y,p,m,s,b,_=read()
    def qloss(q):return np.maximum(.01*(y-q),-.99*(y-q))
    B=qloss(p['AS_M2-L'][:,1]);T=qloss(p['AS_M2-LQ'][:,1])
    close=lambda x,y:np.testing.assert_allclose(x,y,rtol=0,atol=1e-9)
    close(h.dif,B-T)
    old=pd.read_csv(root/'persistencia'/'grupos.csv')
    tab=pd.read_csv(out/'bootstrap.csv')
    for size in (14,7,28):
        rng=np.random.default_rng(20261219)
        results=[]
        for year in [2025,2026]:
            ix=h.anio.values==year;n=ix.sum()
            row=old[(old.grupo==str(year))&(old.alfa==.01)&(old.termino=='texto_comun')&(old.modelo=='M2-LQ')].iloc[0]
            close(row.ganancia_grupo,100*(1-T[ix].sum()/B[ix].sum()))
            z=rng.integers(n,size=(5000,(n+size-1)//size))
            idx=np.concatenate([(v[:,None]+np.arange(size))%n for v in z.T],axis=1)[:,:n]
            W=np.bincount((idx+n*np.arange(5000)[:,None]).ravel(),minlength=5000*n).reshape(5000,n)
            results.append(100*(1-(W@T[ix])/(W@B[ix])))
        for name,z in zip(['2025','2026','brecha_pp'],results+[results[1]-results[0]]):
            r=tab[(tab.periodo==name)&(tab.bloque==size)].iloc[0]
            close([r.inferior,r.superior],np.percentile(z,[2.5,97.5]))
    print('Años, pérdidas y nueve intervalos verificados')
if __name__=='__main__':main()
