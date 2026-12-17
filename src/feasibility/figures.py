"""Vector plates from audited metadata or explicitly marked simulations."""
from .power import OUT
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.patches import FancyBboxPatch
import numpy as np,pandas as pd,json
from pathlib import Path
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'feas2026','font.size':10})
N,T,O,V='#163453','#007167','#a0461c','#6f448b'
C=[N,T,O,V]
d=pd.read_csv(OUT/'calendar.csv');s=pd.read_csv(OUT/'simulation.csv');b=pd.read_csv(OUT/'budget.csv')
titles=['Source coverage before and after screening','Calendar composition of provisional groups','Document screening and consolidation','How many records share a text or docket cluster?','Identifying the top system and testing its lead','Power of a single independent paired comparison','Smallest tested gain reaching 80% marginal power','Workload for two complete readings','Compute budget under common decoding assumptions','Inside the ordinal evidence verifier']
notes=['A source is a collection, not a certified independent family.','Years refer to publication. Historic availability remains unverified.','Automated checks leave 412 provisional groups for editorial assessment.','Counts include only records that pass the initial screen. Large clusters require manual review.','Sparse scenario, 100 families and a 0.05 gain. Round two in B covers only three finalists.','Sparse grading, normal approximation and shared draws. The strict bootstrap support rule is additional.','Only 0.05, 0.10 and 0.15 were tested. A dash means that none qualified.','160 words per minute plus ten minutes per form. Episode tagging and adjudication are additional.','100 development, 100 selection and 100 confirmation families. Includes a 25% buffer.','Conceptual design. A literal match alone cannot establish economic support.']
def box(x,y,w,h,txt,fill):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0.008,rounding_size=0.015',fc=fill,ec='none'))
    ax.text(x,y,txt,color='white',ha='center',va='center',weight='bold',fontsize=10)
def arrow(x,y,u,v):
    ax.annotate('',xy=(u,v),xytext=(x,y),arrowprops=dict(arrowstyle='-|>',lw=1.4,color=N))
