"""Aggregate plots without assignment or annotation data."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
D=Path(__file__).resolve().parents[2]/'results/c3'
def figures():
    x=pd.read_csv(D/'counts.csv')
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none','svg.hashsalt':'1701','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
    for name,topic,title,col in [('period','year','Año de publicación','#166775'),('institutions','source','Organismo emisor','#224375'),('composition','topic','Tema de búsqueda','#8A471B'),('screen',None,'Selección acumulada','#285957')]:
        s=x[x.axis==topic].set_index('category').n
        if topic=='topic':s=s.reindex(list('MCLRU')).rename(index=dict(M='Mercado',C='Crédito',L='Liquidez',R='Regulación',U='Incertidumbre'))
        if not topic:s=pd.Series([x[x.axis=='screen'].n.sum(),75-int(x[x.category=='date'].n.iloc[0]),int(x[x.category=='eligible'].n.iloc[0]),int(x[x.axis=='topic'].n.sum())],index=['Examinadas','En periodo','Elegibles','Seleccionadas'])
        fig,ax=plt.subplots(figsize=(8.4,3.6))
        h=ax.barh(s.index,s.values,color=col,height=.64)
        ax.invert_yaxis();ax.set_xlim(0,max(s)*1.16);ax.bar_label(h,padding=5,fontweight='bold')
        ax.spines[['left','bottom']].set_visible(False);ax.set_axisbelow(True);ax.grid(axis='x',color='#dde6ed')
        ax.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=7));ax.tick_params(length=0,pad=6)
        ax.set_title(title,loc='left',fontweight='bold',pad=15);ax.set_xlabel('Documentos')
        fig.tight_layout()
        for ext in ['svg','pdf']:fig.savefig(D/f'{name}.{ext}',metadata={'Date':None} if ext=='svg' else {'CreationDate':None})
        plt.close(fig)
if __name__=='__main__':figures()
