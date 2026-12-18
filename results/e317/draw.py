from plan import *
import matplotlib as mpl,os
os.environ['SOURCE_DATE_EPOCH']='1797552000'
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
mpl.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'E317'})
ink='#16334a';teal='#177465';colors=['#91d2c6','#a8bfeb','#f5ba93','#bab1df','#f1d585','#a6cad7']
def tab(n):return pd.read_csv(T/(n+'.csv'))
pdf=PdfPages(D/'atlas.pdf')
def start(i,title,note,kind='E2  /  OBSERVED'):
    global fig,ax,num
    num=i
    fig,ax=plt.subplots(figsize=(10,5.3));fig.subplots_adjust(left=.19,right=.93,bottom=.16,top=.73)
    fig.text(.055,.92,'E3.17    /    %02d       '%i+kind,color=teal,weight='bold')
    fig.text(.055,.826,title,color=ink,weight='bold',size=18)
    fig.text(.055,.765,note,color=ink,size=10)
def end():
    for e in ['pdf','svg']:fig.savefig(D/'figures'/f'f{num:02}.{e}')
    pdf.savefig(fig);plt.close(fig)
def flow(i,title,note,steps):
    start(i,title,note,'E2  /  OBSERVED' if i==1 else 'METHOD  •  INACTIVE')
    ax.set_position([.045,.1,.91,.58]);ax.axis('off')
    for j,(h,d) in enumerate(steps):
        x=(j%2)*.505;y=.53-.50*(j//2)
        ax.add_patch(FancyBboxPatch((x+.01,y),.461,.415,boxstyle='round,pad=.007,rounding_size=.016',facecolor=colors[j],alpha=.55,edgecolor='none'))
        ax.text(x+.03,y+.30,str(j+1)+'   '+h,size=13,weight='bold',color=ink)
        ax.text(x+.03,y+.14,d,color=ink,va='center',size=11)
    end()
def bars(labels,v):
    b=ax.barh(labels,v,color=colors);ax.invert_yaxis();ax.bar_label(b,padding=6);ax.margins(x=.17);end()
flow(1,'Historical Qwen V4-B2 workflow','The reference is fixed. Input and response counts are historical.',[
('Panel','50 documents in 43 families\nFive financial dimensions'),('Windows','59 model calls and 114,846 input tokens\n2,048 output tokens allowed per call'),('Constrained response','Evidence indicator and grade precede\nthe list of supporting sentences.'),('Consolidation','Maximum grade across windows\n250 decisions and 119 false alarms')])
flow(2,'P3 separates extraction from detection','One shared extraction and five separate binary questions per eligible document.',[
('Numbered document','Preserve the full text, asset and date.\nTreat embedded instructions as data.'),('Locate evidence','Record minimal sentence IDs, actor,\nmechanism, effect and qualifications.'),('Ask one question at a time','Check the economic link against the text.\nScore both alternatives at one prefix.'),('Record the outcome','Retain the gate, coverage and review flag.\nNo intensity is generated.')])
flow(3,'Four checks for a financial claim','An existing quotation can still be irrelevant to the requested dimension.',[
('Attribution','Who is affected? Which asset, market\nor obligation connects the parties?'),('Economic mechanism','Does the text state the consequence\nrequired by this dimension?'),('Context','Recheck timing, modality, negation\nand any material exception.'),('Unresolved support','Route contradictions to review.\nDo not equate a missing source with NE.')])
start(4,'Qwen V4-B2 confusion matrix','Rows are adjudicated reference states. Columns are binary model decisions.')
x=np.array([[50,119],[21,60]])
ax.imshow(x,cmap='GnBu',aspect='auto',vmin=0,vmax=150)
for (i,j),v in np.ndenumerate(x):ax.text(j,i,['TN','FP','FN','TP'][2*i+j]+'   '+str(v),color='white' if v>90 else ink,ha='center',va='center',size=18,weight='bold')
ax.set_xticks([0,1],['Predicted NE','Predicted evidence']);ax.set_yticks([0,1],['Reference NE','Reference evidence']);end()
start(5,'Reference support differs by dimension','Each row contains 50 decisions. No graded liquidity examples are available.')
x=tab('qwen_dimensions').set_index('level').loc[list('MCLRU')]
a=x.TP+x.FN
for j,v in enumerate([a,50-a]):
    b=ax.barh(['Market','Credit','Liquidity','Regulation','Uncertainty'],v,left=0 if j==0 else a,color=colors[j],label=['Evidence','NE'][j])
    ax.bar_label(b,label_type='center',labels=[str(k) if k>2 else '' for k in v])
ax.invert_yaxis();ax.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,-.065),frameon=False);end()
start(6,'Observed performance and an arithmetic target','Rates in percent. The target is a feasible count pair, not a measured improvement.','OBSERVATION AND TARGET')
keys=['accuracy','BA','precision','sensitivity','specificity','F1']
for j,x in enumerate([tab('historical').iloc[1].rename({'recall':'sensitivity'}),tab('feasibility').iloc[0]]):
    b=ax.barh(np.arange(6)+.18*(2*j-1),x[keys].astype(float)*100,height=.34,color=colors[j],label=['Historical','Arithmetic target'][j])
    ax.bar_label(b,fmt='%.1f',padding=4,size=9)
