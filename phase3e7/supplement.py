"""Supplementary charts from public aggregates."""
exec(open('phase3e7/figures.py').read().split("d=pd.read_csv")[0])
p=Path('results/phase3e7')
x=['3E.4','3E.5','3E.6','3E.7']
f,a,b,c,e=canvas('Bitcoin  /  Diversity and screening','Publisher location is a proxy for institutional origin. It does not locate a transaction.')
lines(a,'A    DOJ share of admitted families (%)',['DOJ'],x,[[100,89.19,91.23,78.79]])
a.set_ylim(0,110)
lines(b,'B    Inventory diversity',['Effective (1/HHI)','Effective (exp H)','Entropy (nats)'],x,[[5.387,5.465,5.938,7.258],[9.465,9.796,11.58,13.878],[2.248,2.282,2.449,2.630]])
bar(c,'C    Eligible publisher locations',['US','Australia','UK'],[63,2,1])
bar(e,'D    Eligible document types',['Releases','News','Speech','Statement'],[63,1,1,1])
save(f,'context')
f,a,b,c,e=canvas('Bitcoin  /  Separate academic screen','The 94 papers are outside the event counts. Figures and tables require individual review.')
q=pd.read_csv(p/'academic.csv');z=q[q.mention]
bar(a,'A    Academic search',['Located','XML files','Licence verified','BTC in body'],[344,len(q),sum(q.license!='unknown'),len(z)])
bar(b,'B    Terms in article bodies',list('MCLRU')+['Continuity'],z[list('MCLRU')+['continuity']].astype(bool).sum())
bar(c,'C    Presentation format',['Figures / tables','Neither'],[(z.media>0).sum(),(z.media==0).sum()])
bar(e,'D    Institutional records on hold',['Carried over','Added','Total'],[86,15,101])
save(f,'academic')

