"""Supplementary aggregate figures. No individual links."""
exec(open('phase3e6/plots.py').read().split("d=pd.read_csv")[0])
d=pd.read_csv(p/'coverage.csv')
f,a,b,c,e=canvas('Bitcoin  /  Publisher mix and scope','Publisher regions describe institutions. They cannot be used as event locations.')
bar(a,'A    Inventory by publisher region',['US','UK','LU/US','Global','CA','Jersey/UK'],[325,43,22,18,16,12])
bar(b,'B    UK additions by genre',['Speech','Press release','News','Research'],[9,4,3,2])
lines(c,'C    Inventory diversity',['Effective (1/HHI)','Effective (exp H)','Entropy (nats)'],['3E.4','3E.5','3E.6'],[[5.387,5.465,5.938],[9.465,9.796,11.58],[2.248,2.282,2.449]])
lines(e,'D    DOJ share of eligible events (%)',['DOJ'],['3E.4','3E.5','3E.6'],[[100,89.19,91.23]])
e.set_ylim(0,105)
save(f,'scope')
f,a,b,c,e=canvas('Bitcoin  /  Event overlap and unresolved checks','Family names and record identifiers are suppressed. Panel A shows only new secondary exclusions.')
for i,size in enumerate([4,2,2,2,2,2]):
 a.scatter(i,1,s=82,color=green)
 for dx in np.linspace(-.29,.29,size):
  a.plot([i,i+dx],[1,0],lw=1,c='#93a7b8',zorder=-2)
  a.scatter(i+dx,0,s=39,color=orange)
a.set_ylim(-.3,1.3);a.set_xticks([]);a.set_yticks([0,1],['Secondary','Eligible'])
a.set_title('A    Six event families and 14 related records',loc='left')
bar(b,'B    Continuity vocabulary',['Inventory','Open groups','Eligible'],[98,19,3])
bar(c,'C    Held records by origin',['Previously held','Prior review','New'],[63,27,9])
bar(e,'D    Open groups by reuse class',['A','B','C','D'],[71,5,40,2])
save(f,'events')

