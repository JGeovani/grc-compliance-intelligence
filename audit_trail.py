"""Authenticated ISMS change history and independently retained checkpoints."""
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from itertools import zip_longest
from pathlib import Path

KEY_PATH = Path(__file__).parent / "data" / "audit.key"
MAX_RECORDS = 10000
MAX_CHECKPOINT_BYTES = 8192
FIELDS = ("id", "changed_at", "entity", "record_id", "operation", "old_data", "new_data", "actor")
HEADER_FIELDS = ("schema_version", "audit_id", "initialized_at", "legacy_count", "legacy_last_id", "legacy_sha256")
CHECKPOINT_FIELDS = ("schema_version", "audit_id", "header_mac", "sequence", "head_mac", "created_at")
SCHEMA = (
    """CREATE TABLE audit_state (
        singleton INTEGER PRIMARY KEY CHECK(singleton=1),
        schema_version INTEGER NOT NULL CHECK(schema_version=1),
        audit_id TEXT NOT NULL, initialized_at TEXT NOT NULL,
        legacy_count INTEGER NOT NULL, legacy_last_id INTEGER NOT NULL,
        legacy_sha256 TEXT NOT NULL, header_mac TEXT NOT NULL)""",
    """CREATE TABLE audit_chain (
        seq INTEGER PRIMARY KEY CHECK(seq>0),
        change_id INTEGER NOT NULL UNIQUE REFERENCES changes(id),
        previous_mac TEXT NOT NULL, event_mac TEXT NOT NULL)""",
)

class AuditIntegrityError(ValueError):
    pass

class AuditNotInitialized(AuditIntegrityError):
    pass

def key_path():
    return Path(os.environ.get("GRC_AUDIT_KEY_PATH", KEY_PATH))

def _canonical(value):
    try:
        return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, RecursionError):
        raise AuditIntegrityError("Invalid audit record encoding.") from None

def _now():
    return datetime.now(timezone.utc).isoformat()

def _mac(key, domain, payload):
    return hmac.new(key, b"grc-audit-v1/" + domain + b"\x00" + _canonical(payload), hashlib.sha256).hexdigest()

def _matches(actual, expected):
    return isinstance(actual, str) and re.fullmatch(r"[a-f0-9]{64}", actual) is not None and hmac.compare_digest(actual, expected)

def _load_key(path):
    try:
        with Path(path).open("rb") as handle:
            key = handle.read(33)
    except FileNotFoundError:
        raise AuditIntegrityError("Audit key missing; restore the original key.") from None
    if len(key) != 32:
        raise AuditIntegrityError("Invalid audit key.")
    return key

