# Secure Evidence Management — Local Laboratory

## Scope

Synthetic UTF-8 TXT, CSV and JSON attachments only; no real or confidential data. Attachments are linked to an existing evidence record (e.g. E02). No binary documents, archives, inline rendering, external URLs, AI ingestion, overwrite or deletion. Files are untrusted; structural validation does not constitute antivirus or malware analysis. CSV rejects potential formula prefixes (including signed numeric cells as a conservative limitation).

## Security architecture

Authorization Gateway -> validation -> AES-256-GCM -> SQLite encrypted BLOB + metadata -> HMAC-SHA256 custody event, all database changes in one transaction. HKDF derives separate encryption and custody keys from a 32-byte random master key; each attachment has a random 96-bit nonce with uniqueness enforced by SQLite. AES-GCM authenticates metadata (ID, linked evidence, filename, size, SHA-256, uploader, UTC timestamp) as associated data. SHA-256 is computed over original bytes, verified on retrieval. No user-supplied filesystem path; filename is metadata only. Quotas: 1 MiB/file, 50 attachments, 25 MiB total plaintext, 5,000 custody events. The Streamlit upload request limit is also 1 MB; this may apply before the backend byte limit.

## Provisioning (Windows PowerShell)

Stop Streamlit, back up the existing databases and install dependencies. Run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage_evidence.py init-key
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

The default key is data/evidence.key, excluded from Git. Prefer setting GRC_EVIDENCE_KEY_PATH to an absolute path in an operator-controlled directory outside the repository before provisioning and starting Streamlit. Protect the directory and key with OS ACLs (including NTFS permissions); separate the key backup from encrypted database backups. Never print, upload or share the key. Provisioning refuses overwrite and refuses to create a new key if the selected database already contains attachments. Lost key means lost access; do not generate a replacement for an existing vault. Key rotation and recovery tooling are not implemented. Backup and restore the matching database and key with the application stopped.

## Access control

| Operation | Viewer | Analyst | Admin |
|---|---|---|---|
| List attachments | No | Own | All |
| Upload synthetic attachment | No | Yes | Yes |
| Verify attachment integrity | No | Own | All |
| Prepare verified download | No | No | Yes |
| Verify/list custody chain | No | No | Yes |

The Gateway rechecks permissions for each vault operation; the analyst's ownership check is server-side. The local OS operator and Python process are trusted. SED-001 removes browser attachment download preparation; use the authenticated offline CLI in [Secure Export](SECURE_EXPORT.md). Logout cannot revoke already-delivered local files. No actual receipt is inferred from a preparation event.

## Custody and tamper detection

UPLOAD, VERIFY and DOWNLOAD_PREPARED events carry sequence, UTC timestamp, authenticated actor, attachment ID, plaintext digest, metadata digest, previous MAC and event MAC. Verification checks sequence, keyed MACs, linkage, metadata digests and attachment inventory. Each successful operation and its event commit together. No event claims audit validity or proves physical custody. This local chain detects modifications under the assumption that the master key remains secret; coordinated deletion of the tail or restoration of an older database may be undetectable without external anchoring. It does not make the existing ISMS audit trail tamper-proof. Denied and failed integrity operations are not represented as successful custody events. Metadata and other SQLite tables remain plaintext. The vault is not full-disk or whole-database encryption.

## Manual Acceptance

1. Sign in as analyst, open Secure Evidence Management and upload a synthetic TXT linked to E02. Confirm the upload checkbox.
2. Verify integrity; sign in as another analyst and confirm the first analyst's attachment is not visible. Viewer cannot open the module.
3. Sign in as admin, verify integrity and record the synthetic attachment ID. Stop Streamlit and export via manage_exports.py attachment as described in [Secure Export](SECURE_EXPORT.md); compare the local file SHA-256 with the displayed digest using Get-FileHash.
4. Verify the custody chain and confirm the event names, actor and sequence. Do not manipulate the live database or key.
5. Run unit tests and review CI/SAST/SCA/secret scans; exercise tampering only in isolated test databases.

References: [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html), [cryptography AEAD](https://cryptography.io/en/latest/hazmat/primitives/aead/).

## Acceptance record

The author completed the defined manual SEM acceptance on 2026-12-09: 11/11 PASS. See [SAR-SEM-001](acceptance/SEM_ACCEPTANCE_REPORT.md) for reported criteria, matching digests, verified CI results and limitations. The result does not replace independent security testing or approval for production.
