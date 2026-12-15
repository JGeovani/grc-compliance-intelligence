"""Local-only authentication and authorization for the synthetic laboratory."""
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

AUTH_DB=Path(os.environ.get("GRC_AUTH_DB_PATH",Path(__file__).parent/"data"/"auth.db"))
ROLES={"viewer":frozenset({"read"}),
       "analyst":frozenset({"read","write","ai","evidence_read","evidence_upload"}),
       "admin":frozenset({"read","write","ai","export","audit","evidence_read","evidence_upload","evidence_download"})}
ITERATIONS=600_000
IDLE=15*60
ABSOLUTE=8*60*60
WINDOW=60
MAX_ATTEMPTS=10
SCHEMA="""
CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, role TEXT NOT NULL CHECK(role IN ('viewer','analyst','admin')), salt BLOB NOT NULL, digest BLOB NOT NULL, enabled INTEGER NOT NULL DEFAULT 1 CHECK(enabled IN (0,1)));
CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, username TEXT NOT NULL REFERENCES users(username), created REAL NOT NULL, touched REAL NOT NULL);
CREATE TABLE IF NOT EXISTS attempts(at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS security_events(id INTEGER PRIMARY KEY, at REAL NOT NULL, actor TEXT, event TEXT NOT NULL);
"""

class AccessDenied(PermissionError):
    pass

def _derive(password,salt):
    return hashlib.pbkdf2_hmac("sha256",password.encode("utf-8"),salt,ITERATIONS)

def _token_hash(token):
    return hashlib.sha256(token.encode("ascii")).hexdigest()

class AuthStore:
    def __init__(self,path=None):
        self.path=Path(path if path is not None else AUTH_DB)

    @contextmanager
    def connect(self):
        if not self.path.is_file():
            raise AccessDenied("Autenticação não provisionada.")
        db=sqlite3.connect(self.path,timeout=10)
        db.row_factory=sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            with db:
                yield db
        finally:
            db.close()

    def provision(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        fd=os.open(self.path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600) if not self.path.exists() else None
        if fd is not None:
            os.close(fd)
        with self.connect() as db:
            db.executescript(SCHEMA)

    @staticmethod
    def _event(db,actor,event,now):
        db.execute("INSERT INTO security_events(at,actor,event) VALUES (?,?,?)",(now,actor,event))

    def add_user(self,username,role,password):
        if not isinstance(username,str) or not re.fullmatch(r"[a-z0-9][a-z0-9_.-]{2,63}",username):
            raise ValueError("Usuário: 3 a 64 caracteres minúsculos, números, ponto, hífen ou underscore.")
        if role not in ROLES:
            raise ValueError("Papel inválido.")
        if not isinstance(password,str) or not 15<=len(password)<=128:
            raise ValueError("Senha deve ter entre 15 e 128 caracteres.")
        salt=secrets.token_bytes(16)
        digest=_derive(password,salt)
        with self.connect() as db:
            db.execute("INSERT INTO users(username,role,salt,digest) VALUES (?,?,?,?)",(username,role,salt,digest))
            self._event(db,username,"ACCOUNT_CREATED_OFFLINE",time.time())

    def reset_password(self,username,password):
        """Offline operator reset; preserve role and enabled flag, revoke sessions."""
        if not isinstance(password,str) or not 15<=len(password)<=128:
            raise ValueError("Senha deve ter entre 15 e 128 caracteres.")
        salt=secrets.token_bytes(16)
        digest=_derive(password,salt)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("UPDATE users SET salt=?,digest=? WHERE username=?",(salt,digest,username)).rowcount!=1:
                raise ValueError("Conta inexistente.")
            db.execute("DELETE FROM sessions WHERE username=?",(username,))
            self._event(db,username,"PASSWORD_RESET_OFFLINE",time.time())

    def disable_user(self,username):
        with self.connect() as db:
            if db.execute("UPDATE users SET enabled=0 WHERE username=?",(username,)).rowcount!=1:
                raise ValueError("Conta inexistente.")
            db.execute("DELETE FROM sessions WHERE username=?",(username,))
            self._event(db,username,"ACCOUNT_DISABLED_OFFLINE",time.time())

    def login(self,username,password,now=None):
        now=time.time() if now is None else now
        # Reserva atômica global antes do KDF; não depende da sessão do navegador.
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("DELETE FROM attempts WHERE at<=?",(now-WINDOW,))
            if db.execute("SELECT count(*) FROM attempts").fetchone()[0]>=MAX_ATTEMPTS:
                return None
            db.execute("INSERT INTO attempts(at) VALUES (?)",(now,))
            row=db.execute("SELECT * FROM users WHERE username=?",(username if isinstance(username,str) and len(username)<=64 else "",)).fetchone()
        valid_input=isinstance(password,str) and 0<len(password)<=128
        candidate=_derive(password if valid_input else "",row["salt"] if row else bytes(16))
        match=hmac.compare_digest(candidate,row["digest"] if row else bytes(32))
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            current=db.execute("SELECT * FROM users WHERE username=?",(row["username"],)).fetchone() if row else None
            if not (valid_input and match and current and current["enabled"] and hmac.compare_digest(current["digest"],row["digest"])):
                self._event(db,None,"LOGIN_FAILED",now)
                return None
            token=secrets.token_urlsafe(32)
            db.execute("DELETE FROM sessions WHERE username=? OR created<=? OR touched<=?",(current["username"],now-ABSOLUTE,now-IDLE))
            db.execute("INSERT INTO sessions VALUES (?,?,?,?)",(_token_hash(token),current["username"],now,now))
            self._event(db,current["username"],"LOGIN_OK",now)
            return token

    def principal(self,token,now=None):
        now=time.time() if now is None else now
        if not isinstance(token,str) or not re.fullmatch(r"[A-Za-z0-9_-]{43}",token):
            raise AccessDenied("Sessão inválida.")
        digest=_token_hash(token)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row=db.execute("SELECT s.*,u.role,u.enabled FROM sessions s JOIN users u USING(username) WHERE token_hash=?",(digest,)).fetchone()
            if row and row["enabled"] and 0<=now-row["created"]<ABSOLUTE and 0<=now-row["touched"]<IDLE:
                db.execute("UPDATE sessions SET touched=? WHERE token_hash=?",(now,digest))
                return {"username":row["username"],"role":row["role"]}
            if row:
                db.execute("DELETE FROM sessions WHERE token_hash=?",(digest,))
                self._event(db,row["username"],"SESSION_EXPIRED",now)
        raise AccessDenied("Sessão inválida ou expirada.")

    def require(self,token,permission,now=None):
        principal=self.principal(token,now)
        if permission not in ROLES.get(principal["role"],()):
            with self.connect() as db:
                self._event(db,principal["username"],"ACCESS_DENIED",time.time() if now is None else now)
            raise AccessDenied("Operação não autorizada.")
        return principal

    def logout(self,token):
        if not isinstance(token,str) or not re.fullmatch(r"[A-Za-z0-9_-]{43}",token):
            return
        with self.connect() as db:
            row=db.execute("SELECT username FROM sessions WHERE token_hash=?",(_token_hash(token),)).fetchone()
            if row:
                db.execute("DELETE FROM sessions WHERE token_hash=?",(_token_hash(token),))
                self._event(db,row["username"],"LOGOUT",time.time())

    def events(self,token):
        self.require(token,"audit")
        with self.connect() as db:
            return [dict(row) for row in db.execute("SELECT id,at,actor,event FROM security_events ORDER BY id DESC LIMIT 500")]
