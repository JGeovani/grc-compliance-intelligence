# Secure Export & Delivery — SED-001

**Status:** implemented; automated execution and manual acceptance pending.  
**Scope:** local synthetic laboratory only. Related: BRS-F01, SEC-02, G06, ASVS 5.0.0-8.2.1/8.2.2/8.3.1. No ASVS level or production approval.

## Architecture

The maintainer approved offline authenticated delivery. All application download widgets are removed from app.py, iso_catalog.py, evidence_ui.py and ai_ui.py. The application still displays authorized records and supports writes, integrity verification and AI analysis. The session-only AI JSON is displayed as literal code for manual copy; no new database persistence or server file URL. No change to the existing authentication schema, stored values, audit chain, checkpoint, evidence key, original attachment bytes, CSV encoding/columns or ZIP manifest contract.

```mermaid
flowchart TD
    U[Trusted local operator] --> C[manage_exports.py]
    C --> A[AuthStore: password and fresh session]
    A --> G[Gateway: permission checks]
    G --> R[Existing report generators / verified history / EvidenceVault]
    R --> V[Recheck session and permission]
    V --> F[Exclusive local file creation]
    C --> L[Logout in finally]
```

The CLI is not a sandbox against a local OS operator who can access SQLite directly. It uses the existing global login throttle and single-session-per-account policy. Stop Streamlit before export (operator procedure, not enforced process detection); a new login invalidates the previous session. Restart the application after export. Do not use old running instances or retain prior prepared media. The output directory must already exist outside the checkout; the operator must verify its ACLs, trust its contents and avoid shared/synced directories. POSIX file creation mode is 0600; Windows ACL inheritance must be checked separately. Exclusive creation prevents overwrite, including existing symlinks at the destination. No arbitrary output filename, no stdout file content, no password argument, no echo fallback. Authorization is checked before reading data and again before writing; concurrent revocation after the final check is not an atomic filesystem/database guarantee. Delivered files cannot be recalled. A failed write or final authorization check may leave a legitimate DOWNLOAD_PREPARED custody event, which never proves receipt. Partial output is removed on handled write failure; abrupt termination may leave a partial file. No new export audit event is claimed for ordinary reports; existing login/logout/access-denied events remain.

## Commands (Windows PowerShell)

Use the same configured GRC_DB_PATH, GRC_AUTH_DB_PATH, GRC_AUDIT_KEY_PATH and GRC_EVIDENCE_KEY_PATH as the application. Do not initialize or replace keys or databases. Stop Streamlit with Ctrl+C. Create a protected directory outside the repository; verify NTFS permissions.

```powershell
$out = Join-Path $HOME "GRC-Exports"
New-Item -ItemType Directory -Path $out -Force | Out-Null
python manage_exports.py documents --username admin-local --out-dir $out
python manage_exports.py history --username admin-local --out-dir $out
python manage_exports.py review --username admin-local --out-dir $out
```

Use your actual admin username. Each command prompts for the password without echo. Run in an interactive terminal, not a pipe or redirected stdin. If a target exists, use another protected directory; never delete an original to force export. Existing application data is required. No initialization is performed by this CLI. For attachments, record the synthetic attachment ID in the authorized vault UI before stopping the app:

```powershell
python manage_exports.py attachment --username admin-local --out-dir $out --attachment-id YOUR_ATTACHMENT_ID
Get-FileHash (Join-Path $out "sample.txt") -Algorithm SHA256
```

Replace the example ID and filename with the actual synthetic attachment values. Compare the hash to the vault metadata; never share original bytes, IDs or keys.

| Kind | Existing filename / format | Permission |
|---|---|---|
| controls, requirements, risks, documents, evidence, actions, awareness | kind.csv (UTF-8 BOM, original columns and formula neutralization) | export |
| history | history.csv (verified history, raw schema and integrity_scope) | audit + export |
| alerts | alerts.csv | export |
| catalog | catalogo-iso.csv | export |
| checklist | checklist-iso.csv | export |
| review | grc-review-YYYY-MM-DD.zip (original manifest schema 1) | export |
| prompt | grc_prompt.txt (original UTF-8 prompt) | export |
| attachment | original authenticated filename and exact bytes | evidence_download |
| AI analysis (browser copy only) | analysis-EVIDENCE_ID.json (same JSON serialization) | ai, current session |

All CLI kinds require admin under the existing role model. The AI analysis is intentionally not available via CLI because it is session-only; use the code widget's copy control and save locally before logout. Viewers can still copy authorized visible data; this is not DLP. Review ZIP does not include original attachments. Historical SEM/ATI acceptance reports describe their original implementation and are not rewritten.

## Acceptance

See [BRS-F01 decision record](acceptance/BRS_F01_REMEDIATION_PLAN.md) and [SED acceptance plan](acceptance/SED_ACCEPTANCE_PLAN.md). The new browser A12 checks authorized history and absence of download widgets on sampled surfaces, then stops the disposable server and exercises the CLI. Historical D01/D02 access/denial observations remain valid for their original commits. The new architecture has no prepared protected media URL to replay; do not report this as an HTTP denial. No release until exact-commit CI, manual acceptance and remaining risk dispositions are reviewed.
