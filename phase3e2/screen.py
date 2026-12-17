from .web import *
import pandas as pd
from dateutil.parser import parse
ranges={0:(59,107,'20221219'),10:(16,45,'20220802'),12:(16,95,'20240909'),15:(16,115,'20230807'),17:(220,305,'20240226'),18:(214,475,'20240719'),19:(53,104,'20231012'),25:(55,80,'20231231'),26:(54,118,'20220527'),28:(53,124,'20230404'),29:(53,179,'20230127'),30:(53,199,'20221220'),31:(53,99,'20211206'),33:(45,309,'20230428'),36:(0,122,'20180624'),40:(515,560,'20230404'),46:(0,128,'20221207'),55:(353,396,'20221012'),60:(2,112,'20180507'),66:(20,155,'20180301'),67:(0,56,'20220111'),74:(0,71,'20220821'),83:(18,45,'20171024'),85:(18,42,'20170320'),86:(18,52,'20190415'),87:(18,36,'20170822'),88:(18,59,'20211025'),89:(18,37,'20170727'),91:(60,96,'20220203'),92:(67,122,'20221128'),125:(55,78,'20181007')}
def read(r):
 u=r.url;k=r.source;f=P/'pages'/tag(u)
 if not f.exists() or meta(u)['status']!=200:return None,'',''
 assert sha(f.read_bytes())==meta(u)['sha']
 a=soup(f.read_bytes())
 def text(css):
  b=a.select_one(css);return b.get_text(' ',strip=True) if b else ''
 if k in ['Block','CleanSpark','Coinbase']:d,t,b=text('.evergreen-news-date-text'),text('.evergreen-item-detail-title'),'.evergreen-news-body'
 elif k=='Riot':d,t,b=text('.published'),text('h1.entry-title'),'.b2iNewsItemBodyDiv'
 elif k=='HIVE':
  x=re.search(r'\b\d{1,2} [A-Z][a-z]{2,8} 20\d\d',a.get_text(' ',strip=True)[:650])
  d,t,b=x[0] if x else '',text('section.content h2'),'section.content'
 elif k=='ASIC':return '','',''
 else:
  x=a.select_one('time[datetime]');d=x['datetime'][:10] if x else ''
  t=text('h1.article-heading') or text('h1');b='main' if k=='FCA' else '.full-news-article'
 try:day=parse(d).date().isoformat()
 except ValueError:return '','',''
 return day,t or text('title'),text(b) if '2015'<=day<'2025' else ''
def run():
 rows=[]
 def add(u,k,g,d,t,s):
  s=' '.join(s.split());n=len(s.split())
  reason='unavailable' if d==None else 'date_hold' if not d else 'outside' if not '2015'<=d<'2025' else 'layout' if not s else 'short' if n<100 else 'no_literal' if not re.search(r'\b(?:bitcoins?|btc)\b',s,re.I) else 'language' if len(re.findall(r'\b(the|and|with|of|to)\b',s,re.I))<4 else 'screen'
  if s:(P/'text'/tag(u)).write_text(s)
  rows.append([tag(u),k,g,u,d,t,n,sha(s.encode()) if s else '',reason])
 for r in pd.read_csv(O/'queue.csv').itertuples():add(r.url,r.source,r.series,*read(r))
 for r in json.load(open('protocol/phase3e2/target.json')):
  i=r['i'];f=P/'web'/f'{i}.txt';u=r['url'];d='' if f.exists() else None;s=''
  if f.exists() and i in ranges:
   l,h,date=ranges[i];lines={int(j):x for j,x in re.findall(r'^L(\d+): *(.*)$',f.read_text(),re.M)}
   if all(j in lines for j in range(l,h+1)):
    d=parse(date).date().isoformat();s=' '.join(lines[j] for j in range(l,h+1))
  add(u,urlparse(u).netloc,'directed',d,r['title'],s)
 a=pd.DataFrame(rows,columns='id source series url day title words sha status'.split())
 for genre,m in [('operations',2),('results',4)]:
  b=a[(a.series==genre)&(a.status=='screen')].sort_values('id')
  a.loc[b[b.groupby(['source',b.day.str[:4]]).cumcount()>=m].index,'status']='cap'
 print(pd.crosstab(a.source,a.status).to_string());print(a.id.nunique())
 a.to_csv(O/'audit.csv',index=False)
if __name__=='__main__':run()
