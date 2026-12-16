from pathlib import Path
import numpy as np,pandas as pd,ast,sys
sys.path.insert(0,str(Path.cwd()))
from src.v4b_stats import metrics
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
D=Path('results/diagnostics/v4b/closed')
F=Path('paper/figures')
read=lambda k:pd.read_csv(D/(k+'.csv'))
s,p,c,t=map(read,['scores','performance','matrices','contrasts'])
V=['V1_original','V1_compact','V2','V3.1','V4-B1','V4-B2']
v=['V1 orig.','V1 short','V2','V3.1','V4-B1','V4-B2']
N={'B1':'Qwen','B2':'Llama','B3':'Gemma'}
a=s[s.dimension=='all']
mcols=['pred_minus1','pred_0','pred_1','pred_2','pred_3','invalid']
extra=[];ctl=[]
for key,z in c.groupby(['model','version','reading','dimension']):
 m=z.sort_values('reference')[mcols].to_numpy(int)
 meta=dict(zip(['model','version','reading','dimension'],key))
 assert m.sum()==(85 if key[-1]=='all' else 17)
 for j in range(5):
  tp=m[j,j];fp=m[:,j].sum()-tp;fn=m[j,:5].sum()-tp
  if j==0:fp=m[1:,0].sum();fn=m[0,1:5].sum()
  div=lambda x,y:x/y if y else None
  extra.append(dict(**meta,label=j-1,tp=tp,fp=fp,fn=fn,tn=m[:,:5].sum()-tp-fp-fn,precision=div(tp,tp+fp),recall=div(tp,tp+fn),f1=div(2*tp,2*tp+fp+fn)))
  if key[:2]==('B1','V3.1'):
   b=np.zeros_like(m);b[:,j]=m.sum(1)
   ctl.append(dict(reading=key[2],dimension=key[3],constant=j-1,**metrics(b)))
