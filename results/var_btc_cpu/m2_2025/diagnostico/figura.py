import pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#18334c','axes.labelcolor':'#203855',
 'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,
 'xtick.color':'#46617a','ytick.color':'#34536a','svg.hashsalt':'diag','svg.fonttype':'none'})
d=pd.read_csv('mensual.csv').query('alfa==0.05')
c=pd.read_csv('cruces.csv').query('mes>0')
fig,axes=plt.subplots(3,1,figsize=(11,7.2),sharex=True,gridspec_kw={'height_ratios':[1.5,1.15,1]})
fig.subplots_adjust(left=.07,right=.96,top=.795,bottom=.14,hspace=.46)
fig.text(.05,.93,'Bitcoin   /   Cuándo falló M2 en 2025',weight='bold',size=18)
fig.text(.05,.875,'Las excepciones se concentraron en octubre y noviembre. Los cruces ocurrieron en febrero y septiembre.',size=11)
x=d.mes
for ax in axes:
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#e3ebf0')
    ax.tick_params(length=0,pad=6)
    ax.set_xlim(.45,12.55)
a,b,g=axes
a.set_title('Excepciones mensuales del VaR al 95 %',loc='left',weight='bold',size=11)
a.bar(x-.18,d.exc_M1,width=.35,color='#25758a',label='M1')
a.bar(x+.18,d.exc_M2,width=.35,color='#bd4f25',label='M2')
a.set_ylim(0,12)
a.set_yticks([0,3,6,9,12])
a.legend(ncol=2,frameon=False,loc='upper left')
b.set_title('Pérdida acumulada del mes al 95 %  ·  M2 menos M1',loc='left',weight='bold',size=11)
b.axhline(0,color='#556576',lw=1)
b.bar(x,d.diferencia,color=np.where(d.diferencia>0,'#bd4f25','#25758a'),width=.59)
b.set_yticks([0,3,6])
g.set_title('Días con cuantiles invertidos en M2',loc='left',weight='bold',size=11)
g.bar(x,c.cruces,width=.59,color='#69539b')
g.set_yticks([0,4,8])
g.set_xticks(x,'Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic'.split())
fig.text(.055,.036,'Una diferencia positiva indica mayor pérdida de M2. Un cruce ocurre cuando el cuantil del 1 % supera al del 5 %.',size=10)
fig.savefig('diagnostico.svg',metadata={'Date':None})
fig.savefig('vista.png',dpi=77)
