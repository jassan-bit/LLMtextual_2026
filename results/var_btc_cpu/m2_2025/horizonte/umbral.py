"""Diagnóstico posterior. No actualiza el piloto ni las series diarias."""
from .piloto import cohort,project,np,Path,hashlib,write
def run():
    d,k,m=cohort()
    project(d)
    f=Path('lectura_temporal_btc.txt')
    assert hashlib.sha256(f.read_bytes()).hexdigest()=='6c9fa34eb3d59e66390bb12b7412cb399a0beb00ea023735e4e62e53ca28f93d'
    a=d.loc[k].copy()
    a['c']=list(''.join(f.read_text().split()))
    a=a[m&a.c.isin(list('ABDU'))]
    rows=[]
    for name,h in [('total',a),*a.groupby('year')]:
        y=h.c.isin(['A','B']).values
        t=int((y&h.modal).sum());e=int((~y&h.modal).sum())
        for method in ['Q','T']:
            z=h[method+'h'].values
            p=z[None,:]>=np.unique(z)[:,None]
            tp=(p&y).sum(1);fp=(p&~y).sum(1)
            rows.append(dict(periodo=name,metodo=method,VP_modal=t,FP_modal=e,
                max_VP_con_FP_no_mayor=tp[fp<=e].max(initial=0),min_FP_con_VP_mayor=fp[tp>t].min(),
                max_VP_con_precision_no_menor=tp[tp*e>=fp*t].max(initial=0)))
    write('limites',rows)
    rows=[]
    for method in ['Q','T']:
        g=a[a.year==2025]; y=g.c.isin(['A','B']).values
        z=g[method+'h'].values
        # Punto medio de las medias por clase en 2025, sin optimizar la exactitud.
        cut=(z[y].mean()+z[~y].mean())/2
        h=a[a.year==2026];p=h[method+'h'].values>=cut;y=h.c.isin(['A','B']).values
        rows.append(dict(metodo=method,corte=cut,VP=(p&y).sum(),FP=(p&~y).sum(),FN=(~p&y).sum(),VN=(~p&~y).sum()))
    write('transferencia',rows)
if __name__=='__main__':run()
