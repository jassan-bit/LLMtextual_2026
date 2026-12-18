"""Figura SVG derivada únicamente de tablas agregadas."""
import pandas as pd
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path('lexico_2025')
cov=pd.read_csv(root/'cobertura.csv').query("grupo=='periodo'").groupby('dimension').con_senal.sum()
df=pd.read_csv(root/'ganancias.csv').query("base=='M1' and ampliado=='M1-D'")
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'btc'})
fig,(a,b)=plt.subplots(1,2,figsize=(11.4,3.65),gridspec_kw={'width_ratios':[1,1.25]})
fig.subplots_adjust(left=.13,right=.97,top=.77,bottom=.24,wspace=.45)
fig.text(.025,.91,'Bitcoin headlines and one-day VaR',fontsize=16,weight='bold',color='#102f43')
for ax in (a,b):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6)
    ax.grid(axis='x',color='#e0e7e8',zorder=0)
    ax.set_axisbelow(True)
a.set_title('Headlines with a dictionary match',loc='left',fontsize=11,weight='bold',pad=12)
v=cov.loc[list('MULCR')]*100/5922
a.barh(range(5),v,color='#167e78',height=.53)
a.set_yticks(range(5),['Market','Uncertainty','Liquidity','Credit','Regulation'])
a.invert_yaxis()
a.set_xlim(0,33)
for i,k in enumerate(v):a.text(k+.7,i,f'{k:.2f}%',va='center',fontsize=9)
a.set_xlabel('Share of 5,922 headlines (%)')
b.set_title('Quantile loss reduction vs. M1',loc='left',fontsize=11,weight='bold',pad=12)
b.axvline(0,color='#102f43',ls='--')
for i,row in enumerate(df.itertuples()):
    x=row.ganancia_pct
    b.errorbar(x,i,xerr=[[x-row.inferior],[row.superior-x]],fmt='o',color='#116c69' if x>0 else '#b34c32',capsize=5,lw=2)
    b.annotate(f'{x:+.2f}%',(x,i),xytext=(0,12),textcoords='offset points',ha='center',weight='bold')
b.set_yticks([0,1],['95% VaR','99% VaR'])
b.set_ylim(1.5,-.65)
b.set_xlabel('Gain (%)    ·    Positive values favor M1-D')
fig.text(.025,.025,'Media Cloud   /   BTCUSDT     •     365 daily forecasts in 2025     •     95% paired block bootstrap intervals, 14-day blocks',fontsize=9,color='#435f73')
fig.savefig(root/'comparacion.svg',metadata={'Date':None})
