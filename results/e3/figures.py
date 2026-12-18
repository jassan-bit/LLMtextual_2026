from analyze import *
import os
os.environ['SOURCE_DATE_EPOCH']='1797552000'
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import FancyBboxPatch
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'e3','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
ink='#17334b'
colors=['#a5dace','#b2c9e9','#efba98','#cfc2ed','#f2da90']
def start(i,title,sub,kind='E2 OBSERVATIONS'):
    global fig,ax,num
    num=i
    fig,ax=plt.subplots(figsize=(10,5))
    fig.subplots_adjust(top=.735,left=.16,right=.94,bottom=.13)
    fig.text(.05,.926,f'E3    /    {i:02}      •      '+kind,color='#206960',weight='bold',size=10)
    fig.text(.05,.838,title,color=ink,weight='bold',size=18)
    fig.text(.05,.774,sub,color=ink,size=11)
def end():
    for e in ['pdf','svg']:fig.savefig(D/'figures'/f'f{num:02}.{e}')
    plt.close(fig)
def flow(i,title,sub,entries,kind='PROPOSED DESIGN'):
    start(i,title,sub,kind)
    ax.set_position([.045,.055,.91,.66]);ax.axis('off')
    for j,(name,desc) in enumerate(entries):
        x=(j%2)*.51;y=.68-.33*(j//2)
        ax.add_patch(FancyBboxPatch((x+.01,y+.012),.46,.27,boxstyle='round,pad=.006,rounding_size=.02',facecolor=colors[j%5],alpha=.55,edgecolor='none'))
        ax.text(x+.026,y+.20,name,weight='bold',color=ink,size=12)
        ax.text(x+.026,y+.103,desc,color=ink,size=10,va='center')
    end()
def bars(labs,v):
    b=ax.barh(labs,v,color=colors)
    ax.invert_yaxis();ax.bar_label(b,padding=6,color=ink);ax.margins(x=.16)
    end()
p,st=audit()
flow(1,'From output constraints to evidence review','Historical stages are separated from the untested proposal.',[
('V1   /   Common task','Five financial dimensions\nwith a shared rubric'),('V2   /   Structured objects','Named fields for grades, episodes\nand missing facts'),('V3.1   /   Compact arrays','Ordered identifiers and\nconstrained generation'),('V4-B1   /   Direct choice','One integer including −1 for NE\nNo separate evidence gate'),('V4-B2   /   Explicit gate','Gate and grade are generated\nin the same response'),('V5   /   Proposal only','Freeze evidence before grading\nRoute unresolved cases to review')],'HISTORY AND PROPOSAL')
start(2,'Adjudicated reference labels','250 positions   •   NE denotes insufficient evidence. Grade 0 requires explicit stability.')
bars(['NE','Grade 0','Grade 1','Grade 2','Grade 3'],read('confusion').iloc[:5][['NE','0','1','2','3']].sum(axis=1))
z=pd.read_csv(T/'dimensions.csv').query("arm=='V4-B1'").set_index('level').loc[list('MCLRU')]
start(3,'Coverage differs sharply by dimension','Numeric reference decisions out of 50 documents per dimension.')
bars(['Market','Credit','Liquidity','Regulation','Uncertainty'],z.TP/3)
start(4,'False alarms dominate detection errors','Each condition covers the same 169 NE and 81 numeric reference decisions.')
y=np.arange(6)
for k,off,col,label in [('FP',-.17,colors[2],'False positive'),('FN',.17,colors[1],'False negative')]:
    b=ax.barh(y+off,p[k],height=.33,color=col,label=label);ax.bar_label(b,padding=4,size=9)
ax.set_yticks(y,[m+' '+a for m in names for a in ['B1','B2']]);ax.invert_yaxis();ax.set_xlim(0,190);ax.legend(loc='upper center',bbox_to_anchor=(.5,-.09),ncol=2,frameon=False);ax.set_xticks([]);end()
flow(5,'Error taxonomy','Error types may overlap. Only the first two groups have directly counted outcomes.',[
('E01–02   Detection','False positives and missed evidence'),('E03–04   Severity','Overestimation and underestimation'),('E05–07   Grounding','Unsupported claims, attribution\nand dimension mismatch'),('E08–10   Interpretation','Keyword reliance, lost context\nand technical events'),('E11–14   Decision state','Time, modality, stability\nand output constraints'),('E15–18   Evidence chain','Pooling, excess citations,\neconomic link and negation')],'AUDIT FRAMEWORK')
flow(6,'A change in decision order','Read down each column. The proposed workflow can stop before assigning a grade.',[
('V4-B2   /   Input','Numbered window and all anchors'),('V5-B   /   Input','Same window, asset and publication cutoff'),('Gate, then grade','Both decisions in one response'),('Evidence first','Freeze candidate identifiers and links'),('Citations after the decision','Pool maximum verified grade'),('Conditional grading','Check links and contradictions before pooling')])
flow(7,'Conditional classification','Read left to right by row. Evidence status and severity have different denominators.',[
('1   Scope','Fix asset, actor, event and date'),('2   Gate','Does the evidence meet an anchor?'),('3a   No','Return NE and a missing fact'),('3b   Yes','Estimate conditional grades 0 to 3'),('4   Check','Confirm dates, attribution and polarity'),('5   Release','Emit a supported state or request review')])
flow(8,'Evidence verification','A citation can exist without supporting the financial conclusion.',[
('1   Retrieve','Use the supplied document only'),('2   Resolve','Validate sentence IDs and exact spans'),('3   Attribute','Identify actor, asset and exposed party'),('4   Connect','Require a stated economic channel'),('5   Challenge','Inspect exceptions and counterevidence'),('6   Audit','Blind human support assessment')])
flow(9,'Selective prediction','Review is an action. NE is an evidence state.',[
('Eligible','Document and schema both valid'),('Unavailable','Missing source or invalid output'),('Supported NE','No qualifying economic anchor'),('Supported grade','Evidence supports one of four levels'),('Review','Material unresolved conflict or low confidence'),('Report','Coverage, conditional loss and overall yield')])
flow(10,'Six architectures for controlled comparison','No V5 model has been run. Letters refer to design alternatives.',[
('A   Separate gate','Detect, then grade active windows'),('B   Evidence first','Collect minimal evidence before grading'),('C   Verify','Add independent challenge and review'),('D   Hybrid','Apply frozen rules after extraction'),('E   Retrieval and entailment','Rank passages and test each claim'),('F   Ordinal','Estimate nested severity thresholds')])
start(11,'Expanding beyond the original 50 documents','The old 50 remain development material. Counts below include only new documents.','SAMPLING PLAN')
v=np.array([50,100,200,500]);base=0
for l,f,c in zip(['Pilot','Validation','External test','Enriched'],[.1,.15,.6,.15],colors):
    a=np.floor(f*v) if f!=.15 else np.floor(f*v)
    if l=='Enriched':a=v-base
    b=ax.barh(['100 total','150 total','250 total','550 total'],a,left=base,color=c,label=l)
    base=base+a
ax.legend(ncol=4,loc='upper center',bbox_to_anchor=(.5,-.09),frameon=False);end()
flow(12,'Validation by event family','Each family stays within a single split across issuers, assets and document versions.',[
('1   Register','Freeze sources and eligibility'),('2   Deduplicate','Group events, revisions and translations'),('3   Develop','Use E2 and the pilot to specify anchors'),('4   Validate','Choose thresholds and lock code'),('5   Test once','Compare on untouched families'),('6   Report','Separate representative and enriched panels')])
flow(13,'Ablation design','E3 identifiers are local. Compare cumulative steps and single-component removals.',[
('A0   Baseline','Frozen V4-B2'),('A1–A2   Order','Split the gate and extract evidence first'),('A3   Mechanism','Require an explicit economic link'),('A4–A5   Safety checks','Verify support and permit review'),('A6–A7   Aggregation','Add rules and compare pooling policies'),('A8   Full design','Compare at matched token and call budgets')])
start(14,'Estimated compute for V5-B','Three models   •   A100 historical assumptions   •   Includes loading and a 25% allowance.','SCENARIO PROJECTION')
v=pd.read_csv(T/'budget.csv').query("documents>=50 and models==3 and architecture=='B' and gpu=='A100'")
for j,k in enumerate(['low','central','high']):
    a=v[v.scenario==k];ax.plot(a.documents,a.hours,'o-',color=['#287c71','#6151a4','#b45225'][j],label=k.title())
ax.set_ylabel('GPU hours');ax.set_xlabel('New documents');ax.legend(frameon=False);ax.set_xticks([50,100,200,500]);end()
flow(15,'A future test of incremental forecasting value','BTCUSDT, ETHUSDT, BNBUSDT and SOLUSDT require asset-specific evidence.',[
('1   Timestamp','Record first verified availability in UTC'),('2   Align','Exclude later revisions and future text'),('3   Encode','Separate grades, evidence and missingness'),('4   Combine','Join lagged text with market observations'),('5   Compare','Market-only versus augmented forecasts'),('6   Evaluate','Rolling volatility loss and VaR exceptions')],'FUTURE STUDY')
