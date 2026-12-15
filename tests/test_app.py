"""Smoke tests de interface, usando banco temporário isolado."""
import tempfile
import os
import unittest
from pathlib import Path
from unittest.mock import patch
import core
import security
import evidence_vault
import audit_trail
try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None

@unittest.skipIf(AppTest is None, 'Streamlit não instalado')
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        db_patch = patch.object(core, 'DB', Path(self.tmp.name)/'test.db')
        db_patch.start(); self.addCleanup(db_patch.stop)
        self.store=security.AuthStore(Path(self.tmp.name)/'auth.db')
        self.store.provision(); self.store.add_user('test-admin','admin','test-password-only-123')
        auth_patch=patch.object(security,'AUTH_DB',self.store.path)
        auth_patch.start(); self.addCleanup(auth_patch.stop)
        key_patch=patch.object(evidence_vault,'KEY_PATH',Path(self.tmp.name)/'evidence.key')
        key_patch.start(); self.addCleanup(key_patch.stop)
        evidence_vault.provision_key(evidence_vault.KEY_PATH)
        audit_patch=patch.dict(os.environ, {'GRC_AUDIT_KEY_PATH':str(Path(self.tmp.name)/'audit.key'), 'GRC_EVIDENCE_KEY_PATH':str(evidence_vault.KEY_PATH)})
        audit_patch.start(); self.addCleanup(audit_patch.stop)
        self.at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'), default_timeout=30)

        self.at.session_state['_grc_session']=self.store.login('test-admin','test-password-only-123')

    def test_dashboard(self):
        self.at.run()
        self.assertFalse(self.at.exception)
        self.assertEqual(len(self.at.metric),8)

    def test_all_modules(self):
        self.at.run()
        for module in self.at.sidebar.radio[0].options:
            with self.subTest(module=module):
                self.at.sidebar.radio[0].set_value(module).run()
                self.assertFalse(self.at.exception)
                self.assertFalse(self.at.get("download_button"))

    def test_iso_coverage_workspace(self):
        self.at.run()
        self.at.sidebar.radio[0].set_value("ISO Coverage").run()
        self.assertFalse(self.at.exception)
        self.assertEqual(len(self.at.metric),3)
        self.assertEqual(self.at.metric[0].value,"12/93")
        next(radio for radio in self.at.radio if radio.label == "View").set_value("Clauses 4–10").run()
        self.assertFalse(self.at.exception)
        self.assertEqual(self.at.metric[2].value,"0/30")

    def test_ai_rules_workspace(self):
        self.at.run()
        self.at.sidebar.radio[0].set_value("GRC Assistant").run()
        self.assertFalse(self.at.exception)
        next(b for b in self.at.button if b.label=="Analyze evidence").click().run()
        self.assertFalse(self.at.exception)
        self.assertEqual(self.at.session_state["ai_report"]["engine"],"Regras determinísticas")
        self.assertEqual(len(self.at.session_state["ai_report"]["result"]["findings"]),2)
        self.assertFalse(self.at.get("download_button"))
        self.assertTrue(any("Copy analysis JSON" in c.value for c in self.at.caption))

    def test_evidence_vault_workspace(self):
        self.at.run()
        self.at.sidebar.radio[0].set_value("Secure Evidence Management").run()
        self.assertFalse(self.at.exception)
        self.assertTrue(any(b.label=="Store encrypted evidence" for b in self.at.button))
        self.assertTrue(any(b.label=="Verify custody chain" for b in self.at.button))

    def test_audit_workspace(self):
        self.at.run()
        audit_trail.initialize(core.DB)
        self.at.sidebar.radio[0].set_value("Audit Trail & Exports").run()
        next(b for b in self.at.button if b.label=="Verify ISMS audit trail").click().run()
        self.assertFalse(self.at.exception)
        self.assertTrue(any("Audit trail verified" in x.value for x in self.at.success))

    def test_anonymous_gate(self):
        self.at.session_state["_grc_session"]=None
        self.at.run()
        self.assertFalse(self.at.exception)
        self.assertFalse(self.at.metric)
        self.assertFalse((Path(self.tmp.name)/"test.db").exists())

    def test_viewer_ui(self):
        self.store.add_user("test-viewer","viewer","test-password-only-123")
        self.at.session_state["_grc_session"]=self.store.login("test-viewer","test-password-only-123")
        self.at.run()
        self.assertFalse(self.at.exception)
        self.assertNotIn("Secure Evidence Management",self.at.sidebar.radio[0].options)
        self.assertNotIn("GRC Assistant",self.at.sidebar.radio[0].options)
        self.assertNotIn("Audit Trail & Exports",self.at.sidebar.radio[0].options)
        self.at.sidebar.radio[0].set_value("Controls & SoA").run()
        self.assertFalse(self.at.exception)
        self.assertFalse(any(b.label=="Save record" for b in self.at.button))

    def test_structured_change_viewer_and_noop_feedback(self):
        self.at.run()
        audit_trail.initialize(core.DB)
        row = core.read("documents", core.DB).iloc[0].to_dict()
        row["version"] = "9.1"
        core.save("documents", row, core.DB, actor="test-admin", audit_required=True)
        cp = audit_trail.make_checkpoint(core.DB)
        self.at.sidebar.radio[0].set_value("Documents & Policies").run()
        next(s for s in self.at.selectbox if s.label == "Record").set_value(row["id"]).run()
        next(b for b in self.at.button if b.label == "Save record").click().run()
        self.assertFalse(self.at.exception)
        self.assertTrue(any("No changes detected" in x.value for x in self.at.info))
        self.assertEqual(audit_trail.verify_checkpoint(core.DB, cp)["checkpoint_status"], "MATCH")
        self.at.sidebar.radio[0].set_value("Audit Trail & Exports").run()
        self.assertFalse(self.at.exception)
        self.assertTrue(any(s.label == "Audit event ID" for s in self.at.selectbox))
        self.assertTrue(any("Structured Change Viewer" in s.value for s in self.at.subheader))
        next(c for c in self.at.checkbox if c.label == "Show unchanged fields").check().run()
        self.assertFalse(self.at.exception)
        self.assertEqual(audit_trail.verify_checkpoint(core.DB, cp)["checkpoint_status"], "MATCH")
