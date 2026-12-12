import copy
import json
import unittest
from extraction import PROTOCOL, prompt, parse, validate


class TestContract(unittest.TestCase):
    def setUp(self):
        self.doc, self.rows = [parse((PROTOCOL / ("demo."+n+".json")).read_text(encoding="utf8"))
                               for n in ("document", "response")]

    def check(self):
        return validate(json.dumps(self.rows), self.doc)

    def test_demo(self):
        self.assertIn(self.doc["S001"], prompt(self.doc))
        self.assertEqual([e["grade"] for e in self.check().values()], ["2","NE","3","NE","NE"])

    def test_missing_ne_reason(self):
        self.rows[1]["missing_fact"] = "   "
        self.assertFalse(self.check()["C"]["valid"])

    def test_wrong_sentence_and_fake_quote(self):
        ep = self.rows[2]["episodes"][0]
        ep["sentence_ids"] = ["S002"]
        self.assertFalse(self.check()["L"]["valid"])
        ep["sentence_ids"] = ["S001"]
        ep["quotes"] = ["Atlas failed."]
        self.assertFalse(self.check()["L"]["valid"])

    def test_invalid_id_and_count(self):
        ep = self.rows[2]["episodes"][0]
        ep["sentence_ids"] = ["S999"]
        self.assertFalse(self.check()["L"]["valid"])
        ep["sentence_ids"] = ["S001", "S002"]
        self.assertFalse(self.check()["L"]["valid"])

    def test_invalid_grades(self):
        for value in ("4", 2, "", None):
            self.rows[0]["grade"] = value
            self.assertFalse(self.check()["M"]["valid"])
            self.assertTrue(self.check()["C"]["valid"])

    def test_zero_needs_evidence(self):
        self.rows[1].update(grade="0", missing_fact=None)
        self.assertFalse(self.check()["C"]["valid"])

    def test_bad_keys(self):
        with self.assertRaises(ValueError):
            parse('{"C":1,"C":2}')
        self.rows[0]["extra"] = True
        self.assertFalse(self.check()["M"]["valid"])

    def test_missing_and_duplicate(self):
        self.rows[1] = self.rows[0]
        with self.assertRaises(ValueError):
            self.check()
        self.rows.pop()
        with self.assertRaises(ValueError):
            self.check()

    def test_unsupported_literal(self):
        self.rows[0]["episodes"][0]["quotes"] = ["BTC"]
        self.assertTrue(self.check()["M"]["valid"])
        self.assertIsNone(self.check()["M"]["semantic_support"])

    def test_max_and_tie(self):
        episodes = self.rows[0]["episodes"]
        episodes.append(copy.deepcopy(episodes[0]))
        self.assertEqual(self.check()["M"]["episode_index"], 0)
        episodes[1]["grade"] = "3"
        self.assertFalse(self.check()["M"]["valid"])
        self.rows[0]["grade"] = "3"
        self.assertEqual(self.check()["M"]["episode_index"], 1)

