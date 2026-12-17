import pandas as pd,numpy as np,matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.colors import LinearSegmentedColormap
p=Path('results/phase3e4')
d=pd.read_csv(p/'diversity.csv').query("frame=='expanded' and unit=='source'")
x=pd.read_csv(p/'overlap.csv').query("frame=='expanded' and radius=='40'")
c=pd.read_csv(p/'capacity.csv').query("frame=='open_groups'")
ink='#163750';blue='#93B6E3';green='#83cebf';rose='#e6a58e'
plt.rcParams.update({'font.size':9,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlecolor':ink,'text.color':ink,'xtick.color':ink,'ytick.color':ink,'xtick.major.size':0,'ytick.major.size':0,'pdf.fonttype':42,'axes.axisbelow':True,'svg.hashsalt':'3e4'})
f,axes=plt.subplots(2,2,figsize=(10,7.4))
f.subplots_adjust(top=.842,bottom=.115,left=.144,right=.957,hspace=.49,wspace=.42)
f.text(.042,.936,'Bitcoin document screening and sampling feasibility',fontsize=17,weight='bold')
f.text(.042,.895,'2015–2024     /     415 indexed records     /     17 publishers     /     Directed searches excluded',fontsize=10)
a,b,z,q=axes.flat
a.set_title('A    Review status',pad=12)
for i,(lab,n,color) in enumerate(zip(['Admitted','Pending','Quarantined','Excluded'],[14,279,77,45],[green,blue,rose,'#ccd4dc'])):
 a.barh(3-i,n,color=color,height=.64);a.text(n+5,3-i,str(n),va='center')
a.set_yticks(range(4),['Excluded','Quarantined','Pending','Admitted']);a.set_xlim(0,325);a.set_xticks([])
b.set_title('B    Records by context definition',pad=12)
dims=list('MCLRU')
for j,(mode,color,label) in enumerate(zip(['15','sentence','40'],[blue,rose,green],['±15 words','Sentence','±40 words'])):
 values=d[d.radius==mode].set_index('term').loc[dims].n
 b.bar(np.arange(5)+(j-1)*.25,values,width=.24,color=color,label=label)
b.set_xticks(range(5),dims);b.set_ylim(0,237);b.grid(axis='y',alpha=.2);b.legend(ncol=3,fontsize=8,loc='upper center',frameon=False,columnspacing=.8,handlelength=1)
z.set_title('C    Shared records within ±40 words',pad=12)
v=x.pivot(index='first',columns='second',values='common').loc[dims,dims]
z.imshow(v,aspect='auto',cmap=LinearSegmentedColormap.from_list('ice',['#f4f8fb','#a9d9d9','#9dbbe4']))
for i,j in np.ndindex((5,5)):z.text(j,i,str(v.iloc[i,j]),ha='center',va='center')
z.set_xticks(range(5),dims);z.set_yticks(range(5),dims)
q.set_title('D    Capacity under publisher limits',pad=12)
q.bar(range(5),c.available,color=blue,width=.62);q.set_xticks(range(5),[f'{x}%' for x in c.cap]);q.set_ylim(0,115);q.axhline(100,color=ink,ls='--',lw=1)
q.text(-.38,103,'Target = 100',fontsize=8)
for i,n in enumerate(c.available):q.text(i,n-9,str(n),ha='center')
q.grid(axis='y',alpha=.23)
f.text(.043,.055,'M  Market      C  Counterparty      L  Liquidity      R  Regulation      U  Economic uncertainty',weight='bold',fontsize=9)
f.text(.043,.024,'B–C count vocabulary matches. D assumes all 121 remaining review groups qualify. Only 14 have passed review.',fontsize=8.8)
for ext in ['pdf','svg','png']:f.savefig(p/('screening.'+ext),dpi=600,facecolor='white')

