from pathlib import Path
import pandas as pd,numpy as np,matplotlib.pyplot as plt
from PIL import Image
O=Path('results/phase3e8')
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9ba9b2','axes.titleweight':'bold','text.color':'#19334d','svg.fonttype':'none','pdf.fonttype':42})
def canvas(title):
 f,ax=plt.subplots(2,2,figsize=(9,6),layout='constrained')
 f.suptitle(title,fontsize=15,fontweight='bold')
 for x in ax.flat:x.set_axisbelow(True);x.grid(axis='y',color='#ebeff3')
 return f,*ax.flat
def save(f,k):
 for ext in ['pdf','svg','png']:f.savefig(O/(k+'.'+ext),dpi=600)
 p=O/(k+'.png');i=Image.open(p).convert('RGB').quantize(128);i.save(p,dpi=(600,600),optimize=True)
 assert abs(Image.open(p).info['dpi'][0]-600)<.1
def bars(a,title,x,y):
 a.set_title(title);b=a.bar(x,y,color='#9dd7cb');a.bar_label(b,padding=2);a.set_ylim(0,max(y)*1.23)
f,a,b,c,d=canvas('From financial documents to eligible events')
bars(a,'A   Families available for sampling',['3E.4','3E.5','3E.6','3E.7–8'],[14,37,57,66])
bars(b,'B   Capacity per 100 under source caps',['10','15','20','25','30','35','40','None'],[24,29,34,39,44,49,54,66])
bars(c,'C   Best section per study',['T1','T2','T3','T4','T5'],[6,78,1,6,3])
t=pd.read_csv(O/'coverage.csv',index_col=0);x=np.arange(6)
for j,(k,n,col) in enumerate([('eligible',66,'#97c1e2'),('academic',94,'#efbfa9'),('shortlist',84,'#91cfc4')]):
 d.bar(x+(j-1)*.26,t[k]/n*100,.25,color=col,label=k+' ('+str(n)+')')
d.set_xticks(x,['M','C','L','R','U','Continuity']);d.set_title('D   Lexical matches (%)');d.legend(fontsize=8);save(f,'frame38')
f,a,b,c,d=canvas('Prospective sensitivity  ·  No model predictions')
p=pd.read_csv(O/'power.csv');t=pd.read_csv(O/'design.csv');z=t.query("scenario=='central' and documents==150")
for s,col,label in [(False,'#438b99','Independent families'),(True,'#bc6b4b','Joint stress')]:
 g=p[(p.pool=='A')&(p.dependence==s)];a.plot(g.gain,g.reject_all,'o-',color=col,label=label)
a.axhline(.8,ls=':',color='gray');a.legend();a.set_title('A   Rejection probability vs nominal gain')
bars(b,'B   Undefined S under the null (%)',['A100','B50','B35','C15','C25','C35'],(100*p[(p.gain==0)&~p.dependence&(p.pool!='A_sparse')].undefined).round(1))
for ax,k,title in [(c,'L4','C   L4 units vs academic sections'),(d,'hours','D   Human hours vs academic sections')]:
 ax.set_title(title)
 for case,col in [('low','#438b99'),('central','#5775a5'),('high','#bc6b4b')]:
  v=t[(t.scenario==case)&(t.documents==150)];ax.plot(v.C,v[k],'.-',color=col,label=case)
 ax.legend(loc='center right',fontsize=8,ncol=3)
save(f,'sensitivity38')
