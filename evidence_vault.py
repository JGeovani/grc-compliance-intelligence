"""Local synthetic evidence vault. No filesystem paths from uploaded filenames."""
import csv
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

import core
from security import AccessDenied

MAX_BYTES = 1024 * 1024
MAX_FILES = 50
MAX_TOTAL_BYTES = 25 * MAX_BYTES
MAX_EVENTS = 5000
ALLOWED = {".txt", ".csv", ".json"}
KEY_PATH = Path(__file__).parent / "data" / "evidence.key"
ZERO_MAC = "0" * 64
META_FIELDS = ("attachment_id", "evidence_id", "filename", "size_bytes", "sha256", "uploader", "created_at")
SCHEMA = """
CREATE TABLE IF NOT EXISTS evidence_attachments (
    attachment_id TEXT PRIMARY KEY,
    evidence_id TEXT NOT NULL REFERENCES evidence(id),
    filename TEXT NOT NULL,
    size_bytes INTEGER NOT NULL CHECK(size_bytes BETWEEN 1 AND 1048576),
    sha256 TEXT NOT NULL,
    uploader TEXT NOT NULL,
    created_at TEXT NOT NULL,
    nonce BLOB NOT NULL UNIQUE CHECK(length(nonce)=12),
    ciphertext BLOB NOT NULL CHECK(length(ciphertext)=size_bytes+16)
);
CREATE TABLE IF NOT EXISTS evidence_custody (
    seq INTEGER PRIMARY KEY,
    occurred_at TEXT NOT NULL,
    actor TEXT NOT NULL,
    action TEXT NOT NULL CHECK(action IN ('UPLOAD','VERIFY','DOWNLOAD_PREPARED')),
    attachment_id TEXT NOT NULL REFERENCES evidence_attachments(attachment_id),
    sha256 TEXT NOT NULL,
    metadata_sha256 TEXT NOT NULL,
    previous_mac TEXT NOT NULL,
    event_mac TEXT NOT NULL
);
"""

class IntegrityError(ValueError):
    """Fail closed when authenticated data or custody history cannot be verified."""

def key_path():
    return Path(os.environ.get("GRC_EVIDENCE_KEY_PATH", KEY_PATH))

