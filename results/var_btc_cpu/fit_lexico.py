from m0_m1_mc import gain,ci,loss,fit_cav,backtest,pd,np,Path
def run(z):
    out=Path('lexico_2025')
    out.mkdir(exist_ok=True)
    design={'M0':[],'M1':['logn'],'M1-D':['logn','D'],'M1_med':['fill'],'D_med':['fill','Dfill'],'M1_fds':['weekend','logn'],'D_fds':['weekend','logn','D'],'D_lag7':['logn','D7']}
    for key in ['no_newsbtc','no_yahoo']:
        design['M1_'+key]=[key+'_n']
        design['D_'+key]=[key+'_n',key]
    alphas=[.05,.01]
    pred={}
    diag=[]
    test=(z.index.year==2025)
    assert test.sum()==365
    for month in range(1,13):
        ids=np.flatnonzero(test & (z.index.month==month))
        n=ids[0]
        assert z.index[n-1]<z.index[n] and n>=253
        # Los retornos futuros se excluyen incluso del vector entregado al optimizador.
        for name,cols in design.items():
            for p in alphas:
                q,ok,spread=fit_cav(z.y.to_numpy()[:n],z.lag.to_numpy()[:ids[-1]+1],z[cols].to_numpy()[:ids[-1]+1],n,p)
                diag.append([month,n,name,p,ok,spread])
                pred.setdefault((name,p),np.full(len(z),np.nan))[ids]=q[ids]
        print(month,flush=True)
    pd.DataFrame(diag,columns=['mes','entrenamiento','modelo','alfa','inicios_validos','rango_objetivo']).to_csv(out/'ajustes.csv',index=False)
    y=z.y.to_numpy()[test]
    q={k:v[test] for k,v in pred.items()}
    assert all(np.isfinite(v).all() for v in q.values())
    metrics=[];pairs=[];blocks=[];periods=[]
    for p in alphas:
        L={}
        for name in design:
            point=q[name,p]
            L[name]=loss(y,point,p)
            sorted_q=(np.minimum if p==.01 else np.maximum)(q[name,.01],q[name,.05])
            L[name+'_orden']=loss(y,sorted_q,p)
            metrics.append([name,p,len(y),L[name].mean(),*backtest(y,point,p),sum(q[name,.01]>q[name,.05])])
        for a,b in [('M0','M1'),('M1','M1-D'),('M0','M1-D'),('M1_orden','M1-D_orden'),('M1_med','D_med'),('M1_fds','D_fds'),('M1','D_lag7'),('M1_no_newsbtc','D_no_newsbtc'),('M1_no_yahoo','D_no_yahoo')]:
            l0,l1=L[a],L[b]
            pairs.append([a,b,p,gain(l0,l1),*ci(l0,l1,14)])
        for size in [7,14,28]:
            blocks.append([p,size,*ci(L['M1'],L['M1-D'],size)])
        for label,indices in [('T'+str(i),z.index[test].quarter==i) for i in range(1,5)]+[('N positivo',z.n.to_numpy()[test]>0)]:
            a,b=L['M1'][indices],L['M1-D'][indices]
            periods.append([p,label,len(a),a.mean(),b.mean(),gain(a,b)])
    for file,rows,cols in [
        ('metricas',metrics,'modelo alfa n QL excepciones p_UC p_ind p_CC p_DQ exceso_medio cruces'),
        ('ganancias',pairs,'base ampliado alfa ganancia_pct inferior superior'),
        ('bloques',blocks,'alfa bloque inferior superior'),
        ('periodos',periods,'alfa periodo n QL_M1 QL_M1D ganancia_pct')]:
        frame=pd.DataFrame(rows,columns=cols.split())
        frame.to_csv(out/(file+'.csv'),index=False,float_format='%.10g')
        if file=='metricas':
            old=pd.read_csv('mc_2025/metricas.csv')
            for name in ['M0','M1']:
                assert np.allclose(frame[frame.modelo==name].QL,old[old.modelo==name].QL,atol=1e-9,rtol=0)
        print(frame.head(3).to_string(index=False))
