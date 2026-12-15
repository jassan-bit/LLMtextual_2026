"""CPU figures. Future evaluations supply aggregate tables in the same units."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from .v4b_stats import historical,ROOT,OLD

mpl.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
 'axes.edgecolor':'#a0b4c2','axes.labelcolor':'#17324d','text.color':'#17324d',
 'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'v4b'})
colors=['#28547a','#008378','#bf5928','#667788','#803e74','#956400']
models=['Qwen','Llama','Gemma','Always −1']
def save(f,i,title,sub):
    f.text(.04,.96,title,weight='bold',size=14,va='top')
    f.text(.04,.86,sub,size=9,va='top',color='#47637b')
    f.subplots_adjust(top=.72,bottom=.18,left=.12,right=.96,wspace=.35)
    for folder,ext in [('paper','pdf'),('jbook','svg')]:
        f.savefig(ROOT/folder/'figures'/f'v4b_{i:02}.{ext}',metadata={'Date':None} if ext=='svg' else {'CreationDate':None})
    plt.close(f)

def flow(i,title,sub,cards):
    f,ax=plt.subplots(figsize=(9,2.7))
    ax.axis('off')
    for j,(a,b) in enumerate(cards):
        x=(j+.5)/len(cards)
        ax.text(x,.64,a,ha='center',va='center',color='white',weight='bold',
            bbox=dict(boxstyle='round,pad=.65',facecolor=colors[j],edgecolor='none'))
        ax.text(x,.19,b,ha='center',va='center',size=9)
        if i in (1,3) and j: ax.text(j/len(cards),.64,'→',ha='center',va='center',size=16)
    save(f,i,title,sub)

def build(scores,cm,perf,paired):
    flow(1,'From extraction to evidence screening','The first three protocols have observations. Both V4-B conditions are prospective.',
        [('V1','Free output'),('V2','Quoted text'),('V3.1','Sentence IDs'),('V4-B1','Integer codes'),('V4-B2','Evidence first')])
    flow(2,'Five codes, four ordered grades','The first code is a separate evidence decision. Only grades 0–3 enter ordinal distances.',
        [('−1','Insufficient'),('0','Stable'),('1','Low'),('2','Moderate'),('3','High')])
    flow(3,'V4-B2   /   One constrained generation','Each dimension has its own evidence decision. Structural verification preserves the original output.',
        [('Document','Numbered spans'),('Evidence','E = 0 or 1'),('Code','−1 or grade 0–3'),('Check','IDs and maximum')])
    counts=cm.query("model=='B1' and version=='V3.1' and dimension=='all'")
    f,ax=plt.subplots(figsize=(8,3.3))
    for i,r in enumerate('AB'):
        a=counts.query('reading==@r').iloc[:,5:].sum(axis=1)
        bars=ax.bar(np.arange(5)+.34*(i-.5),a,.33,color=colors[i],label='Reading '+r)
        ax.bar_label(bars)
    ax.set(xticks=range(5),xticklabels=['−1','0','1','2','3'],ylim=(0,75),ylabel='Decisions')
    ax.legend(frameon=False)
    save(f,4,'Reference support','17 newsletters × 5 dimensions per reading. Reading B was AI-assisted.')
    flow(5,'Why silence differs from stability','Illustrative market cases. A price in isolation supplies no comparison.',
        [('−1','A single BTC quote'),('0','Stable since yesterday'),('Invalid','Generation failed')])
    f,axes=plt.subplots(1,3,figsize=(10,3.9))
    for k,ax in enumerate(axes):
        m=cm.query("model==@mid and reading=='A' and version=='V3.1' and dimension=='all'",local_dict={'mid':'B'+str(k+1)}).iloc[:,5:10].to_numpy()
        ax.imshow(m,cmap='Blues',vmin=0,vmax=62)
        for (u,v),n in np.ndenumerate(m):ax.text(v,u,str(n),ha='center',va='center',color='white' if n>32 else colors[0])
        ax.set(xticks=range(5),yticks=range(5),xticklabels=range(-1,4),yticklabels=range(-1,4),title=models[k],xlabel='Prediction')
    axes[0].set_ylabel('Reference')
    save(f,6,'V3.1 confusion matrices','Reading A · 85 decisions per checkpoint · blank support appears as a row of zeros.')
    data=scores.query("dimension=='all' and version in ['V3.1','Control','V4-B1','V4-B2']").copy()
    data['name']=data.model.map(dict(zip(['B1','B2','B3','Always -1'],models)))
    data['key']=data.name+' '+data.version
    for i,y,title in [(7,'macro_supported','Macro-F1 on supported reference labels'),(8,'recall_minus1','Recall of insufficient evidence')]:
        f,ax=plt.subplots(figsize=(9,4))
        a=data.pivot(index='key',columns='reading',values=y)
        a.plot.bar(ax=ax,color=colors[:2],rot=18,width=.7)
        for bar in ax.containers: ax.bar_label(bar,fmt='%.2f',fontsize=8)
        ax.set(ylim=(0,1.22),xlabel='')
        ax.legend(ncol=2,frameon=False)
        save(f,i,title,'Valid predictions only · A and B are provisional. The constant control misses every gradable case.')
    f,ax=plt.subplots(figsize=(8,3.7))
    for j,(k,row) in enumerate(data.query("reading=='A'").iterrows()):
        ax.scatter(row.coverage,row.penalized_accuracy,s=65,color=colors[j%6],label=row.key)
    ax.set(xlim=(-.05,1.05),ylim=(-.05,1),xlabel='Fraction assigned grades 0–3',ylabel='Exact agreement')
    ax.legend(frameon=False,loc='upper center',fontsize=8)
    save(f,9,'Coverage and exact agreement','Reading A · failures remain in the accuracy denominator.')
    f,ax=plt.subplots(figsize=(8,3.4))
    for j,r in paired.iterrows():
        ax.plot([r.lower95,r.upper95],[j,j],lw=3,color=colors[j])
        ax.scatter(r.delta_pp,j,color=colors[j],s=60)
    ax.set(yticks=range(3),yticklabels=models[:3],xlim=(-5,105),ylim=(-.5,2.5),xlabel='Percentage points')
    save(f,10,'Change in document completion','V3.1 minus V2 · 95% paired percentile intervals across 10,000 draws.')
    f,ax=plt.subplots(figsize=(8,3.8))
    perf.pivot(index='model',columns='version',values='seconds').div(60).plot.bar(ax=ax,color=colors,rot=0)
    ax.set(xticklabels=models[:3],ylabel='Minutes',xlabel='')
    ax.legend(frameon=False,ncol=2,fontsize=8)
    save(f,11,'Generation time','29 windows per model and condition · setup and archive operations excluded.')
    f,ax=plt.subplots(figsize=(8,3.8))
    t=scores.query("reading=='A' and dimension!='all' and version=='V3.1'")
    t.pivot(index='dimension',columns='model',values='penalized_accuracy').loc[list('MCLRU')].plot.bar(ax=ax,color=colors,rot=0)
    ax.set(ylabel='Exact agreement',xlabel='',ylim=(0,1))
    ax.legend(models[:3],frameon=False)
    save(f,12,'Agreement by financial dimension','V3.1 · reading A · 17 observations per dimension. Market and regulatory labels are all −1.')

if __name__=='__main__':
    build(historical(),*[pd.read_csv(OLD/(s+'.csv')) for s in ('confusion','performance','primary')])
