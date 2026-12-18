from evaluate import *
import matplotlib as mpl,os
os.environ['SOURCE_DATE_EPOCH']='1797552000'
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
mpl.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'E316'})
ink='#16334a';teal='#177465';colors=['#91d2c6','#a8bfeb','#f5ba93','#bab1df','#f1d585','#a6cad7']
def tab(n):return pd.read_csv(T/(n+'.csv'))
pdf=PdfPages(D/'atlas.pdf')
def start(i,title,note,kind='E2  /  OBSERVED'):
    global fig,ax,num
    num=i
    fig,ax=plt.subplots(figsize=(10,5.3));fig.subplots_adjust(left=.19,right=.93,bottom=.16,top=.73)
    fig.text(.055,.92,'E3.16    /    %02d       '%i+kind,color=teal,weight='bold')
    fig.text(.055,.826,title,color=ink,weight='bold',size=18)
    fig.text(.055,.765,note,color=ink,size=10)
def end():
    for e in ['pdf','svg']:fig.savefig(D/'figures'/f'f{num:02}.{e}')
    pdf.savefig(fig);plt.close(fig)
def flow(i,title,note,steps):
    start(i,title,note,'METHOD  •  INACTIVE')
    ax.set_position([.045,.1,.91,.58]);ax.axis('off')
    for j,(h,d) in enumerate(steps):
        x=(j%2)*.505;y=.53-.50*(j//2)
        ax.add_patch(FancyBboxPatch((x+.01,y),.461,.415,boxstyle='round,pad=.007,rounding_size=.016',facecolor=colors[j],alpha=.55,edgecolor='none'))
        ax.text(x+.03,y+.30,str(j+1)+'   '+h,size=13,weight='bold',color=ink)
        ax.text(x+.03,y+.14,d,color=ink,va='center',size=11)
    end()
def bars(labels,v):
    b=ax.barh(labels,v,color=colors);ax.invert_yaxis();ax.bar_label(b,padding=6);ax.margins(x=.17);end()
m=tab('metrics').iloc[[1,3,5]].reset_index(drop=True)
def compare(i,title,note,cols,labels,scale=1,kind='E2  /  OBSERVED'):
    start(i,title,note,kind)
    for j,(key,name) in enumerate(zip(cols,labels)):
        h=.78/len(cols)
        b=ax.barh(np.arange(3)+h*(j-(len(cols)-1)/2),scale*m[key],height=h*.93,color=colors[j],label=name)
        ax.bar_label(b,fmt='%.1f' if scale>1 else '%d',padding=4)
    ax.set_yticks(range(3),names);ax.invert_yaxis();ax.set_xticks([]);ax.margins(x=.13)
    ax.legend(ncol=len(cols),loc='upper center',bbox_to_anchor=(.5,-.06),frameon=False);end()
compare(1,'Three measures, three different questions','V4-B2   /   Percentages. Exact agreement requires the correct state and severity.', ['exact','accuracy','BA'],['Exact state','Binary accuracy','Balanced detection'],100)
compare(2,'High sensitivity coincides with low specificity','V4-B2   /   81 numeric and 169 NE reference decisions. Values in percent.', ['recall','specificity','precision'],['Sensitivity','Specificity','Positive precision'],100)
compare(3,'False alarms dominate the error count','V4-B2   /   Counts per 250 reference positions.', ['FP','FN'],['False positives','False negatives'])
start(4,'A missing class and a missing dimension','250 adjudicated decisions   /   No grade zero and no numeric liquidity reference.')
vals=tab('metrics')
bars(['Insufficient evidence','Explicit stability','Low','Moderate','High'],pd.read_csv(R/'e315/tables/matrix.csv').iloc[:,1:].sum(axis=1)/6)
compare(5,'Severity errors on jointly numeric pairs','Each bar group excludes NE and omissions. Eligible pairs vary by model.', ['under','numeric_hits','over'],['Undergraded','Correct','Overgraded'])
flow(6,'Which claim does each split support?','All 50 documents were previously examined. Only partition construction was tested.',[
('Family isolation','43 distinct event families\nKeep all dimensions and formats together.'),('Source transfer','Hold out each source and purge linked\nrecords in the remaining sources.'),('Time transfer','Four expanding chronological splits\nFamily overlap removed before fitting.'),('Independent evaluation','Unavailable in the current cohort.\nNo external validation claim.')])
flow(7,'Evidence before intensity','Candidate design only. No prompts were run.',[('Locate','Identify minimal sentence IDs and\nretain context and exceptions.'),('Verify','Connect actor, event and asset to an\nexplicit financial consequence.'),('Gate','Separate NE from supported evidence.\nRoute unresolved contradictions to review.'),('Grade','Assign 0–3 only after a valid link.\nRequire affirmative support for zero.')])
flow(8,'Conditional ordinal probabilities','The ordered model needs scores for each threshold. E2 retained discrete answers.',[('Gate','q is the chance of sufficient evidence.\nNE receives mass 1 − q.'),('Tails','u₁, u₂, u₃ are conditional probabilities\nof reaching successive grades.'),('Order','Require 1 ≥ u₁ ≥ u₂ ≥ u₃ ≥ 0.\nReject incompatible tails.'),('Grade mass','Multiply q by the four gaps between\n1, the ordered tails and 0.')])
flow(9,'Calibration needs a score for every alternative','No empirical reliability diagram can be computed from the retained outputs.',[('Record','Collect pre-mask scores for every path\nunder an identical prompt prefix.'),('Isolate','Use only development families for fitting.\nPreserve a held-out assessment.'),('Calibrate','Estimate one temperature if supported.\nShrink toward the identity.'),('Assess','Evaluate Brier loss and reliability.\nCheck ranking and threshold separately.')])
start(10,'How many false positives are compatible with the goals?','Integer upper envelope for all binary criteria. This is not a measured ROC curve.','MATHEMATICAL FEASIBILITY')
env=tab('envelope')
ax.step(env.TP,env.FP,where='post',lw=2,color=teal);ax.fill_between(env.TP,env.FP,step='post',color=colors[0],alpha=.55)
ax.set_xticks([61,65,69,73,77,81]);ax.set_ylim(0,30);ax.set_ylabel('Maximum false positives');ax.set_xlabel('True positives among 81');ax.text(63,8,'511 compatible integer pairs',color=ink,size=13);end()
start(11,'Observed sensitivity–specificity trade-off','Dotted line connects distinct nondominated observations. No intermediate classifier is implied.')
a=tab('metrics').iloc[[0,1,3,5,8,9]]
for j,(_,r) in enumerate(a.iterrows()):
    ax.scatter(100*r.specificity,100*r.recall,color=colors[j],s=100,edgecolor=ink)
    ax.annotate(['All B1','Qwen B2','Llama B2','Gemma B2','Dictionary','Rules'][j],(100*r.specificity,100*r.recall),xytext=[(6,0),(8,2),(10,2),(8,-9),(-66,4),(-38,5)][j],textcoords='offset points')
a=a.sort_values('specificity');ax.plot(100*a.specificity,100*a.recall,ls=':',color=teal,zorder=0);ax.set_xlim(-3,105);ax.set_ylim(10,106);ax.set_xlabel('Specificity (%)');ax.set_ylabel('Sensitivity (%)');end()
start(12,'Purging linked documents in source holdouts','Counts describe disjoint split membership. No model was fitted or scored within these splits.','PARTITION AUDIT')
a=tab('splits').query("scheme=='source'");base=np.zeros(5)
for j,k in enumerate(['train_docs','test_docs','excluded']):
    b=ax.barh(a.fold,a[k],left=base,color=colors[j],label=['Development','Held out','Purged'][j])
    for i,n in enumerate(a[k]):
        if n:ax.text(base[i]+n/2,i,str(n),ha='center',va='center',size=9)
    base+=a[k].to_numpy()
ax.legend(loc='upper center',ncol=3,bbox_to_anchor=(.5,-.08),frameon=False);end()
flow(13,'Regularization depends on what can be changed','No regularization was applied to the frozen model weights.',[('Available now','Limit decisions and preserve controls.\nReject unsupported parameter searches.'),('Scores required','Shrink a fitted temperature toward one.\nCalibrate within development families.'),('Training required','Weight decay, dropout and early stopping\nneed a separate authorized training run.'),('Insufficient support','Grade 0 and numeric liquidity cannot\nbe validated against this reference.')])
start(14,'Minimum net binary changes needed','Both error counts must decrease. Counts describe necessary changes, not attainable improvements.','MATHEMATICAL FEASIBILITY')
a=tab('targets')
bars(names,a.min_gate_changes)
start(15,'Compute used and score information retained','Original V4-B2 generation time only. No branch likelihoods were saved for any model.','E2 COST  /  INFORMATION AUDIT')
a=tab('resources').iloc[[1,3,5]]
b=ax.barh(names,a.minutes,color=colors);ax.invert_yaxis();ax.bar_label(b,fmt='%.1f min',padding=6);ax.set_xlim(0,76);ax.set_xlabel('Recorded generation minutes across 59 windows');end()
pdf.close()
