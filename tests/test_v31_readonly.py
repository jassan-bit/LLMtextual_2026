"""The analysis reader must be unable to write a journal or send model requests."""
import unittest
from unittest.mock import Mock
from src.v31_recovery import ReadOnly
from src.v31_evaluation import semantic_summary

class ReadOnlyTest(unittest.TestCase):
    def test_no_updates(self):
        vault=ReadOnly.__new__(ReadOnly)
        vault._http=Mock()
        for method in ('POST','PUT','DELETE','PATCH'):
            with self.assertRaises(ValueError):
                vault._call(method,'/contents/anything')
        vault._http.request.assert_not_called()

    def test_outside_ref(self):
        vault=ReadOnly.__new__(ReadOnly)
        vault._head=Mock(return_value='b'*40)
        with self.assertRaises(ValueError):
            vault.close_snapshot('a'*40)
        self.assertFalse(hasattr(vault,'snap'))

    def test_ne_and_invalid(self):
        v=semantic_summary(['NE','NE','NE','1'],['NE','0','⊥','1'])
        self.assertEqual(v['specificity_numeric'],0.5)
        self.assertEqual(v['details']['zeros_among_all_NE'],0.33333333)
        self.assertEqual(v['details']['NE_among_zeros'],1)
        self.assertEqual(v['details']['specificity'][0],1)
        self.assertIsNone(v['kappa_linear'])
        self.assertEqual(v['mutually_numeric'],1)

    def test_no_support(self):
        v=semantic_summary(['1','NE'],['⊥','⊥'])
        self.assertIsNone(v['specificity_numeric'])
        self.assertIsNone(v['valid_accuracy'])
        self.assertEqual(v['penalized_exact'],0)
        self.assertIsNone(v['mae_ordinal'])
