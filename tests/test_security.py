import tempfile
import os
import unittest
from pathlib import Path
from unittest.mock import patch
import security
import core
import audit_trail
from secure_store import Gateway

class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.store=security.AuthStore(Path(self.tmp.name)/"auth.db")
        self.path=Path(self.tmp.name)/"grc.db"
        self.audit_key=Path(self.tmp.name)/"audit.key"
        ap=patch.dict(os.environ, {"GRC_AUDIT_KEY_PATH":str(self.audit_key)}); ap.start(); self.addCleanup(ap.stop)
        # Menor custo apenas em testes de fluxo; parâmetro de produção testado separadamente.
        p=patch.object(security,"ITERATIONS",1000);p.start();self.addCleanup(p.stop)
        self.store.provision()
        for role in security.ROLES:
            self.store.add_user(role,role,"local-test-password-123")

    def token(self,role):
        return self.store.login(role,"local-test-password-123")

    def test_password_storage(self):
        with self.store.connect() as db:
            rows=db.execute("SELECT salt,digest FROM users").fetchall()
        self.assertEqual(len(set(r["salt"] for r in rows)),3)
        self.assertTrue(all(len(r["digest"])==32 and len(r["salt"])==16 for r in rows))

    def test_wrong_credentials(self):
        self.assertIsNone(self.store.login("viewer","incorrect"))
        self.assertIsNone(self.store.login("unknown","incorrect"))

    def test_unprovisioned_fails(self):
        with self.assertRaises(security.AccessDenied):
            security.AuthStore(Path(self.tmp.name)/"missing.db").login("viewer","incorrect")

    def test_global_rate_limit(self):
        for i in range(security.MAX_ATTEMPTS):
            self.assertIsNone(self.store.login("unknown","incorrect",now=100))
        self.assertIsNone(self.store.login("admin","local-test-password-123",now=101))
        self.assertIsNotNone(self.store.login("admin","local-test-password-123",now=161))

    def test_session_idle_and_absolute(self):
        t=self.store.login("admin","local-test-password-123",now=100)
        self.store.principal(t,now=101)
        with self.assertRaises(security.AccessDenied):
            self.store.principal(t,now=101+security.IDLE)
        t=self.store.login("admin","local-test-password-123",now=200)
        for n in range(200+security.IDLE-1,200+security.ABSOLUTE,security.IDLE-1):
            self.store.principal(t,now=n)
        with self.assertRaises(security.AccessDenied):
            self.store.principal(t,now=200+security.ABSOLUTE)

    def test_revocation(self):
        t=self.token("viewer"); self.store.logout(t)
        with self.assertRaises(security.AccessDenied):
            self.store.principal(t)
        t=self.token("viewer"); self.store.disable_user("viewer")
        with self.assertRaises(security.AccessDenied):
            self.store.principal(t)
        self.assertIsNone(self.token("viewer"))

    def test_new_login_revokes_previous(self):
        t=self.token("viewer"); self.token("viewer")
        with self.assertRaises(security.AccessDenied):
            self.store.principal(t)

    def test_anonymous_no_database(self):
        with self.assertRaises(security.AccessDenied):
            Gateway(self.store,None,self.path).initialize()
        self.assertFalse(self.path.exists())

    def test_viewer_cannot_write_export_audit_or_ai(self):
        g=Gateway(self.store,self.token("viewer"),self.path)
        g.initialize(); s=g.snapshot()
        for call in (lambda:g.save("controls",{}),lambda:g.csv(s["controls"]),lambda:g.pack(s),g.history,g.events,lambda:g.require("ai")):
            with self.assertRaises(security.AccessDenied):
                call()
        self.assertEqual(len(core.read("changes",self.path)),0)

    def test_analyst_write_actor_and_export_denied(self):
        g=Gateway(self.store,self.token("analyst"),self.path)
        g.initialize(); audit_trail.initialize(self.path); s=g.snapshot()
        row=s["documents"].iloc[0].to_dict();row["version"]="9.9"
        g.save("documents",row)
        self.assertEqual(core.read("changes",self.path).iloc[0].actor,"analyst")
        g.require("ai")
        with self.assertRaises(security.AccessDenied):
            g.pack(s)

    def test_admin_export_and_audit(self):
        g=Gateway(self.store,self.token("admin"),self.path)
        g.initialize();s=g.snapshot()
        self.assertTrue(g.pack(s).startswith(b"PK"))
        self.assertTrue(g.events())

    def test_actor_migration_preserves_existing(self):
        with core.connect(self.path) as c:
            c.execute("CREATE TABLE changes(id INTEGER PRIMARY KEY AUTOINCREMENT, changed_at TEXT DEFAULT CURRENT_TIMESTAMP, entity TEXT NOT NULL, record_id TEXT NOT NULL, operation TEXT NOT NULL, old_data TEXT, new_data TEXT)")
            c.execute("INSERT INTO changes(entity,record_id,operation) VALUES ('controls','A.5.1','UPDATE')")
        core.init(self.path);core.init(self.path)
        rows=core.read("changes",self.path)
        self.assertEqual(len(rows),1);self.assertIsNone(rows.iloc[0].actor)

    def test_no_role_escalation(self):
        with self.assertRaises(security.AccessDenied):
            self.store.require(self.token("viewer"),"unknown")
        with self.assertRaises(ValueError):
            self.store.add_user("bad","superuser","local-test-password-123")

    def test_reset_revokes_sessions_and_preserves_role(self):
        for role in security.ROLES:
            token=self.token(role)
            with self.store.connect() as db:
                old=db.execute("SELECT salt,digest FROM users WHERE username=?",(role,)).fetchone()
            self.store.reset_password(role,"new-test-password-456")
            with self.assertRaises(security.AccessDenied):
                self.store.principal(token)
            self.assertIsNone(self.token(role))
            new=self.store.login(role,"new-test-password-456")
            self.assertEqual(self.store.principal(new)["role"],role)
            with self.store.connect() as db:
                row=db.execute("SELECT salt,digest FROM users WHERE username=?",(role,)).fetchone()
                self.assertNotEqual(row["salt"],old["salt"])
                self.assertNotEqual(row["digest"],old["digest"])
                self.assertEqual(db.execute("SELECT count(*) FROM security_events WHERE actor=? AND event='PASSWORD_RESET_OFFLINE'",(role,)).fetchone()[0],1)

    def test_reset_does_not_enable_disabled_account(self):
        self.store.disable_user("viewer")
        self.store.reset_password("viewer","new-test-password-456")
        self.assertIsNone(self.store.login("viewer","new-test-password-456"))

    def test_reset_invalid_or_missing_leaves_account_unchanged(self):
        token=self.token("admin")
        with self.assertRaises(ValueError):
            self.store.reset_password("admin","short")
        with self.assertRaises(ValueError):
            self.store.reset_password("nonexistent","new-test-password-456")
        self.assertEqual(self.store.principal(token)["role"],"admin")
