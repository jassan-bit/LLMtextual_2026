"""Replicar los placebos con recursión explícita y evaluar la anulación del residual."""
from conjunto import fit,grid,history,loss,gain,ci,Path,pd,np,sys
from fijo import digest
import re,json
if not __debug__:raise RuntimeError('Python sin -O')
old,_=history(sys.argv[1])
new=pd.read_csv('privado_panel26.csv',index_col=0,parse_dates=True,float_precision='round_trip')
z=pd.concat([old,new[old.columns]])
assert digest(sys.argv[2])=='98971de50446532740ef9139ece223193a7d405f1177cb9d1320055e10c39880'
vocab=set(pd.read_csv(sys.argv[2]).term)
items=pd.DataFrame(json.loads(Path('privado.json').read_text())+json.loads(Path('titulos26.json').read_text()))
d=items.title.str.lower().str.findall('[a-z]+').map(lambda x:1000*sum(t in vocab for t in x)/len(x))
z['D']=d.groupby(pd.to_datetime(items.publish_date)+pd.Timedelta('1d')).mean().reindex(z.index,fill_value=0)
log=pd.read_csv('controles/ajustes.csv')
a=np.load('privado_controles.npz',allow_pickle=False)
y=a['y']
rows=[]
for key,base,cols in [('VR','V',['logn','R']),('VDR','VD',['logn','D','R'])]:
    X=z[cols].to_numpy()
    full=np.zeros((243,92,2))
    for m in range(1,9):
        t=np.flatnonzero((z.index.year==2026)&(z.index.month==m))
        n=t[0];end=t[-1]+1
        row=log[(log.modelo==key)&(log.mes==m)].iloc[0]
        obj,q,b,scale=fit(z.y.values[:n],z.lag.values[:end],X[:end],row.rho)
        assert abs(row.objetivo-obj)<1e-8
        last=np.tile(q[n-1],(92,1))
        for i in t:
            U=np.tile(X[i],(92,1))
            U[:91,-1]=X[i-np.arange(91),-1]
            U[91,-1]=0
            last=row.rho*last+b[0]+b[1]*abs(z.lag.iloc[i])+np.clip(U/scale,-1,1)@b[2:]
            full[i-618]=last
    for h in range(91):
        np.testing.assert_allclose(full[:,h],a[key+(str(h) if h else '')],atol=1e-9,rtol=0)
    assert (full[:,:,1]<=full[:,:,0]+1e-8).all()
    for j,p in enumerate([.05,.01]):
        u=loss(y,a[base][:,j],p)
        v=loss(y,full[:,91,j],p)
        w=loss(y,full[:,0,j],p)
        rows.append([key,p,gain(u,v),gain(v,w),*ci(v,w,14)])
pd.DataFrame(rows,columns='modelo alfa ganancia_anulado_vs_base ganancia_alineado_vs_anulado inferior superior'.split()).to_csv('controles/anulacion.csv',index=False)
