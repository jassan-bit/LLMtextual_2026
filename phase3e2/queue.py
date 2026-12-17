from .maps import *
import pandas as pd
from phase3e.history import normurl
def make():
 old=set(map(normurl,pd.read_csv('results/phase3e/public_sources.csv').url))|set(map(normurl,pd.read_csv('results/phase3d/inventory.csv').url))
 rows=[];seen=old.copy()
 for file in sorted(P.glob('*.urls')):
  k=file.stem;gov=k in ['FCA','OSC','ASIC','ECB','BoE','BIS']
  for u in file.read_text().splitlines():
   if not u.startswith('https://'+hosts[k]+'/') or normurl(u) in seen:continue
   t=u.lower()
   if re.search('202[56]|/fr/|\\.pdf|/events/|events-and-presentations|investor-event|/media/',t):continue
   dates=re.findall(r'(?<!\d)(20(?:1[5-9]|2[0-4]))(?!\d)',t)
   if gov:
    if not re.search('bitcoin|\\bbtc\\b',t) or not re.search('/news/|/news-centre/|/speech/|/press/',t):continue
    genre='authority'
   else:
    if not dates or not re.search('news-details/|press-releases/detail|/news/|riotplatforms.com/riot',t):continue
    if re.search('conference|webcast|discuss|preliminar|to-report|to-announce|schedules|date-of|will-report|to-release|hosting|notice-of|correction',t):continue
    if re.search('results|shareholder-letter',t) and re.search('quarter|annual|financial|full-year|fiscal|q[1-4]',t):genre='results'
    elif re.search('production|mining-update|operations-update',t) and re.search('january|february|march|april|may-|june|july|august|september|october|november|december',t):genre='operations'
    else:continue
    if '/2024/' not in t and '2024' in t and re.search('fourth-quarter|full-year|december',t):continue
   seen.add(normurl(u));rows.append([k,genre,dates[0] if dates else 'undated',u,sha(u.encode())])
 d=pd.DataFrame(rows,columns=['source','series','year_proxy','url','digest']).sort_values('digest')
 d['position']=d.groupby(['source','series','year_proxy']).cumcount()+1
 d=d.sort_values(['position','year_proxy','source','digest'],ascending=[True,False,True,True])
 a=d[(d.series=='authority')].head(40)
 b=d[((d.series=='operations')&(d.position<=2))|((d.series=='results')&(d.position<=4))].head(180)
 z=pd.concat([b,a]);z.to_csv(O/'queue.csv',index=False);print(z.groupby(['source','series']).size(),len(z));print(sha((O/'queue.csv').read_bytes()))
if __name__=='__main__':make()