def provision_key(path):
    """Explicit offline operation; refuse to replace an existing key."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(secrets.token_bytes(32))

def load_key(path):
    with Path(path).open("rb") as handle:
        raw = handle.read(33)
    if len(raw) != 32:
        raise IntegrityError("Invalid evidence key.")
    return raw

def _derive(master, label):
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None,
                info=b"grc-evidence-v1/" + label).derive(master)

def _canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def _now():
    return datetime.now(timezone.utc).isoformat()

def validate_upload(filename, data):
    if not isinstance(filename, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}\.(txt|csv|json)", filename, re.IGNORECASE):
        raise ValueError("Use a simple ASCII filename ending in .txt, .csv or .json.")
    if filename.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}:
        raise ValueError("Reserved filename.")
    if not isinstance(data, bytes) or not 1 <= len(data) <= MAX_BYTES:
        raise ValueError("Evidence must contain 1 byte to 1 MiB.")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("UTF-8 text required.") from None
    if not text.strip() or any((ord(c) < 32 and c not in "\t\r\n") or 127 <= ord(c) <= 159 for c in text):
        raise ValueError("Empty or unsupported text content.")
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED:
        raise ValueError("Unsupported extension.")
    if ext == ".json":
        def reject_constant(_):
            raise ValueError("Nonstandard JSON constant.")
        try:
            json.loads(text, parse_constant=reject_constant)
        except (ValueError, RecursionError):
            raise ValueError("Invalid JSON document.") from None
    elif ext == ".csv":
        try:
            reader = csv.reader(io.StringIO(text, newline=""), strict=True)
            width = None
            for row in reader:
                if not row or not 1 <= len(row) <= 100:
                    raise ValueError("Invalid CSV row.")
                if width is None:
                    width = len(row)
                if len(row) != width:
                    raise ValueError("Inconsistent CSV columns.")
                if any(cell.lstrip().startswith(("=", "+", "-", "@")) or cell.startswith(("\t", "\r", "\n")) for cell in row):
                    raise ValueError("Potential spreadsheet formula; upload a safe synthetic CSV.")
        except csv.Error:
            raise ValueError("Invalid CSV document.") from None
    return hashlib.sha256(data).hexdigest()

class EvidenceVault:
    def __init__(self, gateway, key_file=None):
        self.gateway = gateway
        self.key_file = Path(key_file) if key_file is not None else key_path()

    def _keys(self):
        master = load_key(self.key_file)
        return _derive(master, b"encryption"), _derive(master, b"custody")

    def _schema(self, db):
        # Individual fixed statements preserve the enclosing transaction.
        for statement in SCHEMA.strip().split(";"):
            if statement.strip():
                db.execute(statement)

    @staticmethod
    def _meta(row):
        return {field: row[field] for field in META_FIELDS}

    @staticmethod
    def _mac(key, event):
        return hmac.new(key, _canonical(event), hashlib.sha256).hexdigest()

    def _check_chain(self, db, mac_key):
        events = db.execute("SELECT * FROM evidence_custody ORDER BY seq LIMIT 5001").fetchall()
        if len(events) > MAX_EVENTS:
            raise IntegrityError("Custody event limit exceeded.")
        previous = ZERO_MAC
        uploaded = {}
        for seq, row in enumerate(events, 1):
            event = dict(row)
            actual = event.pop("event_mac")
            if event["seq"] != seq or event["previous_mac"] != previous or not hmac.compare_digest(actual, self._mac(mac_key, event)):
                raise IntegrityError("Custody chain verification failed.")
            ref = event["attachment_id"]
            if event["action"] == "UPLOAD":
                if ref in uploaded:
                    raise IntegrityError("Duplicate custody origin.")
                uploaded[ref] = (event["sha256"], event["actor"], event["occurred_at"], event["metadata_sha256"])
            elif ref not in uploaded or (uploaded[ref][0], uploaded[ref][3]) != (event["sha256"], event["metadata_sha256"]):
                raise IntegrityError("Custody reference verification failed.")
            previous = actual
        actual_files = {r["attachment_id"]: (r["sha256"], r["uploader"], r["created_at"], hashlib.sha256(_canonical(self._meta(r))).hexdigest())
                        for r in db.execute("SELECT attachment_id,evidence_id,filename,size_bytes,sha256,uploader,created_at FROM evidence_attachments LIMIT 51")}
        if actual_files != uploaded or len(actual_files) > MAX_FILES:
            raise IntegrityError("Attachment inventory does not match custody history.")
        return len(events), previous

    def _append(self, db, mac_key, tail, meta, actor, action):
        count, previous = tail
        if count >= MAX_EVENTS:
            raise ValueError("Custody event limit reached; contact the local operator.")
        event = {"seq": count + 1, "occurred_at": meta["created_at"] if action == "UPLOAD" else _now(),
                 "actor": actor, "action": action, "attachment_id": meta["attachment_id"],
                 "sha256": meta["sha256"], "metadata_sha256": hashlib.sha256(_canonical(meta)).hexdigest(), "previous_mac": previous}
        db.execute("INSERT INTO evidence_custody(seq,occurred_at,actor,action,attachment_id,sha256,metadata_sha256,previous_mac,event_mac) VALUES (?,?,?,?,?,?,?,?,?)",
                   (event["seq"], event["occurred_at"], actor, action, event["attachment_id"],
                    event["sha256"], event["metadata_sha256"], previous, self._mac(mac_key, event)))

    def upload(self, evidence_id, filename, data, *, synthetic=False):
        user = self.gateway.require("evidence_upload")
        if synthetic is not True:
            raise ValueError("Confirm synthetic data before upload.")
        if not isinstance(evidence_id, str) or not 1 <= len(evidence_id) <= 128:
            raise ValueError("Invalid evidence record ID.")
        digest = validate_upload(filename, data)
        enc_key, mac_key = self._keys()
        meta = dict(attachment_id=uuid.uuid4().hex, evidence_id=evidence_id, filename=filename,
                    size_bytes=len(data), sha256=digest, uploader=user["username"], created_at=_now())
        nonce = secrets.token_bytes(12)
        ciphertext = AESGCM(enc_key).encrypt(nonce, data, _canonical(meta))
        with core.connect(self.gateway.path) as db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN IMMEDIATE")
            self._schema(db)
            tail = self._check_chain(db, mac_key)
            if not db.execute("SELECT 1 FROM evidence WHERE id=?", (evidence_id,)).fetchone():
                raise ValueError("Unknown evidence record.")
            count, total = db.execute("SELECT count(*),coalesce(sum(size_bytes),0) FROM evidence_attachments").fetchone()
            if count >= MAX_FILES or total + len(data) > MAX_TOTAL_BYTES:
                raise ValueError("Evidence vault quota reached.")
            db.execute("INSERT INTO evidence_attachments(attachment_id,evidence_id,filename,size_bytes,sha256,uploader,created_at,nonce,ciphertext) VALUES (?,?,?,?,?,?,?,?,?)",
                       tuple(meta[k] for k in META_FIELDS) + (nonce, ciphertext))
            self._append(db, mac_key, tail, meta, user["username"], "UPLOAD")
        return meta

    def list(self):
        user = self.gateway.require("evidence_read")
        _, mac_key = self._keys()
        with core.connect(self.gateway.path) as db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN IMMEDIATE")
            self._schema(db)
            self._check_chain(db, mac_key)
            if user["role"] == "admin":
                rows = db.execute("SELECT attachment_id,evidence_id,filename,size_bytes,sha256,uploader,created_at FROM evidence_attachments ORDER BY created_at")
            else:
                rows = db.execute("SELECT attachment_id,evidence_id,filename,size_bytes,sha256,uploader,created_at FROM evidence_attachments WHERE uploader=? ORDER BY created_at", (user["username"],))
            return [dict(row) for row in rows]

    def _access(self, attachment_id, action):
        user = self.gateway.require("evidence_download" if action == "DOWNLOAD_PREPARED" else "evidence_read")
        if not isinstance(attachment_id, str) or not re.fullmatch(r"[a-f0-9]{32}", attachment_id):
            raise AccessDenied("Attachment unavailable.")
        enc_key, mac_key = self._keys()
        with core.connect(self.gateway.path) as db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN IMMEDIATE")
            self._schema(db)
            tail = self._check_chain(db, mac_key)
            row = db.execute("SELECT * FROM evidence_attachments WHERE attachment_id=?", (attachment_id,)).fetchone()
            if not row or (user["role"] != "admin" and row["uploader"] != user["username"]):
                raise AccessDenied("Attachment unavailable.")
            meta = self._meta(row)
            try:
                data = AESGCM(enc_key).decrypt(row["nonce"], row["ciphertext"], _canonical(meta))
            except (InvalidTag, ValueError):
                raise IntegrityError("Evidence authentication failed.") from None
            if len(data) != meta["size_bytes"] or not hmac.compare_digest(hashlib.sha256(data).hexdigest(), meta["sha256"]):
                raise IntegrityError("Evidence digest verification failed.")
            self._append(db, mac_key, tail, meta, user["username"], action)
        return meta, data

    def verify(self, attachment_id):
        meta, _ = self._access(attachment_id, "VERIFY")
        return meta

    def prepare_download(self, attachment_id):
        return self._access(attachment_id, "DOWNLOAD_PREPARED")

    def custody(self):
        self.gateway.require("audit")
        _, mac_key = self._keys()
        with core.connect(self.gateway.path) as db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN IMMEDIATE")
            self._schema(db)
            self._check_chain(db, mac_key)
            return [dict(row) for row in db.execute("SELECT * FROM evidence_custody ORDER BY seq")]
