# ATI Quality & Usability Improvements — Acceptance Plan

**Scope:** ATI-F01–ATI-F04. Implementation submitted to PR #8; automated and local manual acceptance pending. Preserve SAR-ATI-001 Revision 2 as historical evidence.

| Finding | Implementation | Regression evidence |
|---|---|---|
| ATI-F01 | Validated no-op returns False; genuine INSERT/UPDATE returns True; no new event for equal normalized records | test_audit_trail.py, test_input_security.py, test_app.py |
| ATI-F02 | Admin-only structured field comparison of verified history; changed fields by default; optional unchanged fields; historical no-op message | test_audit_ui.py, test_app.py |
| ATI-F03 | Authentication Unix seconds displayed as UTC ISO 8601 with milliseconds; ISMS timestamp column explicitly labeled UTC | test_audit_ui.py |
| ATI-F04 | Integrity Scope label; raw enum values unchanged | test_audit_ui.py |

No migration, history rewrite, key regeneration or checkpoint format change. No-op detection is inside the existing BEGIN IMMEDIATE transaction after audit preparation, validation and protected actor checks. Gateway authorization remains mandatory. The legacy offline API also suppresses no-op writes. No-op submissions are not ISMS changes; they are not separately logged as attempts. The existing audit record limit still applies before comparison.

## Manual regression acceptance (local synthetic data)

1. ATI-R01: stop app, preserve database/key backups separately, record current verification and verify the existing latest checkpoint using the same key and database. Expected MATCH if no intervening changes; otherwise EXTENDED with an explained sequence.
2. ATI-R02: sign in as Analyst, open Documents & Policies, select D01 and save without changes. Expect "No changes detected. No audit event created."
3. ATI-R03: as Admin, verify ISMS audit trail. Count/head must equal pre-test values; prior checkpoint status unchanged. Existing historical events must remain.
4. ATI-R04: in Structured Change Viewer, select a known genuine update. Confirm field-level previous/new values, actor, timestamp, integrity scope; toggle Show unchanged fields.
5. ATI-R05: select a historical no-op (if present). Expect historical no-op message and no changed fields; unchanged fields visible when toggled.
6. ATI-R06: inspect Authentication & Authorization Events; timestamps show UTC ISO 8601 (Z); history header reads Integrity Scope; CSV export retains original column names and values subject to existing CSV formula protection.
7. ATI-R07: sign in as Analyst, change a synthetic document version once, then save identical values again. As Admin, verify exactly one additional protected event and previous checkpoint EXTENDED. Verify the original prefix is preserved.
8. ATI-R08: confirm Viewer and Analyst cannot access Audit Trail & Exports; Viewer cannot save records. Record results without publishing raw evidence or secrets.

Use the existing local configuration and original checkpoints. Do not run tamper tests on the live database. Independent external retention, independent HMAC authentication, ASVS gap assessment and final release approval remain separate gates.
