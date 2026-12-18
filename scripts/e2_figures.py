"""Rebuild figures from public aggregate tables only."""
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path
p=Path('results/e2_diagnostic')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'svg.hashsalt':'E201','pdf.fonttype':42,'text.color':'#16324c','axes.labelcolor':'#16324c','svg.fonttype':'none'})
def export(fig,name):
    for ext in ('pdf','png','svg'):
        fig.savefig(p/(name+'.'+ext),dpi=600,facecolor='white',metadata={'CreationDate':None} if ext=='pdf' else {'Date':None} if ext=='svg' else {})
    plt.close(fig)
df=pd.read_csv(p/'performance.csv').query("panel=='CLEAN'")
iv=pd.read_csv(p/'intervals.csv').query("panel=='CLEAN' and block==1 and right=='point'")
names=['Qwen','Llama','Gemma']
labels=[names[int(r.model[-1])-1]+'   '+r.arm for r in df.itertuples()]
fig,axes=plt.subplots(1,3,figsize=(8.4,3.7),sharey=True)
fig.subplots_adjust(left=.20,right=.97,top=.74,bottom=.22,wspace=.22)
fig.text(.02,.91,'Bitcoin risk extraction  |  CLEAN',weight='bold',size=14)
fig.text(.02,.83,'41 agency documents    /    205 decisions    /    Paired family bootstrap, 95% intervals',size=9)
for j,(ax,k,title) in enumerate(zip(axes,['accuracy','NE_recall','grade_recall'],['Exact label / 205','Correct NE / 130','Correct grade / 75'])):
    ax.set_title(title,fontsize=10,fontweight='bold')
    for i,r in enumerate(df.itertuples()):
        d=iv[(iv.left==r.model+'/'+r.arm)&(iv.metric==k)].iloc[0]
        ax.barh(5-i,d.estimate*100,height=.58,color=['#a7c5e6','#81d5c0'][i%2])
        ax.plot([100*d.low95,100*d.high95],[5-i]*2,color='#244464',lw=1.2,marker='|',ms=5,clip_on=False)
        ax.text(d.high95*100+1.5,5-i,f'{d.estimate*100:.1f}',va='center',fontsize=8)
    ax.set_yticks(range(5,-1,-1),labels);ax.set_xlim(0,56);ax.set_xticks([0,20,40],['0%','20%','40%'])
    ax.tick_params(length=0);ax.spines[:].set_visible(False);ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
fig.text(.02,.06,'All panels use the same scale. Grade matches are counted over all graded references, including missed cases.',fontsize=8)
export(fig,'clean')
cm=pd.read_csv(p/'confusion.csv',keep_default_na=False).query("panel=='CLEAN'")
fig,axes=plt.subplots(2,3,figsize=(7.8,5.9))
fig.subplots_adjust(left=.11,right=.98,bottom=.16,top=.83,wspace=.28,hspace=.32)
fig.text(.045,.93,'Where the classifications differ  |  CLEAN',weight='bold',size=14)
fig.text(.045,.873,'Counts per condition. Rows show adjudicated labels and columns show predictions.')
cmap=LinearSegmentedColormap.from_list('count',['#f6f9fc','#c8e4f6','#7ab9c1'])
for i,ax in enumerate(axes.flat):
    a=cm[(cm.model=='B'+str(i%3+1))&(cm.arm=='V4-B'+str(i//3+1))]
    lab=['NE','0','1','2','3'];x=a[lab].to_numpy(int)
    ax.imshow(np.sqrt(x),vmin=0,vmax=np.sqrt(130),cmap=cmap,aspect='auto')
    for (u,v),n in np.ndenumerate(x):
        ax.text(v,u,str(n),ha='center',va='center',color='#15344c' if n else '#798695',weight='bold' if u==v and n else 'normal')
    ax.set_title(names[i%3]+'   /   V4-B'+str(i//3+1),fontsize=10,weight='bold')
    ax.set_xticks(range(5),lab);ax.set_yticks(range(5),lab);ax.tick_params(length=0);ax.spines[:].set_visible(False)
fig.text(.045,.054,'NE = insufficient evidence. Grade 0 requires explicit stability. Shading uses a shared square-root scale.',fontsize=8)
export(fig,'confusion')
