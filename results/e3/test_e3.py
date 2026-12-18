import unittest,json
import jsonschema
from analyze import *
from local_audit import summarize
class TestE3(unittest.TestCase):
    def test_counts(self):
        p,s=audit()
        self.assertEqual(p[p.arm=='V4-B2'].FP.sum(),434)
        self.assertEqual(p[p.arm=='V4-B2'].TN.sum(),73)
    def test_dimensions(self):
        q=read('strata').query("grouping=='dim' and arm=='V4-B1' and model=='B1'").set_index('level')
        self.assertEqual(q.loc[list('MCLRU')].TP.tolist(),[1,21,0,44,15])
    def test_reject_incomplete(self):
        with self.assertRaises(ValueError):summarize([], {})
    def test_design(self):
        self.assertEqual(design(120,.2,.3,3,.15)[-1],736)
        self.assertLess(design(120,.2,.7,3,.15)[2],design(120,.2,0,3,.15)[2])
    def test_budget(self):
        b=pd.read_csv(T/'budget.csv')
        self.assertEqual(b.query("documents==200 and architecture=='B' and models==3 and scenario=='central' and gpu=='A100'").calls.item(),1062)
    def test_schemas(self):
        s=json.loads((D/'output.schema.json').read_text())
        for x in [s,*json.loads((D/'stages.json').read_text()).values()]:jsonschema.Draft202012Validator.check_schema(x)
        self.assertFalse(jsonschema.Draft202012Validator(s).is_valid([]))
        choices=s['prefixItems'][0]['oneOf']
        self.assertEqual(choices[0]['properties']['grade']['enum'],[0,1,2,3])
        self.assertEqual(choices[1]['properties']['grade']['enum'],[None])
        self.assertEqual(choices[1]['properties']['evidence']['maxItems'],0)
    def test_sources(self):
        x=pd.read_csv(D/'literature.csv')
        self.assertTrue(x.url.str.startswith('https://').all() and x.key.is_unique and len(x)==17)
if __name__=='__main__':unittest.main()
