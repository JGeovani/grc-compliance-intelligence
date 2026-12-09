import json
import unittest
from unittest.mock import patch
import ai_grc
import ai_hybrid
import ai_benchmark

def reply(payload):
    facts=json.loads(payload["messages"][1]["content"])["facts"]
    return {"done":True,"done_reason":"stop","message":{"content":json.dumps({"choices":[
        {"fact_id":f["fact_id"],"action_id":"A"} for f in facts]})},"eval_count":70,"prompt_eval_count":200}

class HybridTests(unittest.TestCase):
    def test_counts_typed(self):
        f=ai_hybrid.extract(ai_grc.load_fixture("E04"))[0]
        self.assertEqual(f["values"]["participantes_pendentes"],8)
        self.assertEqual(f["values"]["taxa_conclusao_percentual"],80.0)

    def test_iam_full_lines_and_backup(self):
        facts=ai_hybrid.extract(ai_grc.load_fixture("E02"))
        self.assertEqual(len(facts),2)
        self.assertTrue(all(x["excerpt"].startswith("USR-DEMO") for x in facts))
        self.assertEqual(len(ai_hybrid.extract(ai_grc.load_fixture("E03"))),1)

    def test_hybrid_provenance_and_no_free_text(self):
        r=ai_grc.analyze("E04","hybrid",consent=True,transport=reply)
        self.assertEqual(r["fact_origin"],"rules")
        self.assertEqual(r["recommendation_origin"],"llm_selection")
        self.assertIn("8 pendentes",r["result"]["findings"][0]["observation"])
        self.assertEqual(r["usage"]["eval_count"],70)

    def test_reject_unknown_and_duplicate(self):
        facts=ai_hybrid.extract(ai_grc.load_fixture("E02"))
        for items,code in [
            ([{"fact_id":"fake","action_id":"A"}],"UNKNOWN_SELECTION"),
            ([{"fact_id":facts[0]["fact_id"],"action_id":"X"}],"UNKNOWN_SELECTION"),
            ([{"fact_id":facts[0]["fact_id"],"action_id":"A"}]*2,"DUPLICATE_SELECTION"),
            ([],"MISSING_SELECTION")]:
            with self.subTest(code=code),self.assertRaisesRegex(ai_hybrid.HybridError,code):
                ai_hybrid.select_actions({"done":True,"message":{"content":json.dumps({"choices":items})}},facts)

    def test_reject_malformed_and_truncated(self):
        facts=ai_hybrid.extract(ai_grc.load_fixture("E03"))
        for raw,code in [({"done":True,"message":{"content":"oops"}},"INVALID_JSON"),
                         ({"done":True,"done_reason":"length"},"OUTPUT_TRUNCATED")]:
            with self.assertRaisesRegex(ai_hybrid.HybridError,code):
                ai_hybrid.select_actions(raw,facts)

    def test_no_consent(self):
        with patch("ai_grc._local_transport") as net:
            with self.assertRaises(ValueError):
                ai_grc.analyze("E02","hybrid")
            net.assert_not_called()

    def test_timeout_diagnostic(self):
        with patch("ai_grc._local_transport",side_effect=TimeoutError):
            d=ai_benchmark.collect("hybrid",consent=True)
        self.assertEqual([r["error_code"] for r in d["rows"]],["LOCAL_TIMEOUT"]*3)

    def test_hybrid_metrics_separate(self):
        with patch("ai_grc._local_transport",side_effect=reply):
            d=ai_benchmark.collect("hybrid",consent=True)
        for row,labels in zip(d["rows"],[["IAM-01","IAM-02"],["BKP-01"],["TRN-01"]]):
            row["labels"]=labels
        m=ai_benchmark.score(d)
        self.assertEqual(m["f1"],1)
        self.assertIsNone(m["recommendation_acceptance"])
        for row in d["rows"]:
            row["recommendation_reviews"]=["accept"]*len(row["labels"])
        self.assertEqual(ai_benchmark.score(d)["recommendation_acceptance"],1)