for name,rows in [('class_metrics',extra),('controls',ctl)]:pd.DataFrame(rows).to_csv(D/(name+'.csv'),index=False)
q=a.merge(p,on=['model','version'])
q['units_per_correct']=q.reference_units/(q.penalized_accuracy*85).round().replace(0,np.nan)
q['units_per_document']=q.reference_units/q.valid_documents.replace(0,np.nan)
q['exception_rate']=q.exceptions/q.attempts
q.to_csv(D/'joint.csv',index=False)
h=t[t.block==1].copy()
h['comparison']=h.h.map({1:'V3.1 to V4-B1',2:'V4-B1 to V4-B2',3:'V3.1 to V4-B2',4:'V3.1 to V4-B2'})
h['decision']=np.where(h.h==2,'undefined',np.where((h.h==3)&(h.model=='B1')&(h.holm<.05)&(h.delta<0),'supported','not established'))
assert p[p.version.isin(V[-3:])].valid_documents.eq(17).all() and h.decision.eq('supported').sum()==2
h.to_csv(D/'decisions.csv',index=False)
print(q[['model','version','reading','penalized_accuracy','macro_supported','balanced_accuracy','recall_minus1','coverage','mae','seconds','reference_units']].round(4).to_string(index=False))
ink='#153450';teal='#007368';rust='#a94728';colors=[ink,teal,rust]
plt.rcParams.update({'font.size':11,'text.color':ink,'axes.labelcolor':ink,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
def save(i,title):
 f=plt.gcf();f.suptitle(title,fontsize=15,weight='bold');f.tight_layout(pad=1.2)
 for ext in ['svg','pdf']:f.savefig(F/f'closed{i:02}.{ext}',bbox_inches='tight')
 plt.close()
for i,title,lines in [(1,'From document to paired comparison',[['17 newsletters','29 windows','3 checkpoints','2 conditions'],['174 outputs','102 documents¹','510 decisions¹','A and B separately']]),(2,'Six conditions on one development panel',[['V1 original','V1 compact','V2 constrained'],['V3.1 identifiers','V4-B1 integers','V4-B2 evidence gate']]),(3,'Hierarchical classification within a single response',[['Read dimension','Assess economic link','Set evidence flag E'],['E = 0  →  −1','E = 1  →  0, 1, 2, 3','Verify citations']])]:
 f,ax=plt.subplots(figsize=(10,3));ax.axis('off')
 for j,row in enumerate(lines):
  for k,txt in enumerate(row):
   x=(k+.5)/len(row);y=.77-.47*j
   ax.text(x,y,txt,ha='center',va='center',color='white',bbox=dict(boxstyle='round,pad=.65',facecolor=colors[j],edgecolor='none'))
   if k and i!=3:ax.text(k/len(row),y,'→',ha='center',va='center')
 ax.text(.5,.02,['¹ Counted across model and condition combinations.','Each condition uses 87 windows. Read left to right, starting with the upper row.','The flag precedes the grade. Only grades 0–3 enter ordinal distances.'][i-1],ha='center')
 save(i,title)
def bars(i,title,data,names,labels,unit='Percent'):
 f,ax=plt.subplots(figsize=(9,3.65));x=np.arange(len(labels));w=.78/len(data)
 for j,y in enumerate(data):
  bar=ax.bar(x+w*(j-(len(data)-1)/2),y,w,color=colors[j],label=list(names)[j])
  ax.bar_label(bar,labels=['–' if pd.isna(b) else f'{b:.2f}' if i==15 else f'{b:.1f}' for b in y],fontsize=8,padding=3)
 ax.set_xticks(x,labels);ax.set_ylabel(unit);ax.set_ylim(0,max(1,np.nanmax(data))*1.35);ax.legend(ncol=3,frameon=False,loc='upper center');save(i,title)
bars(4,'Reference support out of 85 decisions',[[62,0,23,0,0],[63,0,22,0,0]],['Reading A','Reading B'],['−1','0','1','2','3'],'Count')
bars(5,'Newsletters passing every window',[p[p.model==m].set_index('version').loc[V].valid_documents.values for m in N],N.values(),v,'Out of 17')
def ar(m,field,r='A'):return a[(a.model==m)&(a.reading==r)].set_index('version').loc[V,field].values
bars(6,'Penalized agreement with reading A',[ar(m,'penalized_accuracy')*100 for m in N],N.values(),v)
names=[n+'\n'+b for n in N.values() for b in v[-2:]]
def six(k):return np.concatenate([ar(m,k)[-2:] for m in N])
for i,k,l,title,labs in [(7,'macro_supported','balanced_accuracy','Class agreement and evidence detection',['Supported macro-F1','Balanced accuracy']),(9,'recall_minus1','specificity','Evidence detection by reference stratum',['Recall of −1','Recall of grades 0–3']),(10,'coverage','abstention','Allocation of 85 decisions',['Graded','Abstained']),(16,'penalized_accuracy','macro_supported','Comparison with constant abstention',['Exact agreement','Supported macro-F1'])]:
 vals=[six(b) for b in (k,l)]
 if i==16:vals=[np.r_[y,a[a.model=='Always -1'][b].iloc[0]] for y,b in zip(vals,(k,l))]
 bars(i,title+' · A',[y*100 for y in vals],labs,names+(['Always −1'] if i==16 else []))
f,axes=plt.subplots(2,3,figsize=(10,4.5))
for ax,(m,b) in zip(axes.flat,[(m,b) for b in V[-2:] for m in N]):
 z=c.query('model==@m and version==@b and dimension=="all" and reading=="A" and reference in [-1,1]')[mcols[:5]].values
 ax.imshow(z,cmap='Blues',vmin=0,vmax=62,aspect='auto')
 for (y,x),d in np.ndenumerate(z):ax.text(x,y,d,ha='center',va='center',color='white' if d>33 else ink)
 ax.set_xticks(range(5),range(-1,4));ax.set_yticks([0,1],['−1','1']);ax.set_title(N[m]+' · '+b)
save(8,'Observed reference rows (A) against predicted columns')
bars(11,'Exact agreement by dimension · V4-B2, reading A',[s.query('model==@m and version=="V4-B2" and reading=="A"').set_index('dimension').loc[list('MCLRU')].penalized_accuracy.values*100 for m in N],N.values(),list('MCLRU'))
bars(12,'Conditional severity errors · A',[six('mae'),six('rmse')],['MAE','RMSE'],[x+f' (n={int(n)})' for x,n in zip(names,six('pairs'))],'Grade units')
f,axes=plt.subplots(1,2,figsize=(10,4))
for ax,j in zip(axes,[3,4]):
 z=h[h.h==j];ax.axvline(0 if j==3 else .25,color=rust,lw=1)
 for y,(_,r) in enumerate(z.iterrows()):
  if pd.notna(r.ci95):ax.plot(ast.literal_eval(r.ci95),[y,y],color=teal,lw=3)
  else:ax.text(r.delta-.15,y+.17,'CI unavailable',fontsize=8,ha='right')
  ax.scatter(r.delta,y,color=ink,zorder=3)
 ax.set_yticks(range(6),[N[r.model]+' '+r.reading for _,r in z.iterrows()]);ax.invert_yaxis();ax.set_title('H3 · grade rate on −1' if j==3 else 'H4 · MAE on common pairs')
save(13,'V4-B2 minus V3.1 · paired 95% intervals and null boundaries')
f,ax=plt.subplots(figsize=(8,3.3));ax.axis('off');table=ax.table(cellText=[[N[m],r]+['NA' if pd.isna(x) else f'{x:.4f}' for x in group.holm] for (m,r),group in h.groupby(['model','reading'])],colLabels=['Model','Reading','H1','H2','H3','H4'],loc='center',cellLoc='center',edges='horizontal');table.scale(1,1.45)
for key,cell in table.get_celld().items():
 cell.set_edgecolor('#bfd1df')
 if key[0]==0 or cell.get_text().get_text()=='0.0234':cell.set_text_props(weight='bold',color=teal)
save(14,'Holm-adjusted probabilities · 24 planned positions')
bars(15,'Estimated generation units per correct decision',[q.query('version in ["V4-B1","V4-B2"] and reading==@r').sort_values(['model','version']).units_per_correct.values for r in 'AB'],['Reading A','Reading B'],names,'Compute units')
