from .web import *
import html,gzip
hosts=dict(Riot='www.riotplatforms.com',MARA='ir.mara.com',CleanSpark='investors.cleanspark.com',Bitfarms='investor.bitfarms.com',Cipher='investors.ciphermining.com',Hut8='www.hut8.com',HIVE='www.hivedigitaltechnologies.com',TeraWulf='investors.terawulf.com',Core='investors.corescientific.com',Strategy='www.strategy.com',Block='investors.block.xyz',Tesla='ir.tesla.com',Coinbase='investor.coinbase.com',FCA='www.fca.org.uk',OSC='www.osc.ca',ASIC='www.asic.gov.au',ECB='www.ecb.europa.eu',BoE='www.bankofengland.co.uk',BIS='www.bis.org')
def xml(b):
 if b.startswith(b'\x1f\x8b'):b=gzip.decompress(b)
 return [html.unescape(x.strip()) for x in re.findall(r'<loc[^>]*>([^<]+)</loc>',b.decode(errors='ignore'),re.I)]
def collect(k):
 h=hosts[k];base='https://'+h
 robots=fetch(base+'/robots.txt','robots')
 if meta(base+'/robots.txt')['status'] not in [200,404]:return
 maps=[u.strip() for u in re.findall('(?im)^sitemap: *(.*)',robots.decode(errors='ignore')) if u.startswith(base) and '/fr/' not in u]
 if not maps:maps=[base+'/sitemap.xml']
 items=[]
 for url in maps[:2]:
  b=fetch(url)
  links=xml(b)
  if b'sitemapindex' in b[:900]:
   links=[x for x in links if x.startswith(base) and not re.search('attachment|category|tag-|/fr/|/es/|/de/',x)]
   for v in links[:8]:
    if base in stopped:break
    items.extend(xml(fetch(v)))
  else:items.extend(links)
 items=sorted(set(items));(P/(k+'.urls')).write_text('\n'.join(items))
 good=[x for x in items if re.search('bitcoin|production|financial-results',x,re.I)]
 print(k,len(items),len(good),str(good[:1])[:120],flush=True)
if __name__=='__main__':parallel(collect,hosts)
