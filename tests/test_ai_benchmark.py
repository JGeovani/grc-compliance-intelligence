import unittest
from unittest.mock import patch
import ai_benchmark

class BenchmarkTests(unittest.TestCase):
    def test_baseline(self):
        m=ai_benchmark.score(ai_benchmark.baseline())
        self.assertEqual((m["tp"],m["fp"],m["fn"]),(4,0,0))
        self.assertEqual(m["f1"],1)
        self.assertEqual(m["valid_response_rate"],1)

    def test_no_unreviewed_semantic_scores(self):
        m=ai_benchmark.score(ai_benchmark.collect("rules"))
        self.assertFalse(m["review_complete"])
        self.assertIsNone(m["f1"])
        self.assertEqual(m["pending_cases"],3)

    def test_duplicates_and_omissions(self):
        d=ai_benchmark.baseline()
        d["rows"][0]["labels"]=["IAM-01","IAM-01"]
        m=ai_benchmark.score(d)
        self.assertEqual((m["tp"],m["fp"],m["fn"]),(3,1,1))
        self.assertEqual(m["f1"],.75)

    def test_failed_calls_count_as_missed(self):
        with patch("ai_grc.analyze",side_effect=ValueError("invalid")):
            m=ai_benchmark.score(ai_benchmark.collect("ollama",consent=True))
        self.assertEqual(m["failed_calls"],3)
        self.assertEqual(m["fn"],4)
        self.assertEqual(m["recall"],0)

    def test_invalid_label_and_hash(self):
        d=ai_benchmark.baseline()
        d["rows"][0]["labels"][0]="WRONG"
        with self.assertRaises(ValueError):
            ai_benchmark.score(d)
        d=ai_benchmark.baseline()
        d["rows"][0]["report"]["evidence_sha256"]="wrong"
        with self.assertRaises(ValueError):
            ai_benchmark.score(d)

    def test_requires_consent(self):
        with patch("ai_grc.analyze") as analyze:
            with self.assertRaises(ValueError):
                ai_benchmark.collect("ollama")
            analyze.assert_not_called()

    def test_duplicate_case_rejected(self):
        d=ai_benchmark.baseline()
        d["rows"][1]=d["rows"][0]
        with self.assertRaises(ValueError):
            ai_benchmark.score(d)
