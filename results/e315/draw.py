from bounds import *
import matplotlib as mpl,os
os.environ['SOURCE_DATE_EPOCH']='1797552000'
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
mpl.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'E315'})
ink='#16334a';teal='#177465';colors=['#91d2c6','#a8bfeb','#f5ba93','#bab1df','#f1d585','#a6cad7']
def tab(n):return pd.read_csv(T/(n+'.csv'))
pdf=PdfPages(D/'atlas.pdf')
def start(i,title,note,kind='E2  /  OBSERVED'):
    global fig,ax,num
    num=i
    fig,ax=plt.subplots(figsize=(10,5.3));fig.subplots_adjust(left=.19,right=.93,bottom=.16,top=.73)
    fig.text(.055,.92,'E3.15    /    %02d       '%i+kind,color=teal,weight='bold')
    fig.text(.055,.826,title,color=ink,weight='bold',size=18)
    fig.text(.055,.765,note,color=ink,size=10)
def end():
    for e in ['pdf','svg']:fig.savefig(D/'figures'/f'f{num:02}.{e}')
    pdf.savefig(fig);plt.close(fig)
def flow(i,title,note,steps):
    start(i,title,note,'METHOD')
    ax.set_position([.045,.1,.91,.58]);ax.axis('off')
    for j,(h,d) in enumerate(steps):
        x=(j%2)*.505;y=.53-.50*(j//2)
        ax.add_patch(FancyBboxPatch((x+.01,y),.461,.415,boxstyle='round,pad=.007,rounding_size=.016',facecolor=colors[j],alpha=.55,edgecolor='none'))
        ax.text(x+.03,y+.30,str(j+1)+'   '+h,size=13,weight='bold',color=ink)
        ax.text(x+.03,y+.14,d,color=ink,va='center',size=11)
    end()
def bars(labels,v):
    b=ax.barh(labels,v,color=colors);ax.invert_yaxis();ax.bar_label(b,padding=6);ax.margins(x=.17);end()
flow(1,'From windows to document decisions','Six conditions reuse the same texts and reference labels.',[('Scope','50 documents in 43 event families\nFive reference dimensions per document'),('Windowing','47 single-window documents\nThree longer texts split into 2, 3 and 7'),('Frozen responses','59 windows × 3 models × 2 formats\n354 recorded outputs'),('Consolidation','Maximum grade within each dimension\n1,500 comparisons against 250 labels')])
start(2,'Where exact agreement failed','1,500 positions   /   178 exact matches include 73 NE decisions and 105 numeric grades.')
bars(['False positive','Undergraded','Exact','Overgraded','False negative'],[941,299,178,45,37])
v=tab('strata').query("grouping=='dim'").groupby(['arm','level'])[['FP','TN','TP','FN']].sum()
for i,k,j in [(3,'FP','TN'),(4,'FN','TP')]:
    start(i,'False '+('positive' if i==3 else 'negative')+' rate by dimension','Three models pooled within format. NA denotes zero reference support. Repeated positions are dependent.')
    for h,a in enumerate(['V4-B1','V4-B2']):
        z=v.loc[a].loc[list('MCLRU')];den=z[k]+z[j];values=z[k]/den*100
        b=ax.barh(np.arange(5)+.19*(2*h-1),values.fillna(0),height=.35,color=colors[h],label=a)
        ax.bar_label(b,labels=[f'{x:.1f}%' if np.isfinite(x) else 'NA' for x in values],padding=4,size=9)
    ax.set_yticks(range(5),['Market','Credit','Liquidity','Regulation','Uncertainty']);ax.invert_yaxis();ax.set_xlim(0,116);ax.legend(ncol=2,frameon=False,loc='upper center',bbox_to_anchor=(.5,-.08));end()
start(5,'Distance between numeric grades','449 jointly numeric pairs   /   299 below and 45 above the reference')
bars(['Exact','One level','Two levels','Three levels'],tab('ordinal')[['d0','d1','d2','d3']].sum().values)
start(6,'Adjudicated and predicted states','Rows show human labels. Columns show predictions. NE is a separate state, outside the ordinal scale.')
mat=tab('matrix').iloc[:,1:].values
ax.imshow(np.log1p(mat),aspect='auto',cmap='GnBu');l=['NE','0','1','2','3']
ax.set_xticks(range(5),l);ax.set_yticks(range(5),l);ax.set_ylabel('Human');ax.set_xlabel('Prediction')
for (i,j),x in np.ndenumerate(mat):ax.text(j,i,str(x),ha='center',va='center',color='white' if x>60 else ink)
end()
start(7,'How often did the three models agree with the reader?','250 positions per format   /   Hits require an exact grade or a correct NE decision.')
g=tab('shared').groupby('arm').sum(numeric_only=True);base=np.zeros(2)
for i,label in enumerate(['all_wrong','one_right','two_right','three_right']):
    b=ax.barh(g.index,g[label],left=base,color=colors[i],label=label.replace('_',' ').title())
    for j,val in enumerate(g[label]):
        if val>=10:ax.text(base[j]+val/2,j,str(int(val)),ha='center')
    base+=g[label].values
ax.legend(ncol=4,frameon=False,loc='upper center',bbox_to_anchor=(.5,-.09));end()
flow(8,'Evidence checks and unresolved questions','Reference overlap is measured only on jointly numeric pairs.',[('Identifier','36,432 literal expansions recorded\nacross 6,520 episodes'),('Overlap','398 intersecting IDs across a union of 3,999\nMicro Jaccard = 9.95%'),('Meaning','A matching string can refer to a different\nactor, period or obligation.'),('Decision','Keep semantic conclusions pending.\nNever relabel on overlap alone.')])
flow(9,'Testing a correction without generating new text','The comparison is retrospective and preserves the original response.',[('Freeze','Keep the original labels and scores.\nRegister rules and stop conditions.'),('Constrain','Use measured counts and intersections\nacross nested panels.'),('Optimize','Minimize and maximize each outcome\nover feasible integer counts.'),('Decide','Reject a rule when even its best feasible\ntrade-off violates a required condition.')])
a=tab('limits').query("panel=='FULL' and base in ['B1/B2','ALL/B2']").reset_index(drop=True)
labels=['Dictionary AND','Dictionary OR','Rules AND','Rules OR','Majority','Unanimity']
def ranges(l,h,c=teal):
    ax.hlines(range(len(a)),l,h,color=c,lw=5);ax.scatter(l,range(len(a)),color=c);ax.scatter(h,range(len(a)),color=c)
    ax.set_yticks(range(len(a)),labels);ax.invert_yaxis()
start(10,'Detection performance allowed by the counts','Balanced accuracy (%)   /   Bars show feasible bounds, not confidence intervals.','PARTIAL IDENTIFICATION')
ranges(100*a.BA_lo,100*a.BA_hi)
for x,k,c in [(51.8299,'Qwen B2',ink),(67.1926,'Dictionary','#a3472b')]:ax.axvline(x,color=c,ls='--',label=k)
ax.legend(loc='upper center',ncol=2,bbox_to_anchor=(.5,-.09),frameon=False);end()
b=tab('binary').iloc[[0,1,3,5,8,9]]
for j in [11,12]:
    start(j,'Sensitivity and specificity' if j==11 else 'Observed detection frontier','V4-B1 gives the same binary decisions for all three models. Only observed controls and systems appear.')
    for i,(_,r) in enumerate(b.iterrows()):
        ax.scatter(100*r.specificity,100*r.recall,color=colors[i],s=110,edgecolor=ink)
        ax.annotate(['All B1','Qwen B2','Llama B2','Gemma B2','Dictionary','Rules'][i],(100*r.specificity,100*r.recall),xytext=[(7,0),(8,3),(9,1),(8,-9),(-72,4),(-41,6)][i],textcoords='offset points')
    if j==12:
        q=b.sort_values('specificity');ax.plot(q.specificity*100,q.recall*100,ls=':',color=teal,zorder=0)
    ax.set_ylabel('Sensitivity (%)');ax.set_xlabel('Specificity (%)');ax.set_xlim(-3,105);ax.set_ylim(10,106);end()
start(13,'Balanced detection intervals','Archived 95% intervals from 10,000 paired family resamples. Recalculation requires the aligned records.','ARCHIVED  /  FULL')
q=tab('archived_CI').query("right=='point'")
ax.errorbar(q.estimate*100,range(6),xerr=[(q.estimate-q.low95)*100,(q.high95-q.estimate)*100],fmt='o',color=teal,capsize=4)
ax.set_yticks(range(6),[m+' '+f for m in ['Qwen','Llama','Gemma'] for f in ['B1','B2']]);ax.invert_yaxis();ax.axvline(50,ls='--',color=ink);ax.set_xlabel('Balanced accuracy (%)');end()
start(16,'Corrections and newly introduced binary errors','Qwen V4-B2 as reference. Ranges are marginal identification bounds and may not share endpoints.','PARTIAL IDENTIFICATION')
for j,(key,key2,name,c) in enumerate([('FP_fixed','FN_fixed','Recovered',teal),('TP_lost','TN_lost','Lost','#bb5e3b')]):
    low=a[key+'_lo']+a[key2+'_lo'];high=a[key+'_hi']+a[key2+'_hi']
    y=np.arange(6)+.15*(2*j-1);ax.hlines(y,low,high,color=c,lw=4,label=name);ax.scatter(low,y,c=c,s=22);ax.scatter(high,y,c=c,s=22)
ax.set_yticks(range(6),labels);ax.invert_yaxis();ax.legend(loc='upper center',ncol=2,frameon=False,bbox_to_anchor=(.5,-.09));end()
flow(18,'Decision at the end of E3.15','No eligible replacement under the frozen retrospective screen.',[('Preserve','All six original conditions remain intact.\nNo correction has been deployed.'),('Reject shortcuts','Unions retain every false alarm.\nIntersections lose verified positives.'),('Resolve privately','Use the original encrypted backups\nfor exact transitions and paired intervals.'),('Stop','No combination passes the entry rule.\nNo additional inference or annotation.')])
pdf.close()
