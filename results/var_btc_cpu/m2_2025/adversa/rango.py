"""Comprobación independiente del soporte por día y límite superior del rango."""
from .auditar import read,classify,sets,save,pd,np,out
def run():
    d=read()
    d['A']=d.s.map(lambda s:classify(s)[2])
    rows=[]
    for key,a in sets(d).items():
        g=pd.crosstab(d.date,a).reindex(columns=[0,1],fill_value=0)
        g=g[g.index>=g.index.min()+pd.Timedelta(days=30)]
        mix=(g.min(axis=1)>0)
        z=pd.read_csv(out/'soporte.csv')
        for period,years in [('2024',[2024]),('2025',[2025]),('2026',[2026]),('aplicacion',[2025,2026]),('total',[2024,2025,2026])]:
            k=mix.index.year.isin(years)
            r=z[(z.regla==key)&(z.periodo==period)].iloc[0]
            assert k.sum()==r.dias_con_historia and mix[k].sum()==r.mixtos==r.Q_no_cero==r.T_no_cero
        for cutoff in ['2024-12-31','2025-12-31','2026-08-31']:
            b=g.loc[:cutoff]
            rows.append([key,cutoff,len(b),(b[1]>0).sum(),min(3,int((b[1]>0).sum())),int((b[1]>0).sum()<3)])
    save('rango',rows,'regla cierre dias dias_A rango_max_tres dependencia_segura')
if __name__=='__main__':run()
