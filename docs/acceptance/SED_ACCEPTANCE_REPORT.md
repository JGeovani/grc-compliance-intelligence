# Security Acceptance Report — Secure Export & Delivery

**Report ID:** SAR-SED-001  
**Revision:** 1 — Interim SED-04 acceptance  
**Acceptance date:** 2026-12-14 (America/Fortaleza)  
**Version:** v0.5 development  
**Executor:** Project author / local operator  
**Environment:** Local Windows / PowerShell / Streamlit / SQLite laboratory; synthetic evidence only  
**Repository reference:** PR #8; verified remote implementation baseline `0536a3d434994d20a883339521e9aac7ac690136`. Exact local execution checkout and working-tree status have not been independently established.  
**Decision:** PASS for the operator-reported SED-04 manual scope only; overall SED acceptance pending.

## Scope and evidence provenance

This interim report records the author's explicit confirmation of all five operational checks for SED-04 / F01-R04 in the [SED acceptance plan](SED_ACCEPTANCE_PLAN.md). The author also explicitly confirmed all seven validation checks for the analyst negative test. Supporting evidence consists of operator-supplied terminal excerpts and custody-table screenshots reviewed during the acceptance conversation. The full local files, raw terminal transcript of the three-hash comparison, full authentication event export, verification success banner and cryptographic keys were not supplied for independent verification. The author confirmed the corresponding checks; these confirmations are not independent attestations.

The original administrative CLI success excerpt predates the final same-attachment workflow. The final confirmation and custody screenshot support the later workflow; no separate raw terminal transcript for that later export is claimed. No live database access, independent SHA-256 recomputation over the original/exported files, HMAC recomputation or trusted timestamp attestation was performed by the reviewer. No raw screenshots, attachment identifiers, file contents, digests, MACs, credentials, keys or local paths are published.

## SED-04 manual acceptance

| Operational check | Result | Evidence basis |
|---|---|---|
| Authenticated admin CLI attachment export | PASS | Earlier operator-supplied success message; final same-attachment workflow confirmed by operator |
| Exact original bytes: original file, vault SHA-256 and exported file hashes match | PASS | Operator confirmed three-way comparison; raw local files and comparison transcript not independently inspected |
| Evidence custody chain verification | PASS | Operator confirmed successful verification of 11 events; table screenshot supports the reported count, success banner not supplied |
| Admin DOWNLOAD_PREPARED event for the tested attachment | PASS | Sequence 11 visible in screenshot; attachment reference and digest visually consistent with earlier upload and verify rows; operator confirmed association with the negative test |
| Analyst export denied | PASS | Generic denial excerpt and explicit confirmation of all seven negative-test checks |

**Summary:** 5/5 operational checks passed, 0 failed, 0 pending within SED-04. The seven negative-test checks are nested evidence for the fifth check, not seven additional SED acceptance criteria.

## Analyst RBAC negative test

| Check | Result | Evidence basis |
|---|---|---|
| Valid username, attachment identifier and destination | PASS | Operator confirmation |
| CLI exit code 1 | PASS | Operator confirmation |
| Output directory contains zero entries | PASS | Operator confirmation |
| LOGIN_OK for the tested analyst session | PASS | Operator confirmation |
| ACCESS_DENIED for the export attempt | PASS | Operator confirmation; generic denial text observed in terminal excerpt |
| LOGOUT for the tested CLI session | PASS | Operator confirmation |
| No DOWNLOAD_PREPARED associated with the denied attempt | PASS | Operator confirmation; supplied custody table shows preparation events attributed to admin |

The generic CLI error alone would not distinguish invalid credentials from authorization denial. The reported successful authentication, access denial and logout establish the intended negative-test outcome within the operator-reported scope. The absence of new output and a preparation event was also confirmed by the operator. This is not a claim that all negative authorization scenarios were manually exercised.

## Observed custody evidence

The supplied full-width custody-table screenshot contains sequences 1–11, displayed in action-sorted order rather than sequence order. Five rows refer to the later synthetic attachment; their attachment reference, SHA-256 and metadata SHA-256 appear consistent on visual inspection.

| Sequence | Action | Actor role | Recorded UTC time (seconds precision) |
|---:|---|---|---|
| 7 | UPLOAD | Analyst | 2026-12-13 01:55:15 |
| 8 | VERIFY | Analyst | 2026-12-13 01:56:04 |
| 9 | VERIFY | Admin | 2026-12-13 02:01:07 |
| 10 | VERIFY | Admin | 2026-12-14 23:51:32 |
| 11 | DOWNLOAD_PREPARED | Admin | 2026-12-15 00:00:47 |

Sequence 11 corresponds to 2026-12-14 21:00:47 in America/Fortaleza. Its previous MAC appears to match the event MAC of sequence 10. These are visual consistency observations, not independent cryptographic authentication. The recorded times are application timestamps, not trusted external timestamps. The operator confirmed that the same attachment was used for the positive and negative workflows.

The custody event records preparation of verified bytes, not proof of receipt or successful filesystem delivery on its own. The operator's confirmation of successful export and the three-way hash comparison supplies the complementary manual delivery evidence. The custody chain has no external anchor.

## Overall SED acceptance progress

| Criterion | Status |
|---|---|
| SED-01 / F01-R01 — Admin documents and review | Pending |
| SED-02 / F01-R02 — Wrong password, viewer and analyst CLI | Pending; analyst attachment subtest recorded above |
| SED-03 / F01-R03 — Admin verified history | Pending |
| SED-04 / F01-R04 — Admin attachment export | PASS (operator-reported) |
| SED-05 / F01-R05 — AI report session isolation | Pending |
| SED-06 / F01-R06 — Former download surfaces | Pending |
| SED-07 / F01-R07 — Browser, unit and DevSecOps suites | Pending consolidated acceptance, including local runtime evidence |
| SED-08 / F01-R08 — Preservation and destination | Pending |

**Overall:** 1/8 criteria accepted within the reported laboratory scope; 7 pending. Automated assurance is tracked separately in the acceptance plan and exact-commit workflow records. This interim report does not reclassify SED-07 or attest to the CI results of its own documentation commit.

## Limitations and disposition

- Acceptance is limited to the synthetic local laboratory and the reported role/attachment workflow. No independent penetration test, ASVS compliance claim, production approval or general security assurance is made.
- Local checkout, interactive password echo, destination ACLs, independent retention, external custody anchoring and the remaining acceptance criteria are not established by this report. Do not request or publish keys to resolve evidence limitations.
- SED-04 acceptance does not establish complete SED-02 coverage or close BRS-F01. Other SED and browser acceptance gates remain open; no ASVS status promotion or risk acceptance is recorded.
- Preserve local original evidence and prior checkpoints. No application code, schema, data, keys or historical acceptance records are modified by this documentation update.

**Disposition:** SED-04 accepted as operator-reported on 2026-12-14. SAR-SED-001 remains interim until the remaining SED criteria are reviewed. PR #8 remains open; no merge or release approval.