for i,(title,note) in enumerate(zip(titles,notes),1):
    fig=plt.figure(figsize=(10.5,5.25))
    ax=fig.add_axes([.135,.21,.815,.56])
    for side in ax.spines:ax.spines[side].set_visible(False)
    ax.grid(axis='y',lw=.6,color='#d7e0e5');ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=6,colors=N)
    tag='OBSERVED METADATA' if i<5 else 'MONTE CARLO' if i<8 else 'BUDGET SCENARIO' if i<10 else 'PROPOSED METHOD'
    fig.text(.046,.922,f'BTC    /    FEASIBILITY     {i:02}     •     {tag}',color=T,weight='bold',fontsize=10)
    fig.text(.045,.831,title,color=N,weight='bold',fontsize=17)
    fig.text(.045,.045,note,color=N,fontsize=9)
    if i==1:
        x=np.arange(2)
        for j,(label,z) in enumerate([('Retrieved','retrieved'),('Complete proxy','full'),('Provisional','representatives')]):
            rect=ax.bar(x+(j-1)*.23,[d.loc[d.collection==k,z].sum() for k in ['FR','OP']],width=.21,color=C[j],label=label)
            ax.bar_label(rect,padding=3)
        ax.set_xticks(x,['Federal Register','Bitcoin Optech']);ax.set_ylim(0,870);ax.legend(frameon=False)
    if i==2:
        x=np.arange(2015,2027);cum=np.zeros(len(x))
        for j,name in enumerate(['FR','OP']):
            count=d[d.collection==name].set_index('year').representatives.reindex(x,fill_value=0).values
            ax.bar(x,count,bottom=cum,label=['Federal Register','Bitcoin Optech'][j],color=C[j]);cum+=count
        ax.set_xticks(x);ax.legend(frameon=False,loc='upper left')
    if i==3:
        ax.set_position([.24,.20,.69,.56]);y=np.arange(5)
        z=ax.barh(y,[d.retrieved.sum(),d.full.sum(),d.screen.sum(),d.representatives.sum(),0],color=[N,N,T,T,O],height=.6)
        ax.set_yticks(y,['Retrieved','Complete proxy','BTC screen','Provisional groups','Admitted to D2/D3']);ax.invert_yaxis()
        ax.bar_label(z,padding=6);ax.set_xlim(0,1050);ax.grid(False);ax.set_xticks([])
    if i==4:
        sizes=pd.read_csv(OUT/'sizes.csv');v=sizes['size'].repeat(sizes.groups)
        q=pd.cut(v,[0,1,2,4,9,19,np.inf],labels=['1','2','3–4','5–9','10–19','20+']).value_counts(sort=False)
        bars=ax.bar(q.index.astype(str),q.values,color=[N]+[T]*5)
        ax.bar_label(bars,padding=4);ax.set_ylim(0,q.max()*1.15);ax.set_ylabel('Clusters');ax.set_xlabel('Records per cluster',labelpad=8)
    if i==5:
        t=s.query('scenario=="sparse" and n==100 and effect==.05')
        for j,(key,title2) in enumerate([('support','All strata present'),('correct_unique_selection','Unique top identified'),('power','Lead confirmed')]):
            a=ax.bar(np.arange(4)+.24*(j-1),t[key],.22,color=C[j],label=title2)
            ax.bar_label(a,labels=[f'{100*v:.1f}' for v in t[key]],fontsize=8,padding=3)
        ax.set_xticks(np.arange(4),['A   All pairs','B   Two stages','C   Stratified','D   Two looks']);ax.set_ylim(0,1.25);ax.legend(ncol=3,frameon=False,fontsize=9);ax.yaxis.set_major_formatter(PercentFormatter(1))
    if i==6:
        for j,g in enumerate([.05,.10,.15]):
            a=s.query('scenario=="sparse" and design=="A" and effect==@g')
            ax.plot(a.n,a.D3_power,marker='o',ms=4,lw=2,color=C[j],label=f'Gain {g:.2f}')
        ax.axhline(.8,color='#748897',lw=1);ax.set_xscale('log');ax.set_xticks([50,100,200,300,500,900,1600,2300],['50','100','200','300','500','900','1,600','2,300'])
        ax.set_xlabel('Independent families',labelpad=7);ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(frameon=False,loc='lower right')
    if i==7:
        grid=[50,100,150,200,300,400,700,1200,1600,2300]
        vals=[]
        for typ in 'ABCD3':
            v=[]
            for n in grid:
                t=s[(s.scenario=='sparse')&(s.design==('A' if typ=='3' else typ))&(s.n==n)]
                v.append(t.loc[t['D3_power' if typ=='3' else 'power']>=.8,'effect'].min())
            vals.append(v)
        for y,line in enumerate(vals):
            for x,a in enumerate(line):
                ax.add_patch(plt.Rectangle((x-.48,y-.46),.96,.92,color={.05:T,.10:N,.15:V}.get(a,'#e8eef1')))
                ax.text(x,y,'—' if np.isnan(a) else f'{a:.2f}',ha='center',va='center',color=N if np.isnan(a) else 'white')
        ax.set_xlim(-.5,len(grid)-.5);ax.set_ylim(4.5,-.5);ax.grid(False);ax.set_xticks(range(len(grid)),grid);ax.set_yticks(range(5),['D2  A','D2  B','D2  C','D2  D','D3']);ax.set_xlabel('Families per stage',labelpad=7)
    if i==8:
        for j,row in pd.read_csv(OUT/'length.csv').iterrows():
            x=np.arange(50,301,5);ax.plot(x,x*2*row.minutes/60,lw=2.5,color=C[j],label={'FR':'Federal Register','OP':'Optech','mixed':'Current mix'}[row.collection])
        ax.set_ylabel('Person-hours');ax.set_xlabel('New documents',labelpad=7);ax.legend(frameon=False)
    if i==9:
        a=b.query('scope=="whole" and n==100 and bits==16')
        for j,name in enumerate(['A100','L4']):
            y=a[a.gpu==name].CU_buffer
            z=ax.bar(np.arange(4)+.33*(j-.5),y,width=.31,color=C[j],label=name)
            ax.bar_label(z,fmt='%.0f',padding=3)
        ax.set_ylim(0,1200);ax.set_ylabel('Illustrative compute units');ax.set_xticks(range(4),['A   All pairs','B   Full two stages','C   Stratified','D   Maximum']);ax.legend(ncol=2,frameon=False)
    if i==10:
        ax.set_position([.035,.135,.93,.63]);ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
        for j,t in enumerate(['Episode + IDs','Check literal\nprovenance','Shared hidden\nrepresentation','Conditional\nlogits 0–3']):
            x=.125+.25*j;box(x,.84,.195,.18,t,N)
            if j:arrow(x-.14,.84,x-.11,.84)
        for j,t in enumerate(['Threshold\nmargin','Max per grade\nacross episodes','Products within\none episode','Temperature +\nconflict penalty']):
            x=.125+.25*j;box(x,.49,.195,.18,t,T)
            if j:arrow(x-.11,.49,x-.14,.49)
        arrow(.875,.735,.875,.60)
        for x,t,c in [(.125,'NE + reason',N),(.465,'Review',O),(.805,'Grade + source',N)]:
            arrow(.125,.38,x,.225);box(x,.114,.22,.18,t,c)
    for ext,root in [('svg','jbook'),('pdf','paper')]:
        fig.savefig(f'{root}/figures/feas_{i:02}.'+ext,metadata={'Date':None} if ext=='svg' else {'CreationDate':None})
    plt.close(fig)
