# Secure Export & Delivery — SED-001 acceptance plan

**Date:** 2026-12-12 | **Status:** implementation submitted; partial manual acceptance (SED-04 operator-reported PASS); remaining evidence pending.  
Scope: synthetic local application and disposable accounts, files, keys and database. See [Secure Export](../SECURE_EXPORT.md). No independent penetration test or ASVS compliance claim.

## Baseline

Before remediation, commit 2859f04 passed all four 12/12 browser jobs (Linux/Windows, push/PR) while all four reproduced D01 OBSERVED_ACCESS and D02 OBSERVED_DENIAL. [Push browser](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49007880439), [PR browser](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49007886079). CI Python and DevSecOps passed on push and PR. The prior A10 instability did not recur in these runs. The author's local rerun was not supplied.

## Acceptance criteria

| ID | Manual criterion | Expected evidence | Status |
|---|---|---|---|
| SED-01 / F01-R01 | Admin CLI documents and review | Original CSV columns; ZIP manifest hashes match; no attachments in review | Pending |
| SED-02 / F01-R02 | Wrong password, viewer and analyst CLI | Generic denial, nonzero exit, no new output | Pending |
| SED-03 / F01-R03 | Admin verified history | Original history schema, prior checkpoint MATCH or explained EXTENDED, no audit rewrite | Pending |
| SED-04 / F01-R04 | Admin attachment export | Exact original SHA-256; DOWNLOAD_PREPARED event; analyst denied | PASS (operator-reported; [SAR-SED-001](SED_ACCEPTANCE_REPORT.md)) |
| SED-05 / F01-R05 | AI report in separate sessions | Authorized copy only; anonymous and viewer no AI report; logout clears session UI | Pending |
| SED-06 / F01-R06 | Inspect all former download surfaces | No protected download widget or generated protected media URL; no HTTP denial claim for absent URL | Pending |
| SED-07 / F01-R07 | Run browser and unit suites | Exact commit, Windows/Linux CI, local runtime, DevSecOps, no failed gates | Pending |
| SED-08 / F01-R08 | Preservation and destination | No schema/key migration; existing output not overwritten; protected external directory and ACL verified | Pending |

Use disposable data for negative and revocation tests. Stop the app before CLI operations. Retain original backups and checkpoints; do not regenerate keys. Check output hashes locally and record only aggregate outcomes, date, commit, environment, exit codes and sanitized evidence. Do not publish raw files, credentials, session tokens, attachment identifiers or traces. Record any failed or inconclusive criterion; do not mark it passed by assumption.

## Acceptance progress

On 2026-12-14 (America/Fortaleza), the project author confirmed all five operational checks for SED-04, including all seven checks in its analyst negative test. The [interim acceptance report SAR-SED-001](SED_ACCEPTANCE_REPORT.md) records the operator's confirmation, screenshot observations and evidence limitations. One of eight SED criteria is accepted within the reported laboratory scope; seven remain pending. The analyst subtest does not close SED-02, which also requires the wrong-password and viewer cases. The remote implementation reference is `0536a3d434994d20a883339521e9aac7ac690136`; exact local execution checkout has not been independently established.

## Automated coverage

tests/test_exports.py covers all report contracts, manifest, checkpoint preservation, role/anonymous/expired/revoked denial, final permission recheck, exact attachment bytes and custody, tampered attachment denial, exclusive output, missing database, failed write cleanup, fresh CLI login/logout, invalid credentials and no-echo fallback, and static removal of direct download widget calls. AppTest checks all modules and AI JSON copy. BRS-A12 exercises sampled browser surfaces, anonymous AI isolation, verified history and offline CLI documents/review/attachment in a disposable instance. The browser checks do not prove absence of every possible framework resource or browser cache. The CLI test injects disposable credentials into the getpass function; actual interactive terminal echo and Windows ACLs require manual review. CI results must be read from exact commit logs before closure.

**Disposition:** BRS-F01 remediation implemented; verification and acceptance pending. G06 remains open for other browser controls. No ASVS status promotion or risk acceptance. Do not merge/release as accepted before review.
