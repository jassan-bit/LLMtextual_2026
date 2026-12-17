"""Compare only public source records. No annotation input."""
from pathlib import Path
import pandas as pd,hashlib,json,re,sys
def check(folder):
    prior=Path('protocol/oev/urls.txt').read_text()
    data=[]
    for path in folder.glob('*.json'):
        if path.name=='discovery.json':continue
        x=json.loads(path.read_text())
        assert hashlib.sha256(path.with_suffix('').read_bytes()).hexdigest()==x['sha256']
        data.append(dict(previous_url=x['source'] in prior,btc=bool(re.search(r'\bbitcoin|\bbtc\b',x['body'],re.I))))
    assert len(data)==11
    pd.DataFrame(data).groupby(['previous_url','btc']).size().rename('count').to_csv('results/oev2/overlap.csv')
if __name__=='__main__':check(Path(sys.argv[1]))
