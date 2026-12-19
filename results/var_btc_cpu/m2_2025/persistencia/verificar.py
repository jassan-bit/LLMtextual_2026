"""Reproducción con índices circulares directos y pérdidas por tramos."""
from analizar import read,out,ref,np,pd,keys
def main():
    assert __debug__
    y,p,m,s,b,ch=read()
    tables=[pd.read_csv(out/(name+'.csv')) for name in ['descomposicion','orden']]
    assert [len(t) for t in tables]==[180,144]
    old=pd.read_csv(ref/'contrastes.csv')
    def check(x,y):np.testing.assert_allclose(np.asarray(x,float),y,atol=1e-8,rtol=0)
    for j,a in enumerate([.05,.01]):
        Q={k:np.where(y<v[:,j],(1-a)*(v[:,j]-y),a*(y-v[:,j])) for k,v in p.items()}
        for size in (7,14,28):
            start=np.random.default_rng(20261218).integers(717,size=(5000,(716+size)//size))
            ix=((start[:,:,None]+np.arange(size))%717).reshape(5000,-1)[:,:717]
            sQ={k:np.r_[v.mean(),v[ix].mean(1)] for k,v in Q.items()}
            alt=np.where(ch,Q['FIJO_M2-L'],Q['AS_M2-L'])
            alt=np.r_[alt.mean(),alt[ix].mean(1)]
            for k in keys[1:]:
                B=sQ['AS_M2-L'];F=sQ['FIJO_M2-L'];S=sQ['SIM_M2-L']
                C=alt if k=='M2-LG' else B
                U=sQ['BASE_'+k];T=sQ['AS_'+k]
                H=sQ['FIJO_'+k];J=sQ['SIM_'+k]
                contrasts=[dict(texto_comun=B-U,seleccion=U-T,total=B-T,texto_alternativo=F-H,
                    interaccion_rho=B-F+H-U,texto_simetrico=S-J,interaccion_asimetria=F-S+J-H,
                    asimetria_control=S-F,persistencia_control=F-B,cambio_global=S-T),
                    dict(texto_primero=B-U,rho_despues=U-T,rho_primero=B-C,texto_despues=C-T,
                    interaccion_seleccion=C-B+U-T,texto_shapley=(B+C-U-T)/2,rho_shapley=(B+U-C-T)/2,total=B-T)]
                for df,d in zip(tables,contrasts):
                    z=df[(df.modelo==k)&(df.alfa==a)&(df.bloque==size)].set_index('termino')
                    assert set(z.index)==set(d)
                    for name,v in d.items():
                        r=100*v/B
                        check(z.loc[name,['aporte_pp','inferior','superior']].values,[r[0],*np.quantile(r[1:],[.025,.975])])
                for pref,t in [('AS_',B-T),('BASE_',B-U)]:
                    r=100*t/B
                    sel=old[(old.alfa==a)&(old.bloque==size)&(old.candidato==pref+k)&(old.base=='AS_M2-L')]
                    assert len(sel)==1
                    check(sel[['ganancia','inferior','superior']].values[0],[r[0],*np.quantile(r[1:],[.025,.975])])
    print('324 filas de descomposición y 36 contrastes históricos verificados')
if __name__=='__main__':main()
