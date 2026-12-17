"""Vector figures, no private document input."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np,pandas as pd
from .design import OUT
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'oev2','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
C=['#143454','#00695d','#a3411e','#604980','#486580','#71364d']
m=pd.read_csv(OUT/'metrics.csv').query('n==800')
b=m.query('mode=="base"')
def get(t):return pd.read_csv(OUT/(t+'.csv'))
def line(a,key,x,y):
    for i,(k,z) in enumerate(a.groupby(key)):
        ax.plot(z[x],z[y],color=C[i],marker='o',label=k,lw=2,ms=4)
    ax.legend(frameon=False,fontsize=9,ncol=2)
def boxes(lines):
    ax.set_axis_off()
    for j,row in enumerate(lines):
        for k,s in enumerate(row):
            x=.15+k*.35;y=.8-j*.56
            ax.text(x,y,s,color='white',ha='center',va='center',weight='bold',bbox=dict(boxstyle='round,pad=.8',fc=C[j],ec='none'))
            if k<2:ax.annotate('',(x+.245,y),(x+.105,y),arrowprops=dict(arrowstyle='->',color=C[0],lw=1.7))
    ax.annotate('',(.15,.39),(.85,.66),arrowprops=dict(arrowstyle='->',color=C[4],lw=1.7))
def pct():ax.yaxis.set_major_formatter(PercentFormatter(1))
def bars(labels,values):
    x=ax.bar(labels,values,color=C[:len(values)],width=.58)
    ax.bar_label(x,padding=4);ax.set_ylim(0,max(values)*1.2)
titles=[
('Where records leave the screening process','977 captures. Each record appears in exactly one category.'),
('Event graph at three linkage thresholds','Edges represent aggregation, not confirmed economic equivalence. The last step uses a warning graph.'),
('Source concentration after screening','A source shift coincides with the calendar boundary.'),
('Financial terms across 412 representatives','Overlapping lexical cues. A missing cue is not an NE label.'),
('Three independent panels within a 300-family pilot','Illustrative allocation only. Event overlap invalidates assignment.'),
('Time required for 300 documents','Includes episode work. The last three plans audit 20%. Adjudication and translation are additional.'),
('From episode probabilities to a review decision','The calibrated model is shared with V1. Its decision rule changes.'),
('Accuracy gains and numeric evidence losses','Matched coverage of 70%. Numeric hit rate counts every numeric reference in the denominator.'),
('Risk among accepted decisions','Base scenario. Confidence sorting uses no test labels. Lower risk is preferable.'),
('Calibration of the most probable class','Base scenario. V1 and V2 use identical probabilities. Only bins with at least 50 cases are shown.'),
('Evidence prevalence changes the comparison','Accuracy among accepted cases at 70% coverage.'),
('Apparent power under sparse support','Single D3 pair. Five-point advantage. Null rejection exceeds the target in small samples.'),
('CPU decision time and retained cases','Native policies. Times exclude training, document retrieval and transformer inference.'),
('A future paired comparison on fresh events','Freeze the selected base before D3. Both branches use identical proposals.'),
('Connecting evidence to a future tail forecast','The original information set must be observable at forecast time. No backtest has been run here.')]
for i,(title,note) in enumerate(titles,1):
    fig=plt.figure(figsize=(10,5));ax=fig.add_axes([.105,.205,.85,.545])
    typ='DOCUMENT AUDIT' if i<=4 else 'PROPOSED DESIGN' if i in [5,7,14,15] else 'WORKLOAD SCENARIO' if i==6 else 'SYNTHETIC EXPERIMENT'
    fig.text(.05,.927,f'BITCOIN      /      OEV    {i:02}      /      '+typ,color=C[1],weight='bold')
    fig.text(.05,.815,title,color=C[0],weight='bold',fontsize=17);fig.text(.05,.047,note,fontsize=9,color=C[0])
    ax.set_axisbelow(True);ax.grid(axis='y',color='#dde5e9')
    if i==1:bars(['Text or date','Weak link','Related','Flagged groups','Provisional'],[68,74,423,408,4])
    if i==2:
        ax.set_axis_off()
        for j,(x,y,txt) in enumerate([(.13,.5,'835\nrecords'),(.5,.5,'412\ngroups'),(.86,.5,'260\ncomponents')]):
            ax.text(x,y,txt,ha='center',va='center',weight='bold',color='white',bbox=dict(boxstyle='circle,pad=1',fc=C[j],ec='none'))
            if j:ax.annotate('',(x-.105,y),(x-.26,y),arrowprops=dict(arrowstyle='->',color=C[0],lw=2))
        ax.text(.31,.8,'Text or docket',ha='center');ax.text(.68,.8,'Potential links',ha='center')
        ax.text(.5,.07,'77 groups split under complete linkage     •     188 have external links',ha='center')
    if i==3:
        t=pd.read_csv('results/feasibility/calendar.csv')
        a=t.groupby([np.where(t.year<2023,'Through 2022','2023–2026'),'collection']).representatives.sum().unstack(fill_value=0).sort_index(ascending=False)
        a.div(a.sum(1),axis=0).plot.bar(stacked=True,ax=ax,color=C[:2],rot=0);pct();ax.legend(['Federal Register','Optech'],loc='upper center',bbox_to_anchor=(.5,1.14),ncol=2,frameon=False)
    if i==4:bars(['Market','Credit','Liquidity','Regulation','Uncertainty','No cue'],[127,221,192,216,62,52])
    if i==5:
        ax.set_axis_off()
        for j,(start,n,t) in enumerate([(0,60,'Fit'),(60,20,'Tune'),(80,20,'Cal.'),(100,100,'D2 selection'),(200,100,'D3 test')]):
            ax.barh([0],[n],left=start,height=.38,color=C[j]);ax.text(start+n/2,0,t+'\n'+str(n),color='white',ha='center',va='center',weight='bold',fontsize=9)
        ax.set_ylim(-.5,.5);ax.text(50,.27,'Development',ha='center');ax.text(200,.27,'Separate evaluation families',ha='center')
    if i==6:bars(['Double','Full + audit','Episode + audit','Retrieve + audit'],get('hours').query('n==300').total.round(1).tolist());ax.set_ylabel('Hours')
    if i==7:boxes([['Episode\n+ source','Conditional\nprobabilities','Calibrated\nproducts'],['Maximum\nper threshold','Modal mass\n+ confidence','Review or\ncited decision']])
    if i==8:
        d=b.query('setting=="matched" and model in ("V1","V2")')
        for j,r in enumerate(d.itertuples()):ax.bar(np.arange(3)+.32*j,[r.accuracy,r.ne_hit,r.grade_hit],width=.3,label=r.model,color=C[j])
        ax.set_xticks(np.arange(3)+.16,['Accepted accuracy','NE hit rate','Numeric hit rate']);ax.legend(frameon=False);pct()
    if i==9:
        line(get('curves').query('model in ("V1","V2","CORN","CLM-logit")'),'model','fraction','risk');pct();ax.set_xlabel('Coverage');ax.xaxis.set_major_formatter(PercentFormatter(1))
    if i==10:
        a=get('bins').query('nobs>=50 and model in ("V2","CORN","CLM-logit")').copy()
        a['accuracy']=a.correct/a.nobs;a['confidence']/=a.nobs
        ax.plot([.2,1],[.2,1],color='gray',lw=1);line(a,'model','confidence','accuracy');ax.set_xlabel('Confidence');ax.set_ylabel('Accuracy')
    if i==11:
        a=m.query('setting=="matched" and mode in ("high_NE","low_NE","balanced","base") and model in ("V1","V2")').sort_values('NE')
        line(a,'model','NE','accuracy');pct();ax.set_xlabel('Proportion of NE references');ax.xaxis.set_major_formatter(PercentFormatter(1))
    if i==12:
        a=get('sensitivity').query('scenario=="scarce" and gain==.05');line(a,'scheme','n','D3power');pct();ax.set_xlabel('Families in D3')
    if i==13:
        for j,r in enumerate(b.query('setting=="native"').itertuples()):
            ax.scatter(r.ms1000,r.coverage,s=75,color=C[j],label=r.model)
        ax.set_ylim(.3,1.08);ax.set_xlabel('Milliseconds per 1,000 cases');pct();ax.legend(frameon=False,ncol=2,fontsize=9,loc='lower left')
    if i==14:boxes([['D2\ncomparison','Freeze base\nand verifier','D3 cached\nproposals'],['Direct and\nverified outputs','Paired score\ndifferences','Family-level\nuncertainty']])
    if i==15:boxes([['UTC release\ntime','Eligibility\nat origin','Five signals\n+ masks'],['Lagged risk\nvariables','Rolling quantile\nforecast','Coverage and\nindependence']])
    for suffix,path in [('pdf','paper'),('svg','jbook')]:
        fig.savefig(f'{path}/figures/oev2_{i:02}.{suffix}',metadata={'CreationDate':None} if suffix=='pdf' else {'Date':None})
    plt.close(fig)
