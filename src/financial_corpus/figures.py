"""Generate the 12 development exhibits from the audited snapshot."""
from pathlib import Path
import pandas as pd,numpy as np,matplotlib.pyplot as plt
D=Path('results/financial_corpus')
F=D/'figures';F.mkdir(exist_ok=True)
s=pd.read_csv(D/'support.csv')
x=pd.read_csv(D/'funnel.csv')
p=pd.read_csv(D/'power_S.csv')
teal='#006D68';blue='#193858';rust='#A94226'
plt.rcParams.update({'font.size':11,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'text.color':blue,'axes.labelcolor':blue})
def save(i,title,foot):
    f=plt.gcf();f.suptitle(title,weight='bold',fontsize=15,x=.05,ha='left')
    f.text(.05,.03,foot,fontsize=9);f.tight_layout(rect=[.03,.08,.99,.96])
    for ext in ['pdf','svg']:f.savefig(F/f'c2_{i:02}.{ext}')
    plt.close()
def bars(i,t,labels,values,foot):
    f,ax=plt.subplots(figsize=(8,3.4));b=ax.barh(labels,values,color=[blue,teal,rust,blue,teal])
    ax.invert_yaxis();ax.set_xlim(0,max(values)*1.22);ax.bar_label(b,padding=5);ax.set_xticks([])
    save(i,t,foot)
def flow(i,title,labels,foot):
    f,ax=plt.subplots(figsize=(9,2.45));ax.axis('off')
    for j,label in enumerate(labels):
        ax.text(.125+.25*j,.53,label,ha='center',va='center',bbox=dict(boxstyle='round,pad=.65',fc=teal if j%2 else blue,ec='none'),color='white')
        if j<3:ax.text(.25+.25*j,.53,'→',ha='center',va='center',fontsize=16)
    save(i,title,foot)
flow(1,'Historical inventory',['135,940\nversions','815 permitted\nfull texts','224 unique\nEnglish stories','189 with\ntimed capture'],'Capture is required for forecasting. The retrospective exercise follows a separate path.')
bars(2,'Records screened by source',['CDA metadata','DOJ full text'],x.groupby('fuente_id')['count'].sum().values,'Local screening set only. The seven external leads are tracked separately.')
y=x.pivot_table(index='year',columns='fuente_id',values='count',aggfunc='sum')
y.plot.bar(stacked=True,color=[blue,teal],rot=0,figsize=(8,3.5));plt.ylabel('Screened records');plt.xlabel('');save(3,'Publication year of screened records','Reported date, without a historical timestamp requirement.')
flow(4,'Retrospective screening',['384 records','24 full texts','16 case groups','13 retained'],'Eight additional stories covered overlapping cases. Three cases had incidental BTC links.')
bars(5,'Duplicate checks in the local screen',['Unique story IDs','Distinct normalized inputs','Similarity groups'],[384,384,383],'Title comparisons for metadata, body comparisons for DOJ. Similarity does not identify an event.')
bars(6,'From releases to provisional event families',['DOJ releases','Case groups','Eligible representatives'],[24,16,13],'An editorial case key links different stages of the same proceeding.')
bars(7,'Gradable decisions by dimension · D1, first seven',['Market','Counterparty','Liquidity','Regulatory','Uncertainty'],s.iloc[2,:5].values.astype(int),'Reader A only. Each dimension has seven decisions.')
bars(8,'Observed support out of five labels',['D0 · 17 newsletters','D1 · 7 newsletters'],[2,2],'Both blocks contain only insufficient evidence and grade one. The expansion remains unlabelled.')
bars(9,'Label support · D1, first seven',['Insufficient','Stable','Low','Moderate','High'],s.iloc[:,:5].sum(1).values,'35 decisions from one reader. Insufficient evidence lies outside the ordinal scale.')
f,ax=plt.subplots(figsize=(8,4.2))
for j,(key,z) in enumerate(p.query('gain==0.05 and tests==14').groupby(['scenario','shared'])):
 ax.plot(z.n,z.rate,marker=['o','s','^','D'][j],color=[blue,teal,rust,'#774A8E'][j],label=f'{key[0]} · shared draw {key[1]}')
ax.axhline(.8,color='#999',lw=1);ax.set_ylim(0,1.03);ax.set_xlabel('Family units');ax.set_ylabel('Pass frequency');ax.legend(fontsize=8,frameon=False,ncol=2)
save(10,'Paired score simulation · assumed gain 0.05','2,000 replicates per point. Single contrast at 0.05/14. Undefined panels count as failures.')
bars(11,'Insufficient evidence · percent of decisions',['D0 · A','D1 first block · A'],[72.94,71.43],'Separate denominators of 85 and 35. The annual issue can revisit earlier stories.')
flow(12,'Reading and adjudication design',['Source and\nversion check','Separate\nreader packets','Seal A and B\nindependently','Adjudicate\ndisagreements'],'Reader B has not been appointed. Adjudication remains prospective.')
