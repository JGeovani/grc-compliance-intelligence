# Security Acceptance Report — Audit Trail Integrity & External Audit Checkpoint

**Report ID:** SAR-ATI-001  
**Version:** v0.5 development  
**Acceptance date:** 2026-12-10 (America/Fortaleza)  
**Executor:** Geovani dos Santos (project author)  
**Environment:** Local Windows / Streamlit / SQLite laboratory; synthetic ISMS records only  
**Repository reference:** PR #8; verified remote code baseline `7aaeb12fc40f19ba3c56a7048247ecfd4dbe290e`. Exact local checkout not independently captured.  
**Decision:** PASS for the defined manual ATI acceptance scope; not production or overall release approval.

## Scope and evidence provenance

The author explicitly reported PASS for all eleven manual acceptance criteria. Two screenshots supplied during the walkthrough show the ISMS audit verification result, change history, and authentication events. Screenshot observations are distinguished below from operator-reported outcomes and independently retrieved GitHub Actions job logs. Raw checkpoint JSON files, complete old/new JSON records, local CLI transcripts, database files and cryptographic keys were not supplied. No independent recomputation of the local MACs or checkpoint verification was performed. The screenshots are summarized rather than embedded, and raw audit identifiers and MACs are not republished.

## Manual acceptance results

| Test ID | Acceptance criterion | Result | Evidence basis |
|---|---|---|---|
| ATI-01 | Initialize audit trail | PASS | Author report; enrollment timestamp visible |
| ATI-02 | Verify authenticated legacy baseline | PASS | Author report; zero legacy records and VERIFIED visible |
| ATI-03 | Create external baseline checkpoint | PASS | Author report |
| ATI-04 | Verify baseline checkpoint — MATCH | PASS | Author report |
| ATI-05 | Authenticate as Analyst | PASS | Author report; analyst LOGIN_OK visible |
| ATI-06 | Generate protected audit event | PASS | Author report; protected UPDATE records visible |
| ATI-07 | Authenticate as Admin | PASS | Author report; admin-local LOGIN_OK visible |
| ATI-08 | Verify ISMS audit trail | PASS | Author report; VERIFIED and seven protected events visible |
| ATI-09 | Validate actor, timestamp, old/new data | PASS | Author report; actor, timestamp, integrity scope and first version change visible; full JSON truncated |
| ATI-10 | Verify previous checkpoint — EXTENDED | PASS | Author report |
| ATI-11 | Create and verify latest checkpoint — MATCH | PASS | Author report |

**Summary:** 11 passed, 0 failed, 0 pending; acceptance rate 100%.

## Observed runtime evidence

| Field | Screenshot observation |
|---|---|
| Enrollment timestamp | 2026-12-10 12:17:48 UTC (seconds precision) |
| Verification status | VERIFIED |
| Protected events | 7 |
| Legacy records | 0 |
| Visible change IDs | 1–7 |
| Entity / record / operation | documents / D01 / UPDATE |
| Actor | analyst |
| First event previous version | 1.2 |
| First event new version | 1.3 |
| Integrity scope | PROTECTED_EVENT for all seven visible rows |
| First / last event timestamp | 2026-12-10 12:29:01 / 12:29:12 UTC |

Authentication event IDs 57–59 visibly show analyst LOGIN_OK, analyst LOGOUT and admin-local LOGIN_OK, respectively. These observations support the reported role workflow but the authentication events are not part of the protected ISMS chain. The local baseline was empty; nonempty legacy preservation is covered by automated tests. The screenshot represents a point-in-time count, not necessarily the final checkpoint sequence.

## Checkpoint acceptance

| Stage | Reported result | Interpretation |
|---|---|---|
| Baseline creation and verification | MATCH | Current chain agrees with the original checkpoint |
| Previous checkpoint after new writes | EXTENDED | Current chain preserves the authenticated checkpoint prefix |
| Latest checkpoint creation and verification | MATCH | Latest reference agrees with the chain at verification |

