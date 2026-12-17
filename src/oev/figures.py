"""Vector design plates. All curves and counts are schematic or configuration values."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as P
import numpy as np,json
from pathlib import Path
from scipy.special import expit
mpl.rcParams.update({'pdf.fonttype':42,'svg.fonttype':'none','font.family':'DejaVu Sans','svg.hashsalt':'oev'})
navy='#102f48';teal='#006d70';rust='#a74420';gray='#45647b';pale='#e1f3ed'
def label(x,y,s,size=11,c=navy,w='normal',ha='center'):
    texts.append(ax.text(x,y,s,fontsize=size,color=c,ha=ha,va='center',weight=w,linespacing=1.4))
def box(x,y,s,width=2.55,height=.84,dark=False):
    ax.add_patch(P.FancyBboxPatch((x-width/2,y-height/2),width,height,boxstyle='round,pad=.02,rounding_size=.08',lw=1,edgecolor=teal,facecolor=teal if dark else pale))
    label(x,y,s,10,'white' if dark else navy,'bold')
def arrow(x,y,u,v):
    ax.annotate('',(u,v),(x,y),arrowprops=dict(arrowstyle='-|>',color=gray,lw=1.5,mutation_scale=13))
def row(y,L):
    xs=np.linspace(1.7,10.3,4)
    for j,(x,t) in enumerate(zip(xs,L)):
        box(x,y,t,2.36,.93,j==3)
        if j:arrow(xs[j-1]+1.2,y,x-1.2,y)
def plot(x,y,width,h,xx,yy):
    ax.plot([x,x,x+width],[y+h,y,y],color=gray,lw=1.1)
    ax.plot(x+width*xx,y+h*yy,color=teal,lw=3)
titles=['Research design','Screening the candidate frame','Calendar and permitted uses','Ten frozen checkpoints','Conditional evidence verifier','Evidence and severity','When the system defers','Temperature scaling','Paired comparisons','Prospective integration with VaR']
notes=['Each stage uses a distinct role for the data.','Manual review precedes assignment to any evaluation panel.','Historical reserves stay closed. Family overlap requires editorial review.','Parameter totals from publisher metadata. Hardware estimates exclude cache and runtime overhead.','Products are computed within one episode before pooling.','NE is outside the ordinal scale. A missing output is a failure.','Illustrative gate at 0.50 with a 0.10 margin. Other grade boundaries also require review.','The same positive temperature is used for each conditional logit.','All five dimensions travel together in each resampled family.','Only documents with verifiable availability before the forecast cutoff may enter.']
meta=json.load(open('protocol/oev/models.json'))
for i,(title,note) in enumerate(zip(titles,notes),1):
    texts=[];fig=plt.figure(figsize=(12,4.65));ax=fig.add_axes([0,0,1,1],xlim=(0,12),ylim=(0,4.65));ax.axis('off')
    label(.44,4.33,f'BTC    /    METHODS     {i:02}      •      DESIGN',10,teal,'bold','left')
    label(.43,3.88,title,20,navy,'bold','left')
    ax.plot([.44,11.56],[3.55]*2,color='#becfd8');label(.45,.30,note,10,gray,'normal','left')
    if i in (1,2,3,5,9,10):
        lanes={1:[['News archive','Screening','Calibration','Locked panels'],['M1–M10','Selection by S','OEV on winner','Confirmation']],
          2:[['Source URL','English body','Version hash','Rights check'],['BTC linkage','Prior exposure','Event clusters','Editorial review']],
          3:[['D0','D1','D2','D3'],['Development','Calibration','Selection','Confirmation']],
          5:[['Sentence IDs','Literal match','Feature vector','Four logits'],['Temperature','Conflict check','Cumulative scores','Episode maximum']],
          9:[['D2 families','Ten candidates','45 differences','Holm adjustment'],['D3 families','Frozen winner','With vs without','Paired interval']],
          10:[['UTC availability','Lagged signals','GARCH-X','Tail quantile'],['Rolling origins','Baseline VaR','Quantile loss','Coverage tests']]}
        a,b=lanes[i];row(2.76,a);row(1.31,b)
        if i==3:
            for x in np.linspace(1.7,10.3,4):arrow(x,2.28,x,1.8)
    if i==4:
        for j,r in enumerate(meta):
            x=.46+5.7*(j//5);y=3.17-.535*(j%5)
            label(x,y,r['candidate'],10,teal,'bold','left');label(x+.54,y,r['family'],10,navy,'normal','left')
            w=r['parameters']/1e9
            ax.barh(y,w*.23,left=x+1.91,height=.145,color=teal if not r['gated'] else rust)
            label(x+4.22,y,f'{w:.2f} B',10,navy,'normal','left')
        label(6,.65,'Teal = tokenizer tested      /      Rust = restricted access',9,gray)
    if i==6:
        box(1.85,2,'Valid episode?');arrow(3.2,2,4.3,2);box(5.64,2,'Evidence gate')
        for y,t in [(2.94,'Absent   •   NE'),(2,'Uncertain   •   review'),(1.06,'Present   •   0 – 3')]:
            arrow(7,2,8.25,y);box(9.88,y,t,3.1,.69,y==1.06)
    if i==7:
        for l,r,c,t in [(0,.4,navy,'NE + reason'),(.4,.6,rust,'Review'),(.6,1,teal,'Check severity')]:
            ax.add_patch(P.Rectangle((1+10*l,1.82),10*(r-l),.81,color=c))
            label(1+5*(l+r),2.22,t,12,'white','bold')
        for a in [0,.4,.5,.6,1]:label(1+10*a,1.56,str(a),10)
        label(6,.94,'Cumulative support score',11,gray)
    if i==8:
        t=np.linspace(0,1,150)
        for j,T in enumerate([.5,1,2]):
            x=1+3.75*j;plot(x,1,2.65,1.92,t,expit((t*8-4)/T));label(x+1.33,3.18,f'T = {T}',12,teal,'bold')
            label(x-.17,2.9,'1',9);label(x-.17,1,'0',9);label(x+1.33,.73,'Logit   −4 to 4',9,gray)
    fig.canvas.draw()
    for t in texts:assert fig.bbox.contains(*t.get_window_extent().get_points()[0]) and fig.bbox.contains(*t.get_window_extent().get_points()[1])
    for ext in ('svg','pdf'):
        path=Path('jbook/figures' if ext=='svg' else 'paper/figures')/f'oev_{i:02}.{ext}'
        fig.savefig(path,metadata={'Date':None} if ext=='svg' else {'CreationDate':None})
    plt.close(fig)
