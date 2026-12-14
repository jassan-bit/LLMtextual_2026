"""Exercise paired aggregation and fail-closed behavior without remote calls."""
import json
from pathlib import Path
import unittest
from unittest.mock import Mock

from src.v31_evaluation import (
    DIM, BAD, by_document, comparison, family_weights, read_closed,
    structure, validate_response, sha
)
from src.structured_v3 import compact, expand
from src.common import PRO


class TestClosed(unittest.TestCase):
    def test_unknown_slot_is_not_a_failure(self):
        store=Mock()
        store.inventory.return_value={}
        with self.assertRaises(ValueError):
            read_closed(store,'x',None)
        store.get.assert_not_called()
        store.create.assert_not_called()

    def test_demo_and_no_eos(self):
        source=json.loads((PRO/'demo.document.json').read_text())
        raw=compact(json.loads((PRO/'demo.response.json').read_text()))
        records,flags=expand(raw,source)
        r=dict(raw=raw,token_ids=[12,13,14,15,16,0],stop_ids=[0],output_tokens=6,retries=0,
             output_sha256=sha(raw),stop='EOS',trace_only=False,seconds=1.,peak_bytes=32,
             token_counts=dict(zip(DIM,[1,1,1,1,2])),changed_positions=[],changed_argmax=0,
             pressure_positions=[],budget_steps=0,syntax=True,schema=True,complete=True,
             records=records,flags=flags,automatic_pass=not flags)
        self.assertEqual(validate_response(r,source),records)
        with self.assertRaises(ValueError):
            validate_response(dict(r,raw='new'),source)
        r.update(complete=False,automatic_pass=False,stop='limit',token_ids=[1]*2048,
                 token_counts=dict(zip(DIM,[1,1,1,1,2044])),output_tokens=2048)
        self.assertIsNone(validate_response(r,source))
        self.assertEqual(by_document(['v'],[dict(r,id='v')])['v'],[BAD]*5)

    def test_paired(self):
        ids=list(range(17))
        new={v:['1','0','NE','NE','1'] for v in ids}
        old={v:[BAD]*5 for v in ids}
        ref={(v,d):{'grade':new[v][j] if j!=1 else 'NE'} for j,d in enumerate(DIM) for v in ids}
        draws={1:family_weights()}
        out=comparison(ids,old,new,ref,draws)['all']
        self.assertEqual(out['recovered']['decisions'],85)
        self.assertEqual(out['shared']['decisions'],0)
        self.assertEqual(out['exact']['1']['ci95'],[.8,.8])
        self.assertIsNone(out['common']['1']['ci95'])
        self.assertEqual(out['common']['1']['undefined'],10000)
        self.assertEqual(out['v31']['details']['zero_and_NE'],17)
        self.assertAlmostEqual(out['zero_given_ne']['1']['delta'],1/3)

    def test_cluster(self):
        ids=list(range(17))
        groups=[dict(id=i,seconds=1,output_tokens=5,token_counts=dict.fromkeys(DIM,1),
            complete=True,stop='EOS') for i in ids for _ in range(1+(i<12))]
        prev=[dict(x,complete=False,stop='límite') for x in groups]
        s=structure(ids,prev,groups,{1:family_weights()})
        self.assertEqual(s['truncation']['1']['delta'],-1)
        self.assertIsNone(s['cost_seconds']['1']['delta'])
        self.assertAlmostEqual(s['cost_seconds']['1']['v31'],29/17)
        self.assertAlmostEqual(s['dimensions']['M']['token_share']['1']['v31'],.2)
