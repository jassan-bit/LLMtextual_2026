import unittest,json,hashlib,csv
from pathlib import Path
O=Path('results/phase3e')
def read(f):return list(csv.DictReader((O/(f+'.csv')).read_text().splitlines()))
class Audit(unittest.TestCase):
 def test_source(self):
  a=read('public_sources')
  self.assertEqual((len(a),len(set(x['url'] for x in a))),(602,601))
  self.assertTrue(all(x['url'].startswith('https://') for x in a))
  self.assertEqual(sum(bool(x['raw_sha']) for x in a),594)
 def test_counts(self):
  a=read('source_counts')
  self.assertEqual([sum(int(x[k]) for x in a) for k in ['checked','screen','admitted']],[531,221,0])
  self.assertEqual(sum(int(x['texts']) for x in read('review_counts')),221)
 def test_graph(self):
  g=json.loads((O/'graph.json').read_text())
  n=sum(int(x['compared']) for x in read('flow'))
  self.assertEqual(g['pairs'],n*(n-1)//2+n*g['prior'])
  self.assertLessEqual(g['exact'],g['normalized'])
 def test_historical(self):
  self.assertTrue(all(int(x['delta'])==0 for x in read('index_check')))
  self.assertEqual(sum(int(x['now']) for x in read('index_check')),977)
  self.assertTrue(all(x['matched']==x['metadata'] for x in read('split_check')))
  prev={(x['manifest'],x['path']) for x in read('revisions') if x['status']=='match'}
  self.assertEqual(prev,{(x['manifest'],x['path']) for x in read('manifests') if x['status']!='match'})
 def test_gate(self):
  self.assertFalse(json.loads((O/'history.json').read_text())['exact_ledger_verified'])
  self.assertFalse(sum(int(x['admitted']) for x in read('flow')))
if __name__=='__main__':unittest.main()
