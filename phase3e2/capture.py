from .queue import *
def run():
 assert sha((O/'queue.csv').read_bytes())=='9695689e954ac7dd77df782801a6f898918add5e719b53ae7e4c8ac131294376'
 def grab(r):
  b=fetch(r.url,'public');print(r.source,tag(r.url),len(b),flush=True)
 df=pd.read_csv(O/'queue.csv')
 parallel(grab,df.itertuples(),14)
if __name__=='__main__':run()
