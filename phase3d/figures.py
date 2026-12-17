"""Render the ten design plates from public tables only."""
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.patches import FancyBboxPatch
from pathlib import Path
import pandas as pd,numpy as np
O=Path('results/phase3d');F=O/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#93a4b6','text.color':'#18334a','axes.labelcolor':'#18334a','axes.titleweight':'bold','pdf.fonttype':42,'svg.fonttype':'none','axes.axisbelow':True})
c=['#b9cbdc','#99d9c3','#89b7eb','#f5c18c','#e9a3af']
ink=['#36799f','#c5684f','#487f70','#8065a6','#994c73']
def get(s):return pd.read_csv(O/(s+'.csv'))
def start(i,title,x='',y=''):
 global fig,ax,num
 num=i;fig,ax=plt.subplots(figsize=(7.4,4.1),layout='constrained')
 ax.set(xlabel=x,ylabel=y);ax.set_title(title,pad=14,loc='left',fontsize=14)
 ax.grid(axis='y',color='#e0e8ef',lw=.7)
def end(legend=0,pct=False):
 if pct:ax.yaxis.set_major_formatter(PercentFormatter(1,0))
 if legend:ax.legend(ncol=legend,loc='upper center',bbox_to_anchor=(.5,-.21),frameon=False,fontsize=9)
 for ext in ['pdf','svg','png']:fig.savefig(F/f'F{num:02}.{ext}',dpi=600)
 plt.close(fig)
def line(x,y,j,s):ax.plot(x,y,'o-',lw=2,ms=4,color=ink[j],label=s)
d=get('T01_D1').set_index('dim');d.columns=['NE','0','1','2','3']
start(1,'Adjudicated reference by dimension','Financial dimension','Documents')
d.plot.bar(ax=ax,stacked=True,color=c,rot=0,width=.7,legend=False);ax.set_xlabel('Financial dimension')
for a in ax.containers:ax.bar_label(a,labels=[int(v) if v>=4 else '' for v in a.datavalues],label_type='center')
end(5)
start(2,'Numerical evidence in D1','Financial dimension','Share of 50 documents')
b=ax.bar(d.index,1-d.NE/50,color=c[2]);ax.bar_label(b,labels=[f'{50-n}/50' for n in d.NE],padding=4)
ax.set_ylim(0,1.03);end(pct=True)
start(3,'Support in all five dimensions','Independent families','Lower bound on probability')
for i,p in enumerate([.01,.02,.05,.1,.3]):
 a=get('T03_coverage').query('p==@p and n<=700');line(a.n,a.S_lower,i,f'{p:.0%}')
ax.axhline(.95,color='grey',ls=':');end(5,True)
start(4,'Families for 95% joint assurance','Numerical prevalence per dimension','Required families (log scale)')
for i,k in enumerate([1,5,10,20,50]):
 a=get('T04_minima').query('k==@k');line(a.p,a.all5_bound95,i,f'k = {k}')
ax.set_yscale('log');ax.xaxis.set_major_formatter(PercentFormatter(1,0));end(5)
z=get('power_summary')
start(5,'Prospective power at 30% numerical prevalence','Independent families','Minimum marginal H1 power')
for i,e in enumerate([.03,.05,.1,.15]):
 a=z.query('scenario==0 and effect==@e and families<=1000');line(a.families,a.min_H1,i,f'+{100*e:.0f} pp')
for y in [.8,.9]:ax.axhline(y,ls=':',color='grey')
end(4,True)
for j,title,y,v in [(6,'Survival of all score denominators','Mean lower bound across 10,000 draws','bootlo'),(7,'Precision of the evidence score','Mean 95% Wald half-width','half')]:
 start(j,title,'Independent families',y)
 for i,label in enumerate(['Uniform 30%','M 2%, L 5%','M 2%, L 1%']):
  a=get('T05_power').query('scenario==@i and H==1 and effect==0 and families>=100').groupby('families').mean(numeric_only=True)
  line(a.index,a[v],i,label)
 end(3,True)
start(8,'Projected compute for short-source mixtures','New documents','Colab units')
for i,g in enumerate(['A100','L4']):
 a=get('T09_cost').query("panel=='grid' and gpu==@g and n<=700")
 line(a.n,a.units,i,g);ax.fill_between(a.n.values,a.units_05.values,a.units_95.values,color=ink[i],alpha=.15)
end(2)
def flow(j,title,rows):
 start(j,title);ax.axis('off');ax.set(xlim=(0,1),ylim=(0,1))
 for i,row in enumerate(rows):
  y=.88-.25*i
  for k,label in enumerate(row):
   x=(k+.5)/len(row);w=.92/len(row)
   ax.add_patch(FancyBboxPatch((x-w/2,y-.078),w,.156,boxstyle='round,pad=0.006,rounding_size=.02',edgecolor='none',facecolor=c[i],alpha=.65))
   ax.text(x,y,label,ha='center',va='center',fontsize=10)
   if i<3:
    dst=x if len(rows[i+1])==len(row) else .5
    ax.annotate('',xy=(dst,y-.167),xytext=(x,y-.085),arrowprops=dict(arrowstyle='->',color=ink[0]))
 end()
flow(9,'Discovery audit • observed',[
 ['30 official URLs   /   10 source channels'],['28 rendered captures','2 metadata records only'],['13 provisional blocks   /   2 prior publications identified'],['0 admitted   •   complete provenance and linkage review pending']])
flow(10,'Proposed pilot • subject to feasibility review',[
 ['Freeze the eligible frame and event links   •   keep D1 separate'],['Probability sample\\n100 events'.replace('\\n','\n'),'Rare-event sample\\n50 other events'.replace('\\n','\n')],['40 random second readings','20 random second readings'],['Report separately   •   reassess support, precision and cost before E2']])
