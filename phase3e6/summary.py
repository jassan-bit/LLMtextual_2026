"""Run with two local CSVs. Emits only aggregate diagnostics."""
import numpy as np,pandas as pd,sys
from pathlib import Path
out=Path('results/phase3e6')
dims=list('MCLRU')
def stats(labels):
 if len(labels)==0:return [0,0]+[np.nan]*6
 p=labels.value_counts(normalize=True);k=len(p);h=-p@np.log(p);s=p@p
 return [len(labels),k,p.max(),s,h,h/np.log(k) if k>1 else np.nan,1/s if s else np.nan,np.exp(h) if k else np.nan]
def run(ledger,matrix):
 t=pd.read_csv(ledger);m=pd.read_csv(matrix,dtype={'mode':str})
 assert len(t)==t.id.nunique() and len(m)==3*len(t) and not m.duplicated(['mode','id']).any()
 a=m.merge(t,validate='many_to_one',on='id')
 assert len(a)==len(m) and not t.query('eligible==1').group.duplicated().any()
 rows=[];cap=[];over=[];mix=[];shares=[]
 for mode,d in a.groupby('mode'):
  for frame,z in [('previous',d[d.stream!='index6']),('round',d[d.stream=='index6']),('expanded',d),('pending',d[d.state=='PENDIENTE DE REVISIÓN']),('excluded',d[d.state=='EXCLUIDO']),('open_groups',d[~d.state.isin(['EXCLUIDO','CUARENTENA'])].sort_values(['day','hash']).drop_duplicates('group')),('quarantine',d[d.state=='CUARENTENA']),('groups',d.sort_values(['day','hash']).drop_duplicates('group')),('federal_upper',d[(d.stream=='earlier')&~d.state.isin(['EXCLUIDO','CUARENTENA'])].sort_values(['day','hash']).drop_duplicates('group')),('certified',d[d.eligible==1])]:
   x=z[dims].astype(int);hits=x.sum(axis=1)
   mix.append([mode,frame,len(z),sum(hits==0),sum(hits==1),sum(hits>=2),sum(z.continuity)])
   pairs=x.T@x
   for k in dims:
    for j in dims:
     den=pairs.at[k,k]+pairs.at[j,j]-pairs.at[k,j]
     over.append([mode,frame,k,j,pairs.at[k,j],pairs.at[k,j]/den if den else np.nan])
   for k in ['all',*dims,'continuity']:
    subset=z if k=='all' else z[z[k]]
    for unit in ['source','year','region','genre','group']:
     rows.append([mode,frame,k,unit,*stats(subset[unit])])
   if mode=='40':
    for col in ['source','year','region','genre']:
     for key,f in z.groupby(col):
      shares.append([frame,col,key,len(f),*f[dims+['continuity']].sum().tolist()])
    for c in [10,15,20,25,30,35,40]:
     n=z.source.value_counts().clip(upper=c).sum()
     cap.append([frame,c,n,max(0,100-n)])
 for name,values,cols in [('diversity',rows,'radius frame term unit n K peak HHI H Hnorm inverse expH'),('overlap',over,'radius frame first second common jaccard'),('mix',mix,'radius frame n none single multiple continuity'),('coverage',shares,'frame unit stratum n M C L R U continuity'),('capacity',cap,'frame cap available deficit')]:
  pd.DataFrame(values,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.6f')
 if len(t):
  assert all((x[3]+x[4]+x[5])==x[2] for x in mix)
if __name__=='__main__':run(*sys.argv[1:])