def _tables(db):
    return {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('audit_state','audit_chain')")}

@contextmanager
def _connect(path):
    if not Path(path).is_file():
        raise AuditNotInitialized("ISMS database not found. Start and stop the application first.")
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            db.execute("BEGIN IMMEDIATE")
            yield db
    finally:
        db.close()

def _row(row):
    return {field: row[field] for field in FIELDS}

def _legacy(db, last_id=None):
    digest = hashlib.sha256()
    count, last = 0, 0
    if last_id is None:
        records = db.execute("SELECT * FROM changes ORDER BY id")
    else:
        records = db.execute("SELECT * FROM changes WHERE id<=? ORDER BY id", (last_id,))
    for record in records:
        item = _row(record)
        if item["id"] <= last or count >= MAX_RECORDS:
            raise AuditIntegrityError("Invalid legacy history or record limit exceeded.")
        digest.update(_canonical(item) + b"\n")
        count, last = count + 1, item["id"]
    return count, last, digest.hexdigest()

def initialize(path, key_file=None):
    """Explicit offline enrollment; never silently reseal or replace a key."""
    key_file = Path(key_file) if key_file is not None else key_path()
    with _connect(path) as db:
        if _tables(db) or key_file.exists():
            raise AuditIntegrityError("Audit enrollment or key already exists; verify or restore, never re-enroll.")
        count, last, digest = _legacy(db)
        header = dict(schema_version=1, audit_id=uuid.uuid4().hex, initialized_at=_now(),
                      legacy_count=count, legacy_last_id=last, legacy_sha256=digest)
        key = secrets.token_bytes(32)
        key_file.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(key_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(key)
            handle.flush()
            os.fsync(handle.fileno())
        # A failure after key creation leaves an orphan key, not a silently reset audit.
        for statement in SCHEMA:
            db.execute(statement)
        db.execute("INSERT INTO audit_state(singleton,schema_version,audit_id,initialized_at,legacy_count,legacy_last_id,legacy_sha256,header_mac) VALUES (1,?,?,?,?,?,?,?)",
                   tuple(header[k] for k in HEADER_FIELDS) + (_mac(key, b"header", header),))
    return verify(path, key_file)

def _event(header, seq, change, previous):
    return {"audit_id": header["audit_id"], "seq": seq, "change": change, "previous_mac": previous}

def _verify(db, key, checkpoint=None):
    if _tables(db) != {"audit_state", "audit_chain"}:
        raise AuditNotInitialized("Audit trail not enrolled or audit tables missing.")
    state = db.execute("SELECT * FROM audit_state WHERE singleton=1").fetchone()
    if state is None:
        raise AuditIntegrityError("Audit state missing.")
    header = {field: state[field] for field in HEADER_FIELDS}
    header_mac = state["header_mac"]
    if not _matches(header_mac, _mac(key, b"header", header)):
        raise AuditIntegrityError("Audit enrollment authentication failed.")
    if header["schema_version"] != 1:
        raise AuditIntegrityError("Unsupported audit schema.")
    legacy = _legacy(db, header["legacy_last_id"])
    if legacy != (header["legacy_count"], header["legacy_last_id"], header["legacy_sha256"]):
        raise AuditIntegrityError("Legacy baseline integrity failed.")
    previous = header_mac
    sequence = 0
    checkpoint_head = previous if checkpoint is not None and checkpoint["sequence"] == 0 else None
    changes = db.execute("SELECT * FROM changes WHERE id>? ORDER BY id", (header["legacy_last_id"],))
    chain = db.execute("SELECT * FROM audit_chain ORDER BY seq")
    for row, link in zip_longest(changes, chain):
        sequence += 1
        if row is None or link is None or sequence + legacy[0] > MAX_RECORDS:
            raise AuditIntegrityError("Change history and chain inventory differ or limit exceeded.")
        change = _row(row)
        expected = _mac(key, b"event", _event(header, sequence, change, previous))
        if link["seq"] != sequence or link["change_id"] != change["id"] or link["previous_mac"] != previous or not _matches(link["event_mac"], expected):
            raise AuditIntegrityError("Audit event integrity failed.")
        previous = expected
        if checkpoint is not None and sequence == checkpoint["sequence"]:
            checkpoint_head = previous
    result = dict(audit_id=header["audit_id"], initialized_at=header["initialized_at"],
                  legacy_count=legacy[0], protected_events=sequence, header_mac=header_mac,
                  head_mac=previous, status="VERIFIED")
    if checkpoint is not None:
        if checkpoint["audit_id"] != result["audit_id"] or checkpoint["header_mac"] != header_mac:
            raise AuditIntegrityError("Checkpoint belongs to a different enrollment.")
        if checkpoint["sequence"] > sequence or checkpoint_head != checkpoint["head_mac"]:
            raise AuditIntegrityError("Checkpoint mismatch: history rollback or divergence.")
        result["checkpoint_status"] = "MATCH" if sequence == checkpoint["sequence"] else "EXTENDED"
        result["checkpoint_sequence"] = checkpoint["sequence"]
    return result

def prepare_write(db, *, required, key_file=None):
    """Called inside the same BEGIN IMMEDIATE transaction as the ISMS write."""
    if not _tables(db) and not required:
        return None  # Offline legacy API only, never an authenticated Gateway write.
    key = _load_key(key_file if key_file is not None else key_path())
    status = _verify(db, key)
    if status["legacy_count"] + status["protected_events"] >= MAX_RECORDS:
        raise AuditIntegrityError("Audit record limit reached; contact the operator.")
    return key, status

def append(db, prepared, change_id):
    if prepared is None:
        return
    key, status = prepared
    row = db.execute("SELECT * FROM changes WHERE id=?", (change_id,)).fetchone()
    change = _row(row)
    if not isinstance(change["actor"], str) or not change["actor"].strip():
        raise AuditIntegrityError("Protected changes require an actor.")
    seq = status["protected_events"] + 1
    previous = status["head_mac"]
    event = _event({"audit_id": status["audit_id"]}, seq, change, previous)
    db.execute("INSERT INTO audit_chain(seq,change_id,previous_mac,event_mac) VALUES (?,?,?,?)",
               (seq, change_id, previous, _mac(key, b"event", event)))

def verify(path, key_file=None):
    key = _load_key(key_file if key_file is not None else key_path())
    with _connect(path) as db:
        return _verify(db, key)

def verified_history(path, key_file=None):
    key = _load_key(key_file if key_file is not None else key_path())
    with _connect(path) as db:
        status = _verify(db, key)
        rows = [dict(row) for row in db.execute("SELECT * FROM changes ORDER BY id")]
        # Legacy records are sealed as a baseline, not individually attested.
        for index, row in enumerate(rows):
            row["integrity_scope"] = "LEGACY_BASELINE" if index < status["legacy_count"] else "PROTECTED_EVENT"
        return status, rows

def make_checkpoint(path, key_file=None):
    key = _load_key(key_file if key_file is not None else key_path())
    with _connect(path) as db:
        state = _verify(db, key)
        body = dict(schema_version=1, audit_id=state["audit_id"], header_mac=state["header_mac"],
                    sequence=state["protected_events"], head_mac=state["head_mac"], created_at=_now())
        return dict(body, checkpoint_mac=_mac(key, b"checkpoint", body))

def write_checkpoint(path, destination, key_file=None):
    destination = Path(destination).resolve()
    # The output is a separate, operator-retained file; never overwrite an anchor.
    if destination.suffix.lower() != ".json" or destination.is_relative_to(Path(path).resolve().parent) or destination.is_relative_to(Path(__file__).resolve().parent):
        raise ValueError("Choose a new JSON checkpoint outside the repository and database directory.")
    checkpoint = make_checkpoint(path, key_file)
    with destination.open("x", encoding="utf-8") as handle:
        json.dump(checkpoint, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return checkpoint

def read_checkpoint(path):
    with Path(path).open("rb") as handle:
        data = handle.read(MAX_CHECKPOINT_BYTES + 1)
    if len(data) > MAX_CHECKPOINT_BYTES:
        raise AuditIntegrityError("Checkpoint exceeds size limit.")
    try:
        value = json.loads(data)
    except (ValueError, RecursionError):
        raise AuditIntegrityError("Invalid checkpoint JSON.") from None
    return value

def verify_checkpoint(path, checkpoint, key_file=None):
    key = _load_key(key_file if key_file is not None else key_path())
    if not isinstance(checkpoint, dict) or set(checkpoint) != set(CHECKPOINT_FIELDS) | {"checkpoint_mac"}:
        raise AuditIntegrityError("Invalid checkpoint fields.")
    if type(checkpoint["schema_version"]) is not int or checkpoint["schema_version"] != 1 or type(checkpoint["sequence"]) is not int or not 0 <= checkpoint["sequence"] <= MAX_RECORDS:
        raise AuditIntegrityError("Invalid checkpoint version or sequence.")
    if any(not isinstance(checkpoint[k], str) or len(checkpoint[k]) > 128 for k in ("audit_id", "header_mac", "head_mac", "created_at", "checkpoint_mac")):
        raise AuditIntegrityError("Invalid checkpoint metadata.")
    body = {field: checkpoint[field] for field in CHECKPOINT_FIELDS}
    if not _matches(checkpoint["checkpoint_mac"], _mac(key, b"checkpoint", body)):
        raise AuditIntegrityError("Checkpoint authentication failed.")
    with _connect(path) as db:
        return _verify(db, key, checkpoint=body)
