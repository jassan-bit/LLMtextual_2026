"""Dos órdenes de comparación y reparto Shapley de dos factores."""
from analizar import read,keys,save,np,resample
def main():
    assert __debug__
    y,p,m,s,b,ch=read()
    rows=[];local=[]
    for j,a in enumerate([.05,.01]):
        E={k:y-v[:,j] for k,v in p.items()}
        L={k:np.maximum(e*a,e*(a-1)) for k,e in E.items()}
        B=L['AS_M2-L']
        for k in keys[1:]:
            switch=ch if k=='M2-LG' else np.zeros(len(y),bool)
            # Control sin LLM bajo el calendario elegido por la extensión.
            assert np.all(s[switch]==.5) and np.all(b[switch]==.8)
            C=np.where(switch,L['FIJO_M2-L'],B)
            U=L['BASE_'+k];T=L['AS_'+k]
            vals={'texto_primero':B-U,'rho_despues':U-T,'rho_primero':B-C,'texto_despues':C-T,
                  'interaccion_seleccion':(C-T)-(B-U),'texto_shapley':((B-U)+(C-T))/2,
                  'rho_shapley':((B-C)+(U-T))/2,'total':B-T}
            np.testing.assert_allclose(vals['texto_shapley']+vals['rho_shapley'],B-T,atol=1e-14)
            if k=='M2-LG':
                for name,v in vals.items():
                    for g,ix in [('91_dias',ch),('626_dias',~ch)]:
                        local.append(dict(alfa=a,grupo=g,termino=name,aporte_pp=100*v[ix].sum()/B.sum(),en_grupo=100*v[ix].sum()/B[ix].sum()))
            for size in (14,7,28):
                W=resample(717,size);den=W@B
                for name,v in vals.items():
                    lo,hi=np.percentile(100*(W@v)/den,[2.5,97.5])
                    rows.append(dict(modelo=k,alfa=a,bloque=size,termino=name,aporte_pp=100*v.sum()/B.sum(),inferior=lo,superior=hi))
    save('orden',rows);save('orden_gemma',local)
if __name__=='__main__':main()
