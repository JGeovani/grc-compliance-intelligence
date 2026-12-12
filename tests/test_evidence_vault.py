import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import core
import reporting
from io import BytesIO
from zipfile import ZipFile
from security import AccessDenied
import security
from secure_store import Gateway
from evidence_vault import EvidenceVault, IntegrityError, MAX_BYTES, provision_key, validate_upload

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.path, self.key = root / "grc.db", root / "evidence.key"
        core.init(self.path)
        provision_key(self.key)
        self.store = security.AuthStore(root / "auth.db")
        self.store.provision()
        p = patch.object(security, "ITERATIONS", 1000)
        p.start()
        self.addCleanup(p.stop)
        self.vaults = {}
        for user, role in [("admin", "admin"), ("analyst", "analyst"), ("other", "analyst"), ("viewer", "viewer")]:
            self.store.add_user(user, role, "synthetic-test-password")
            self.vaults[user] = EvidenceVault(Gateway(self.store, self.store.login(user, "synthetic-test-password"), self.path), self.key)

    def upload(self, data=b"synthetic evidence"):
        return self.vaults["analyst"].upload("E02", "sample.txt", data, synthetic=True)

    def test_upload_encryption_and_exact_download(self):
        original = b"synthetic evidence"
        meta = self.upload(original)
        with core.connect(self.path) as db:
            blob = db.execute("SELECT ciphertext FROM evidence_attachments").fetchone()[0]
            self.assertNotIn(original, blob)
        self.assertEqual(self.vaults["admin"].prepare_download(meta["attachment_id"])[1], original)
        self.assertEqual([r["action"] for r in self.vaults["admin"].custody()], ["UPLOAD", "DOWNLOAD_PREPARED"])

    def test_consent_and_link_required(self):
        with self.assertRaises(ValueError):
            self.vaults["analyst"].upload("E02", "sample.txt", b"test")
        with self.assertRaises(ValueError):
            self.vaults["analyst"].upload("missing", "sample.txt", b"test", synthetic=True)
        self.assertEqual(self.vaults["admin"].list(), [])

    def test_filename_allowlist(self):
        for name in ("../x.txt", "C:\\x.txt", "x.exe", "x.pdf", "x.txt.exe", "x:y.txt", "NUL.txt", "x..txt"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_upload(name, b"test")

    def test_content_and_size_validation(self):
        for name, data in [("x.txt", b""), ("x.txt", b"x"*(MAX_BYTES+1)), ("x.txt", b"\xff"),
                           ("x.txt", b"\x00"), ("x.json", b"{bad"), ("x.json", b"NaN"),
                           ("x.csv", b"a,b\n1"), ("x.csv", b"a,b\n1,=1+1")]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_upload(name, data)

    def test_access_control_and_ownership(self):
        meta = self.upload()
        aid = meta["attachment_id"]
        self.assertEqual(self.vaults["other"].list(), [])
        with self.assertRaises(AccessDenied):
            self.vaults["other"].verify(aid)
        with self.assertRaises(AccessDenied):
            self.vaults["analyst"].prepare_download(aid)
        with self.assertRaises(AccessDenied):
            self.vaults["viewer"].list()
        with self.assertRaises(AccessDenied):
            self.vaults["viewer"].upload("E02", "x.txt", b"test", synthetic=True)
        with self.assertRaises(AccessDenied):
            self.vaults["analyst"].custody()
        self.assertEqual(self.vaults["analyst"].verify(aid), meta)

    def test_tampered_ciphertext(self):
        aid = self.upload()["attachment_id"]
        with core.connect(self.path) as db:
            blob = db.execute("SELECT ciphertext FROM evidence_attachments").fetchone()[0]
            db.execute("UPDATE evidence_attachments SET ciphertext=?", (bytes([blob[0]^1])+blob[1:],))
        with self.assertRaises(IntegrityError):
            self.vaults["admin"].prepare_download(aid)
        self.assertEqual(len(self.vaults["admin"].custody()), 1)

    def test_tampered_metadata(self):
        aid = self.upload()["attachment_id"]
        with core.connect(self.path) as db:
            db.execute("UPDATE evidence_attachments SET filename='changed.txt'")
        with self.assertRaises(IntegrityError):
            self.vaults["admin"].verify(aid)
        with self.assertRaises(IntegrityError):
            self.vaults["admin"].list()

    def test_tampered_custody(self):
        self.upload()
        with core.connect(self.path) as db:
            db.execute("UPDATE evidence_custody SET actor='modified'")
        with self.assertRaises(IntegrityError):
            self.vaults["admin"].custody()

    def test_deleted_upload_event(self):
        self.upload()
        with core.connect(self.path) as db:
            db.execute("DELETE FROM evidence_custody")
        with self.assertRaises(IntegrityError):
            self.vaults["admin"].list()

    def test_key_missing_wrong_and_no_overwrite(self):
        aid = self.upload()["attachment_id"]
        with self.assertRaises(FileExistsError):
            provision_key(self.key)
        wrong = self.key.with_name("wrong.key")
        provision_key(wrong)
        vault = EvidenceVault(self.vaults["admin"].gateway, wrong)
        with self.assertRaises(IntegrityError):
            vault.verify(aid)
        with self.assertRaises(FileNotFoundError):
            EvidenceVault(vault.gateway, self.key.with_name("missing.key")).list()

    def test_quota_and_no_partial_event(self):
        with patch("evidence_vault.MAX_FILES", 1):
            self.upload()
            with self.assertRaises(ValueError):
                self.upload()
        self.assertEqual(len(self.vaults["admin"].custody()), 1)

    def test_review_package_excludes_attachment_bytes(self):
        self.upload()
        snapshot = core.snapshot(self.path)
        self.assertNotIn("evidence_attachments", snapshot)
        with ZipFile(BytesIO(reporting.audit_pack(snapshot))) as archive:
            self.assertFalse(any("attachment" in name or "custody" in name for name in archive.namelist()))
            self.assertFalse(any(b"synthetic evidence" in archive.read(name) for name in archive.namelist()))
        self.assertEqual(len(core.read("evidence", self.path)), 9)

    def test_revoked_session_cannot_access(self):
        aid = self.upload()["attachment_id"]
        self.store.logout(self.vaults["admin"].gateway.token)
        with self.assertRaises(AccessDenied):
            self.vaults["admin"].prepare_download(aid)
