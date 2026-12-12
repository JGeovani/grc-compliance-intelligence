"""Offline delivery and browser media regressions with disposable data."""
import ast
from datetime import date
import json
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import audit_trail
import core
import evidence_vault
import manage_exports as exports
import reporting
import security
from secure_store import Gateway


class ExportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "out"
        self.out.mkdir()
        self.db = self.root / "isms.db"
        core.init(self.db)
        self.store = security.AuthStore(self.root / "auth.db")
        self.store.provision()
        for p in (patch.object(security, "ITERATIONS", 1000),
                  patch.dict("os.environ", {"GRC_AUDIT_KEY_PATH": str(self.root / "audit.key"),
                                            "GRC_EVIDENCE_KEY_PATH": str(self.root / "evidence.key")})):
            p.start()
            self.addCleanup(p.stop)
        audit_trail.initialize(self.db)
        evidence_vault.provision_key(evidence_vault.key_path())
        self.g = {}
        for role in ("admin", "analyst", "viewer"):
            self.store.add_user(role, role, "synthetic-test-password")
            self.g[role] = Gateway(self.store, self.store.login(role, "synthetic-test-password"), self.db)

    def test_all_report_contracts(self):
        s = core.snapshot(self.db)
        expected = {k: (k + ".csv", reporting.safe_csv(s[k])) for k in core.TABLES}
        expected.update({
            "history": ("history.csv", reporting.safe_csv(self.g["admin"].history())),
            "alerts": ("alerts.csv", reporting.safe_csv(core.alerts(s))),
            "catalog": ("catalogo-iso.csv", reporting.safe_csv(exports.iso_catalog.control_view(s))),
            "checklist": ("checklist-iso.csv", reporting.safe_csv(exports.iso_catalog.requirement_view(s))),
            "prompt": ("grc_prompt.txt", reporting.alert_prompt(core.alerts(s)).encode("utf-8")),
        })
        cp = audit_trail.make_checkpoint(self.db)
        for kind, (name, data) in expected.items():
            with self.subTest(kind=kind):
                path = exports.export_file(self.g["admin"], kind, self.out)
                self.assertEqual(path.name, name)
                self.assertEqual(path.read_bytes(), data)
        path = exports.export_file(self.g["admin"], "review", self.out)
        self.assertEqual(path.name, f"grc-review-{date.today().isoformat()}.zip")
        with ZipFile(path) as z:
            manifest = json.loads(z.read("manifest.json"))
            self.assertEqual(manifest["schema_version"], 1)
            self.assertEqual(set(z.namelist()), set(manifest["files"]) | {"manifest.json"})
            for name, digest in manifest["files"].items():
                self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(), digest)
            self.assertEqual(z.read("documents.csv"), expected["documents"][1])
        self.assertEqual(audit_trail.verify_checkpoint(self.db, cp)["checkpoint_status"], "MATCH")

    def test_all_kinds_denied_for_non_admin_and_anonymous(self):
        for gateway in (self.g["viewer"], self.g["analyst"], Gateway(self.store, None, self.db)):
            for kind in exports.KINDS:
                with self.subTest(kind=kind), self.assertRaises(security.AccessDenied):
                    exports.export_file(gateway, kind, self.out, "0"*32 if kind == "attachment" else None)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_revoked_and_expired_session_denied(self):
        g = self.g["admin"]
        self.store.logout(g.token)
        with self.assertRaises(security.AccessDenied):
            exports.export_file(g, "documents", self.out)
        token = self.store.login("admin", "synthetic-test-password", now=1)
        with self.assertRaises(security.AccessDenied):
            exports.export_file(Gateway(self.store, token, self.db), "documents", self.out)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_recheck_before_delivery(self):
        g = self.g["admin"]
        original = g.csv
        def revoke(frame):
            data = original(frame)
            self.store.logout(g.token)
            return data
        with patch.object(g, "csv", side_effect=revoke), self.assertRaises(security.AccessDenied):
            exports.export_file(g, "documents", self.out)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_attachment_exact_bytes_and_custody(self):
        data = b"synthetic evidence\r\n"
        meta = evidence_vault.EvidenceVault(self.g["analyst"]).upload("E02", "sample.txt", data, synthetic=True)
        path = exports.export_file(self.g["admin"], "attachment", self.out, meta["attachment_id"])
        self.assertEqual(path.read_bytes(), data)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), meta["sha256"])
        self.assertEqual([r["action"] for r in evidence_vault.EvidenceVault(self.g["admin"]).custody()],
                         ["UPLOAD", "DOWNLOAD_PREPARED"])

    def test_no_overwrite_and_destination_constraints(self):
        path = self.out / "documents.csv"
        path.write_bytes(b"preserve")
        with self.assertRaises(FileExistsError):
            exports.export_file(self.g["admin"], "documents", self.out)
        self.assertEqual(path.read_bytes(), b"preserve")
        with self.assertRaises(ValueError):
            exports.destination(Path(exports.__file__).parent)
        with self.assertRaises(FileNotFoundError):
            exports.destination(self.root / "missing")
        with self.assertRaises(ValueError):
            exports.write_exclusive(self.out, "../escape.txt", b"no")

    def test_missing_database_not_created(self):
        missing = self.root / "missing.db"
        with self.assertRaises(ValueError):
            exports.export_file(Gateway(self.store, self.g["admin"].token, missing), "documents", self.out)
        self.assertFalse(missing.exists())

    def test_cli_revokes_session_on_success_and_failure(self):
        args = ["documents", "--username", "admin", "--out-dir", str(self.out)]
        with patch.object(security, "AUTH_DB", self.store.path), patch.object(core, "DB", self.db), patch("getpass.getpass", return_value="synthetic-test-password"):
            self.assertEqual(exports.main(args), 0)
            with self.store.connect() as db:
                self.assertEqual(db.execute("SELECT count(*) FROM sessions WHERE username='admin'").fetchone()[0], 0)
            with self.assertRaises(SystemExit) as cm:
                exports.main(args)
            self.assertEqual(cm.exception.code, 1)
            with self.store.connect() as db:
                self.assertEqual(db.execute("SELECT count(*) FROM sessions WHERE username='admin'").fetchone()[0], 0)

    def test_cli_no_echo_fallback(self):
        import getpass
        import warnings
        def fallback(*args):
            warnings.warn("synthetic", getpass.GetPassWarning)
            return "not used"
        with patch.object(security, "AUTH_DB", self.store.path), patch("getpass.getpass", side_effect=fallback), patch.object(security.AuthStore, "login") as login:
            with self.assertRaises(SystemExit):
                exports.main(["documents", "--username", "admin", "--out-dir", str(self.out)])
            login.assert_not_called()

    def test_tampered_attachment_denied_without_output(self):
        vault = evidence_vault.EvidenceVault(self.g["analyst"])
        meta = vault.upload("E02", "sample.txt", b"synthetic evidence", synthetic=True)
        with core.connect(self.db) as db:
            db.execute("UPDATE evidence_attachments SET ciphertext=zeroblob(length(ciphertext))")
        with self.assertRaises(evidence_vault.IntegrityError):
            exports.export_file(self.g["admin"], "attachment", self.out, meta["attachment_id"])
        self.assertEqual(list(self.out.iterdir()), [])

    def test_cli_denies_invalid_credentials_and_viewer(self):
        with patch.object(security, "AUTH_DB", self.store.path), patch.object(core, "DB", self.db):
            for user, password in (("admin", "wrong-synthetic-password"), ("viewer", "synthetic-test-password")):
                with patch("getpass.getpass", return_value=password), self.assertRaises(SystemExit) as cm:
                    exports.main(["documents", "--username", user, "--out-dir", str(self.out)])
                self.assertEqual(cm.exception.code, 1)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_write_failure_removes_incomplete_file(self):
        with patch("os.fsync", side_effect=OSError("synthetic write failure")), self.assertRaises(OSError):
            exports.export_file(self.g["admin"], "documents", self.out)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_no_application_download_widgets(self):
        root = Path(exports.__file__).parent
        for source in root.glob("*.py"):
            tree = ast.parse(source.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute):
                    self.assertNotEqual(node.attr, "download_button", source.name)
                if isinstance(node, ast.ImportFrom):
                    self.assertFalse(any(n.name == "download_button" for n in node.names), source.name)
