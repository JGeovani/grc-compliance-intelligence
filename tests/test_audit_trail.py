"""Tamper detection and offline checkpoint tests; isolated synthetic databases."""
import os
from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import audit_trail as audit
import core
import security
from secure_store import Gateway

class AuditIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.path = self.root / "db" / "grc.db"
        self.key = self.root / "key" / "audit.key"
        core.init(self.path)
        p = patch.dict(os.environ, {"GRC_AUDIT_KEY_PATH": str(self.key)})
        p.start()
        self.addCleanup(p.stop)

    def row(self):
        return core.read("documents", self.path).iloc[0].to_dict()

    def change(self, version="9.1"):
        row = self.row()
        row["version"] = version
        core.save("documents", row, self.path, actor="test-analyst", audit_required=True)

    def enroll(self):
        return audit.initialize(self.path)

    def test_legacy_baseline_preserved(self):
        row = self.row()
        row['version'] = '8.0'
        core.save("documents", row, self.path)
        before = core.read("changes", self.path).to_dict("records")
        status = self.enroll()
        self.assertEqual(status["legacy_count"], 1)
        self.assertEqual(status["protected_events"], 0)
        self.assertEqual(core.read("changes", self.path).to_dict("records"), before)
        self.change()
        status, rows = audit.verified_history(self.path)
        self.assertEqual([r["integrity_scope"] for r in rows], ["LEGACY_BASELINE", "PROTECTED_EVENT"])

    def test_gateway_write_requires_enrollment(self):
        store = security.AuthStore(self.root / "auth.db")
        store.provision()
        store.add_user("analyst", "analyst", "synthetic-test-password")
        g = Gateway(store, store.login("analyst", "synthetic-test-password"), self.path)
        with self.assertRaises(audit.AuditIntegrityError):
            g.save("documents", self.row())
        self.assertEqual(len(core.read("changes", self.path)), 0)
        self.enroll()
        self.assertFalse(g.save("documents", self.row()))
        self.assertEqual(audit.verify(self.path)["protected_events"], 0)
        row = self.row(); row['version'] = '9.1'
        self.assertTrue(g.save("documents", row))
        self.assertEqual(audit.verify(self.path)["protected_events"], 1)
        with self.assertRaises(security.AccessDenied):
            g.audit_status()

    def test_multiple_events(self):
        self.enroll()
        self.change()
        self.change("9.2")
        self.assertEqual(audit.verify(self.path)["protected_events"], 2)
        self.assertEqual(len(core.read("changes", self.path)), 2)

    def test_legacy_tampering(self):
        row = self.row(); row['version'] = '8.0'
        core.save("documents", row, self.path)
        self.enroll()
        with core.connect(self.path) as db:
            db.execute("UPDATE changes SET actor='modified'")
        with self.assertRaises(audit.AuditIntegrityError):
            audit.verify(self.path)

    def test_event_tampering_blocks_next_write(self):
        self.enroll()
        self.change()
        with core.connect(self.path) as db:
            db.execute("UPDATE changes SET new_data='modified'")
        with self.assertRaises(audit.AuditIntegrityError):
            self.change("9.2")
        self.assertEqual(self.row()["version"], "9.1")

    def test_link_tampering(self):
        self.enroll()
        self.change()
        with core.connect(self.path) as db:
            db.execute("UPDATE audit_chain SET previous_mac='modified'")
        with self.assertRaises(audit.AuditIntegrityError):
            audit.verify(self.path)

    def test_missing_chain_record(self):
        self.enroll()
        self.change()
        with core.connect(self.path) as db:
            db.execute("DELETE FROM audit_chain")
        with self.assertRaises(audit.AuditIntegrityError):
            audit.verify(self.path)

    def test_unlinked_change_rejected(self):
        self.enroll()
        with core.connect(self.path) as db:
            db.execute("INSERT INTO changes(entity,record_id,operation) VALUES ('documents','D01','UPDATE')")
        with self.assertRaises(audit.AuditIntegrityError):
            audit.verify(self.path)

    def test_checkpoint_match_and_extension(self):
        self.enroll()
        zero = audit.make_checkpoint(self.path)
        self.assertEqual(audit.verify_checkpoint(self.path, zero)["checkpoint_status"], "MATCH")
        self.change()
        one = audit.make_checkpoint(self.path)
        self.assertEqual(audit.verify_checkpoint(self.path, zero)["checkpoint_status"], "EXTENDED")
        self.assertEqual(audit.verify_checkpoint(self.path, one)["checkpoint_status"], "MATCH")

    def test_checkpoint_detects_coordinated_tail_removal(self):
        self.enroll()
        self.change()
        self.change("9.2")
        cp = audit.make_checkpoint(self.path)
        with core.connect(self.path) as db:
            db.execute("DELETE FROM audit_chain WHERE seq=2")
            db.execute("DELETE FROM changes WHERE id=(SELECT max(id) FROM changes)")
        self.assertEqual(audit.verify(self.path)["protected_events"], 1)
        with self.assertRaises(audit.AuditIntegrityError):
            audit.verify_checkpoint(self.path, cp)

    def test_checkpoint_detects_database_restore(self):
        self.enroll()
        self.change()
        backup = self.root / "backup.db"
        with closing(sqlite3.connect(self.path)) as source, closing(sqlite3.connect(backup)) as target:
            source.backup(target)
        self.change("9.2")
        cp = audit.make_checkpoint(self.path)
        with self.assertRaises(audit.AuditIntegrityError):
            audit.verify_checkpoint(backup, cp)

    def test_checkpoint_tampering(self):
        self.enroll()
        cp = audit.make_checkpoint(self.path)
        cp["sequence"] = 1
        with self.assertRaises(audit.AuditIntegrityError):
            audit.verify_checkpoint(self.path, cp)

    def test_wrong_enrollment(self):
        self.enroll()
        cp = audit.make_checkpoint(self.path)
        other = self.root / "other.db"
        other_key = self.root / "other.key"
        core.init(other)
        audit.initialize(other, other_key)
        with self.assertRaises(audit.AuditIntegrityError):
            audit.verify_checkpoint(other, cp, other_key)

    def test_checkpoint_file_and_no_overwrite(self):
        self.enroll()
        dest = self.root / "external-checkpoint.json"
        audit.write_checkpoint(self.path, dest)
        self.assertEqual(audit.verify_checkpoint(self.path, audit.read_checkpoint(dest))["checkpoint_status"], "MATCH")
        with self.assertRaises(FileExistsError):
            audit.write_checkpoint(self.path, dest)
        with self.assertRaises(ValueError):
            audit.write_checkpoint(self.path, self.path.parent / "checkpoint.json")

    def test_key_missing_wrong_and_no_reenrollment(self):
        self.enroll()
        with self.assertRaises(audit.AuditIntegrityError):
            self.enroll()
        wrong = self.root / "wrong.key"
        wrong.write_bytes(bytes(32))
        with self.assertRaises(audit.AuditIntegrityError):
            audit.verify(self.path, wrong)
        self.key.unlink()
        with self.assertRaises(audit.AuditIntegrityError):
            self.change()
        with self.assertRaises(audit.AuditIntegrityError):
            self.enroll()

    def test_atomic_rollback_if_chain_append_fails(self):
        self.enroll()
        original = self.row()
        with patch.object(audit, "append", side_effect=audit.AuditIntegrityError("test failure")):
            with self.assertRaises(audit.AuditIntegrityError):
                self.change()
        self.assertEqual(self.row(), original)
        self.assertEqual(len(core.read("changes", self.path)), 0)
        self.assertEqual(audit.verify(self.path)["protected_events"], 0)

    def test_actor_required_after_enrollment(self):
        self.enroll()
        with self.assertRaises(audit.AuditIntegrityError):
            core.save("documents", self.row(), self.path)
        self.assertEqual(len(core.read("changes", self.path)), 0)

    def test_missing_state_cannot_reenroll_with_existing_key(self):
        self.enroll()
        with core.connect(self.path) as db:
            db.execute("DROP TABLE audit_chain")
            db.execute("DROP TABLE audit_state")
        with self.assertRaises(audit.AuditIntegrityError):
            self.change()
        with self.assertRaises(audit.AuditIntegrityError):
            self.enroll()

    def test_header_tampering(self):
        self.enroll()
        with core.connect(self.path) as db:
            db.execute("UPDATE audit_state SET legacy_count=1")
        with self.assertRaises(audit.AuditIntegrityError):
            audit.verify(self.path)

    def test_corrupt_binary_record_fails_closed(self):
        self.enroll()
        self.change()
        with core.connect(self.path) as db:
            db.execute("UPDATE changes SET new_data=?", (b"invalid binary",))
        with self.assertRaises(audit.AuditIntegrityError):
            self.change("9.2")
        self.assertEqual(self.row()["version"], "9.1")

    def test_malformed_checkpoint_rejected(self):
        self.enroll()
        for value in ([], {}, {"schema_version": 1}, None):
            with self.subTest(value=value), self.assertRaises(audit.AuditIntegrityError):
                audit.verify_checkpoint(self.path, value)

    def test_noop_preserves_historical_noop_and_checkpoint(self):
        import json
        self.enroll()
        self.change()
        # Reproduce a historical pre-fix no-op in this disposable test database only.
        with core.connect(self.path) as db:
            db.execute("BEGIN IMMEDIATE")
            db.row_factory = sqlite3.Row
            prepared = audit.prepare_write(db, required=True)
            record = json.dumps(self.row(), ensure_ascii=False)
            cursor = db.execute(
                "INSERT INTO changes(entity,record_id,operation,old_data,new_data,actor) VALUES (?,?,?,?,?,?)",
                ("documents", "D01", "UPDATE", record, record, "test-analyst"))
            audit.append(db, prepared, cursor.lastrowid)
        status, history = audit.verified_history(self.path)
        cp = audit.make_checkpoint(self.path)
        for _ in range(3):
            self.assertFalse(core.save("documents", self.row(), self.path, actor="test-analyst", audit_required=True))
        self.assertEqual(audit.verified_history(self.path), (status, history))
        self.assertEqual(status["protected_events"], 2)
        self.assertEqual(audit.verify_checkpoint(self.path, cp)["checkpoint_status"], "MATCH")
        self.change("9.2")
        self.assertEqual(audit.verify_checkpoint(self.path, cp)["checkpoint_status"], "EXTENDED")
        self.assertEqual(audit.verified_history(self.path)[1][:2], history)

    def test_noop_fails_closed_on_tampered_history(self):
        self.enroll()
        self.change()
        with core.connect(self.path) as db:
            db.execute("UPDATE changes SET actor='modified'")
        with self.assertRaises(audit.AuditIntegrityError):
            core.save("documents", self.row(), self.path, actor="test-analyst", audit_required=True)

    def test_noop_requires_actor_and_valid_input(self):
        self.enroll()
        with self.assertRaises(audit.AuditIntegrityError):
            core.save("documents", self.row(), self.path, audit_required=True)
        invalid = self.row(); invalid["title"] = None
        with self.assertRaises(ValueError):
            core.save("documents", invalid, self.path, actor="test-analyst", audit_required=True)
        self.assertEqual(audit.verify(self.path)["protected_events"], 0)

    def test_noop_viewer_denied(self):
        self.enroll()
        store = security.AuthStore(self.root / "auth.db")
        store.provision()
        store.add_user("viewer", "viewer", "synthetic-test-password")
        gateway = Gateway(store, store.login("viewer", "synthetic-test-password"), self.path)
        with self.assertRaises(security.AccessDenied):
            gateway.save("documents", self.row())
        self.assertEqual(audit.verify(self.path)["protected_events"], 0)
