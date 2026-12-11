# Audit Trail Integrity & External Audit Checkpoint

## Scope and trust model

Protects the ISMS change history (`changes`), not the separate authentication events, evidence custody chain, current record contents or whole database. Local synthetic laboratory; the OS operator and application process are trusted. HMAC authenticates with a shared secret; it is not a digital signature, trusted timestamp or non-repudiation proof.

## Enrollment and atomic writes

An explicit offline command creates a separate random 32-byte audit key and a unique enrollment ID. All existing history rows are sealed as a SHA-256 legacy baseline with an authenticated header. No existing record is modified, no historical actor invented, and no pre-enrollment integrity is asserted. New changes use HMAC-SHA256 over canonical event content, sequence, enrollment ID and previous MAC, with domain separation for header, event and checkpoint. The original record, old/new values, actor and chain link commit in a single SQLite transaction. The Gateway requires enrollment for every ISMS write and verifies the whole history before writing; invalid history, missing key, incomplete chain or quota failure rejects the write. Maximum 10,000 legacy plus protected records. Direct offline core API before enrollment is retained for compatibility; it is not an authorized app path.

## Initial setup (Windows PowerShell)

Stop Streamlit, back up the matching ISMS/auth databases and existing evidence key separately. If the ISMS database has never been created, start the application once, sign in, then stop it. Update to the development branch. Use a trusted location outside the repository for the new key, and keep the same environment variable for CLI and application. Example:

```powershell
New-Item -ItemType Directory -Force "$HOME\GRC-Audit-Keys" | Out-Null
$env:GRC_AUDIT_KEY_PATH = "$HOME\GRC-Audit-Keys\audit.key"
.\.venv\Scripts\python.exe manage_audit.py init
.\.venv\Scripts\python.exe manage_audit.py verify
```

Default key if the environment variable is unset: data/audit.key (Git-ignored). Protect the key with OS ACLs (NTFS on Windows); back it up separately from the database. Never replace an existing key or re-enroll a database to clear errors. A failure during enrollment may leave a key without committed state; stop and investigate backups, do not delete the key to force a reset. Lost key or incompatible database/key restores fail verification. Rotation/recovery tooling is not implemented. Existing evidence key is independent and must not be replaced.

## External checkpoint

A checkpoint authenticates the enrollment ID, header MAC, protected sequence, chain head and creation timestamp. The CLI writes a new JSON file outside the repository and database directory, refusing overwrite. It contains no record contents or secret key. Retain the latest checkpoint on separately controlled storage (preferably offline removable media or independent custodian). Copying it to an ordinary folder on the same machine is a demonstration only, not independent custody. Example, using a separate directory:

```powershell
New-Item -ItemType Directory -Force "$HOME\GRC-Audit-Checkpoints" | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$checkpoint = "$HOME\GRC-Audit-Checkpoints\checkpoint-$stamp.json"
.\.venv\Scripts\python.exe manage_audit.py create-checkpoint --out "$checkpoint"
.\.venv\Scripts\python.exe manage_audit.py verify-checkpoint --file "$checkpoint"
```

Expected checkpoint_status: MATCH (same sequence/head) or EXTENDED (valid chain extends the checkpoint's authenticated prefix). Mismatch, foreign enrollment, bad MAC, or history shorter than checkpoint: nonzero exit. A checkpoint is never automatically renewed, and verification must explicitly use the latest trusted external copy. It cannot detect all truncation after the last checkpoint, deletion/replacement of the checkpoint, coordinated compromise of the key and operator, or changes to current ISMS tables that bypass the audit history. No automatic write gate against an external checkpoint is enabled. Do not upload keys or checkpoints to GitHub.

## Manual acceptance

1. Stop application, back up, enroll once, verify and create a baseline checkpoint.
2. Start Streamlit with the same key setting; sign in as Analyst and update a synthetic document record. Confirm successful save.
3. As Admin, open Audit Trail & Exports and click Verify ISMS audit trail; confirm legacy/protected counts and actor, old/new record, integrity scope.
4. Stop app; verify the baseline checkpoint returns EXTENDED; create a new checkpoint and verify MATCH.
5. Run the automated suite with disposable test databases and isolated key paths. Verify negative scenarios only in automated disposable test databases (tamper, deletion, old backup, wrong key, atomic rollback). Do not modify the actual database to test tampering.
6. Retain sanitized results and latest checkpoint separately; report local outcomes. A PASS does not constitute an independent audit.

## Security requirements

SEC-15: authenticate baseline and post-enrollment ISMS change records, fail closed before writes, atomic append. SEC-16: external authenticated checkpoint and explicit prefix verification. SEC-17: restrict verified history to Admin; key enrollment/checkpoint CLI remains within the trusted OS operator boundary.

## Acceptance record

The author completed ATI manual acceptance on 2026-12-10: 11/11 PASS. [SAR-ATI-001 — Revision 2](acceptance/ATI_ACCEPTANCE_REPORT.md) (2026-12-11) documents the nine-file evidence package, archive fingerprint, structural checkpoint and verification consistency (sequences 0/7), complete audit record comparison and supplementary Git metadata. The original baseline MATCH remains author-reported; the later EXTENDED and latest MATCH outputs were inspected, not independently HMAC-authenticated. Six no-op updates were confirmed; subsequent implementation remediation passed automated tests, local regression remains pending, and existing history must remain intact. The observed local baseline had zero legacy records; nonempty legacy preservation is verified by automated tests. Independent external retention remains an operational requirement; no key or raw checkpoint is published.

## Audit quality improvements

Validated unchanged records return a no-op result after authorization (Gateway), audit integrity and input checks; no SQL upsert or audit append occurs. The Admin Structured Change Viewer compares verified old/new JSON fields, identifies historical no-ops, and handles malformed legacy data without rewriting it. Authentication timestamps are formatted for display in UTC only. The raw history CSV and checkpoint schema are unchanged. See [ATI regression acceptance plan](acceptance/ATI_IMPROVEMENT_PLAN.md).
