"""Sensibilidad exploratoria. Excluye observaciones de la puntuación sin reestimar."""
from conjunto import *
d=pd.read_csv('privado_panel26.csv',index_col=0,parse_dates=True)
q=np.load('privado_r26_pronosticos.npz',allow_pickle=False)
rows=[]
for j,a in enumerate(A):
    x,y=[loss(d.y.values,q[k+'0.95'][:,j],a) for k in ('M1','M2R')]
    months=d.index.month
    omit=[gain(x[months!=i],y[months!=i]) for i in range(1,9)]
    daily=100*(1-(y.sum()-y)/(x.sum()-x))
    months_win=sum(gain(x[months==i],y[months==i])>0 for i in range(1,9))
    rows.append([a,int(months_win),min(omit),max(omit),daily.min(),daily.max(),gain(x[d.n>0],y[d.n>0])])
pd.DataFrame(rows,columns='alfa meses_favorables min_sin_mes max_sin_mes min_sin_dia max_sin_dia dias_activos'.split()).to_csv(out/'influencia.csv',index=False)