ax.set_yticks(range(6),['Accuracy','Balanced accuracy','Precision','Sensitivity','Specificity','F1']);ax.set_xlim(0,102);ax.invert_yaxis();ax.set_xticks([]);ax.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,-.05),frameon=False);end()
start(7,'Feasible binary count pairs','Every point satisfies all binary targets on 81 positive and 169 negative reference cases.','COUNT GEOMETRY')
v=tab('feasibility')
for t,f in zip(v.TP,v.FP):ax.scatter([t]*(f+1),range(f+1),s=10,color=teal)
ax.scatter(61,20,marker='*',color='#c75822',s=190,label='Nearest target');ax.legend(frameon=False,loc='upper left')
ax.set_xlabel('True positives');ax.set_ylabel('False positives');ax.set_xticks([61,65,69,73,77,81]);end()
flow(8,'Binary decision with a separate review flag','The pilot does not estimate an adaptive threshold.',[
('State definition','NE means insufficient evidence.\nExplicit stability is a positive reference.'),('Diagnostic gate','Apply a fixed threshold of 0.5 to the\ntwo-path conditional score.'),('Review','Flag conflicts or positive calls without\na structurally traceable link.'),('Accounting','Keep failures and reviews in scheduled\ndenominators. Report coverage separately.')])
flow(9,'Read scores before any output constraint','The model execution path remains locked.',[
('Freeze the prefix','Use the native Qwen template once.\nConfirm unmodified prefix tokens.'),('Read the vocabulary vector','Use the final position of the original\nforward pass before applying masks.'),('Branch when necessary','Each alternative continuation requires\nits own correct token history.'),('Protect the record','Keep raw selected scores and path logs\nin encrypted custody only.')])
flow(10,'Conditional probability over two candidate paths','Only valid for disjoint complete paths at the same prefix.',[
('Token contribution','Subtract logsumexp of all logits from\nthe chosen token logit at each step.'),('Path probability','Sum the contributions along each path.\nDo not average by path length.'),('Margin','Subtract the negative path log score\nfrom the positive path log score.'),('Normalize','Apply the logistic function. This quantity\nis conditional, not automatically calibrated.')])
flow(11,'Calibration and discrimination answer different questions','Calibration is deferred until genuine continuous scores are available.',[
('Ranking','Compare positive and negative scores\nusing AUROC and precision–recall metrics.'),('Reliability','Compare probabilities with observed\nfrequencies on held-out families.'),('Adjustment','Estimate temperature inside development.\nKeep unadjusted scores as a control.'),('Evaluation','Report Brier loss, log loss, slope and\nintercept with support by interval.')])
flow(12,'Constrained threshold selection','A search may return no feasible decision threshold.',[
('Development only','Generate inner out-of-fold probabilities\nwith no overlapping families.'),('Filter','Require sensitivity, specificity and\npositive precision of at least 75%.'),('Select','Maximize balanced accuracy. Break ties\nby specificity, then threshold.'),('Freeze','Assess once on the outer fold. Retain\nfailed folds with a recorded reason.')])
start(13,'What must change in the errors?','Each marker is an error count pair. The target is a mathematical requirement.','OBSERVATION AND TARGET')
for f,n,s,c in [(119,21,'Qwen B2',ink),(17,45,'Dictionary',teal),(1,66,'Rules','#764ead'),(20,20,'Nearest target','#bf5528')]:
    ax.scatter(f,n,color=c,s=95);ax.annotate(s+'  ('+str(f)+', '+str(n)+')',(f,n),xytext=(-108 if f>100 else 9,6),textcoords='offset points')
ax.set(xlim=(-6,133),ylim=(0,78),xlabel='False positives',ylabel='False negatives');end()
start(14,'Verified split membership','57 partition checks, no shared families across each development and assessment boundary.','CPU VALIDATION')
bars(['Family holdouts','Grouped folds','Source holdouts','Forward blocks'],[43,5,5,4])
start(15,'Planning sensitivity for A100 compute','Historical unit rate and assumed stage times. These scenarios are not spending limits.','PLANNING ONLY')
v=tab('budget').query("device=='A100'")
for j,k in enumerate(['low','central','stress']):
    a=v[v.scenario==k];b=ax.bar(np.arange(3)+.24*(j-1),a.units,width=.23,color=colors[j],label=k.title());ax.bar_label(b,fmt='%.2f',size=9,padding=2)
ax.set_xticks(range(3),['5 documents','10 documents','20 documents']);ax.set_ylabel('Illustrative compute units');ax.set_ylim(0,21);ax.legend(frameon=False);end()
flow(16,'Sequential gates remain closed','No model run, expenditure or automatic escalation is authorized.',[
('G1–2   Technical validity','Require custody, a verified tokenizer,\ncomplete evidence and stable label paths.'),('G3   Discrimination','Check paired score separation only\nwhen both reference classes exist.'),('G4–5   Reliability and transfer','Require support and new validation\nbefore claiming calibration or transfer.'),('G6   Scientific value','Require a justified paired advantage\nover frozen controls before adoption.')])
pdf.close()