Checkpoint results are author-reported, not independently verified from files. Independent storage custody, retention location, exact checkpoint sequence, timestamps and MACs were not independently established. Rollback and coordinated tail removal detection are demonstrated separately by automated tests using disposable databases, not by tampering with the live database.

## Security control traceability

| Security requirement | Manual evidence | Complementary automated evidence | Disposition |
|---|---|---|---|
| SEC-15 — Authenticated baseline and events, fail-closed writes, atomic append | ATI-01, ATI-02, ATI-05, ATI-06, ATI-08, ATI-09 | Legacy preservation, header/event/link tampering, unlinked records, missing state/key, transaction rollback, malformed record tests | Accepted within laboratory scope |
| SEC-16 — External authenticated checkpoint and prefix verification | ATI-03, ATI-04, ATI-10, ATI-11 | MATCH/EXTENDED, tampered or foreign checkpoint, truncation, backup rollback, malformed JSON structure, exclusive file creation tests | Accepted; independent retention remains operational responsibility |
| SEC-17 — Admin-only verified audit access; offline operator provisioning | ATI-05, ATI-07, ATI-08 | Gateway permission denial, enrollment-required writes, admin workspace integration | Accepted within trusted local operator boundary |

## Automated assurance — verified code baseline

| Check | Verified result | Source |
|---|---|---|
| Functional CI | 116 tests passed (6.761 s) | [Push CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48465235472) |
| SAST / Bandit | 1,889 lines; 0 medium/high findings | [Push security](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48465235454) |
| SCA / pip-audit | 39 packages; 0 known vulnerabilities reported | Same security run |
| Secret Scanning / Gitleaks | Reachable history and checked-out directory passed | Same security run |
| Pull request checks | Functional CI and all three security jobs succeeded | [PR CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48465242655), [PR security](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48465242680) |

Results apply to the specified code baseline, scanner scope, thresholds and dependency resolution at execution time. No claim of zero vulnerabilities or complete security coverage is made. The 116 tests include the prior SEM test suite; do not add the 94-test historical baseline to this total.

## Observations and improvement backlog

| ID | Observation | Recommended action | Status |
|---|---|---|---|
| ATI-F01 | Change IDs 2–7 visibly show version 1.3 on both sides; other JSON fields are truncated | Compare complete old/new records; if identical, prevent no-op update events without deleting existing history | Open; no-op not yet confirmed |
| ATI-F02 | Long JSON fields are difficult to inspect in a table | Structured Change Viewer with field-level differences | Open |
| ATI-F03 | Authentication events show numeric Unix timestamps | Human-readable UTC timestamp display, preserving raw storage | Open |
| ATI-F04 | integrity_scope column uses raw identifier | Standardize display label to Integrity Scope | Open |

These are quality and usability observations, not confirmed security vulnerabilities or failed acceptance criteria. Preserve the existing authenticated history and checkpoints. Code changes to address observations are not part of this documentation commit.

## Acceptance and residual risk

The author accepted the defined ATI workflow on 2026-12-10. Seven protected events were visible in the local verification screenshot. HMAC provides keyed integrity, not independent non-repudiation or trusted time. Only the ISMS changes history is protected by this checkpoint; current ISMS tables, evidence custody and authentication events are outside its scope. Checkpoint comparison remains explicit and depends on the latest independently retained trusted copy; events after that checkpoint can be lost without detection by that checkpoint. Key exposure/loss, local operator compromise and coordinated database/checkpoint rollback remain residual risks. No live tampering test, independent penetration test or production approval is claimed.

The earlier [SEM acceptance](SEM_ACCEPTANCE_REPORT.md) reported 11/11 manual criteria passed. Across the two defined milestones, 22/22 manual criteria have been reported passed; the latest automated baseline is 116/116. These are separate test populations and not a measure of total application security coverage.

**Disposition:** ATI milestone accepted. PR #8 stays open for the consolidated Security Control Traceability Matrix, OWASP ASVS Gap Assessment, general application acceptance, branch protection and release review.
