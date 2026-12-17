import numpy as np,pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from . import OUT
mpl.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'e2-2026','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
C=['#133653','#006656','#9a4023','#543977']
def source(n):return pd.read_csv(OUT/(n+'.csv'))
def flow(items):
    ax.set_axis_off()
    for i,t in enumerate(items):
        x=.14+(i%3)*.36;y=.79-.55*(i//3)
        ax.text(x,y,t,ha='center',va='center',weight='bold',color='white',bbox=dict(boxstyle='round,pad=.7',fc=C[i//3],ec='none'))
        if i%3<2:ax.annotate('',(x+.248,y),(x+.114,y),arrowprops=dict(arrowstyle='->',lw=1.7,color=C[0]))
    ax.annotate('',(.14,.39),(.86,.65),arrowprops=dict(arrowstyle='->',lw=1.4,color=C[0]))
titles=['E2 assessment path','Development and evaluation boundaries','Cross-panel similarity alerts','Publication years in D1','D1 source composition','Input tokens per window','Shared windows across model families','Projected compute units','Separating time and source shifts','Paired and independent inference','Verifying the evidence chain','Future integration with the ordinal verifier']
notes=['Design B is a proposal. No model has produced E2 predictions.','Remove or group linked events before inferring transfer. Do not tune on D1.','Dark cells indicate a review flag. A shared phrase alone does not establish leakage.','The source mix varies over time. D1 contains historical material.','All 17 original documents came from Optech.','Bars show means. Dots show maxima. Only Qwen counts were measured directly.','Each model uses 59 spans per condition. Most documents fit a single window.','Reference lengths with a 25% allowance. L4 is a theoretical alternative only.','Comparisons require shared support in the corresponding evidence strata.','Keep all five dimensions of each event together.','Literal provenance and economic support require different checks.','Prospective only. A fresh holdout is required after developing the verifier.']
concept={1:['Frozen rubric\nand prompts','D1 texts\n50 documents','59 shared\nwindows','Three systems\ntwo conditions','Seal and\ncheck outputs','Compare after\nreference lock'],2:['17 development\nnewsletters','Method\nfreeze','Linkage\nscreen','Family\nadjudication','Masked D1\npilot','Fresh future\nconfirmation'],9:['Optech\n2024 baseline','Later Optech\nwithin source','Time contrast\nif eligible','Agency texts\n2017–2024','Source contrast\nwhere supported','Report remaining\nconfounding'],10:['Same families\ntwo systems','Swap whole\nblocks','Holm across\nplanned tests','Separate panels\nfor transfer','Resample each\npanel separately','Report gap and\nmissing cells'],11:['Episode and\nsegment IDs','Source lookup\nexact text','Independent\nsemantic review','Support or\ncontradiction','Grade and\nrationale','Balanced score\nif estimable'],12:['Frozen systems','Cited\nproposals','Separate verifier\ndevelopment','Calibrated\nordinal heads','Direct versus\nverified outputs','Untouched\nevent families']}
for i,(title,note) in enumerate(zip(titles,notes),1):
    fig=plt.figure(figsize=(10,5));ax=fig.add_axes([.11,.21,.83,.54])
    label='PROPOSAL' if i in concept else 'PLANNING ESTIMATE' if i in (6,7,8) else 'DOCUMENT AUDIT'
    fig.text(.052,.92,f'BITCOIN    /    E2    /    {i:02}     ·     {label}',weight='bold',color=C[1])
    fig.text(.052,.807,title,weight='bold',color=C[0],fontsize=18);fig.text(.052,.04,note,fontsize=9,color=C[0])
    ax.set_axisbelow(True);ax.grid(axis='y',color='#dfe6ec')
    if i in concept:flow(concept[i])
    if i==3:
        a=source('flags').iloc[:,1:].to_numpy().T
        ax.grid(False);ax.imshow(a,cmap=ListedColormap(['#e4ebef',C[0]]),aspect='auto',interpolation='nearest')
        ax.set_xticks([0,9,19,29,39,49],[1,10,20,30,40,50]);ax.set_yticks([0,4,8,12,16],[310,314,318,322,326]);ax.set_xlabel('D1 document');ax.set_ylabel('E1 newsletter')
    if i in (4,5):
        d=source('composition').groupby('year' if i==4 else 'source').n.sum()
        bars=ax.bar(d.index.astype(str),d,color=C[0] if i==4 else [C[1] if k=='OP' else C[0] for k in d.index])
        ax.bar_label(bars,padding=4);ax.set_ylim(0,d.max()*1.2);ax.set_ylabel('Documents')
    if i==6:
        x=np.arange(3)
        for j,(m,t) in enumerate(source('length').groupby('model')):
            a=x+(j-1)*.24
            ax.bar(a,t['mean'],width=.22,color=C[j],label=['Qwen','Llama estimate','Gemma estimate'][j]);ax.scatter(a,t['max'],color=C[j])
        ax.set_xticks(x,t.arm);ax.set_ylim(0,4050);ax.legend(ncol=3,frameon=False);ax.set_ylabel('Input tokens')
    if i==7:
        f=source('windows');z=ax.bar(f.windows.astype(str),f.documents,color=C[0]);ax.bar_label(z,padding=3);ax.set_ylim(0,55);ax.set_xlabel('Windows per document');ax.set_ylabel('Documents')
    if i==8:
        d=source('budget').query('scenario=="reference"')
        for j,(g,t) in enumerate(d.groupby('gpu')):
            z=ax.bar(np.arange(3)+j*.34,t.units,width=.32,color=C[j],label=g);ax.bar_label(z,fmt='%.1f',padding=3)
        ax.set_xticks(np.arange(3)+.17,['A · V4-B2','B · Both V4 arms','C · Add V3.1']);ax.set_ylabel('Estimated units');ax.legend(frameon=False);ax.set_ylim(0,104)
    for root,ext in [('paper','pdf'),('jbook','svg')]:
        fig.savefig(f'{root}/figures/e2_{i:02}.{ext}',metadata={'Date':None} if ext=='svg' else {'CreationDate':None})
    plt.close(fig)
