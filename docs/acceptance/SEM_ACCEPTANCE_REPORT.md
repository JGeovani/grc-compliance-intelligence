# Security Acceptance Report — Secure Evidence Management

**Report ID:** SAR-SEM-001  
**Version:** v0.5 development  
**Acceptance date:** 2026-12-09 (America/Fortaleza)  
**Executor:** Geovani dos Santos (project author)  
**Environment:** Local Windows / Streamlit / SQLite laboratory, synthetic evidence only  
**Repository reference:** PR #8, code commit `5d9aeae98203f05f27176341ef901bd43b54e2fd` (remote branch head verified when documenting; exact local checkout not independently captured)  
**Decision:** PASS for the defined Secure Evidence Management manual acceptance scope. Not a production release approval.

## Scope and evidence provenance

The author reported the outcome of all eleven manual acceptance tasks and supplied matching original and downloaded SHA-256 values through the acceptance interface. These are operator-reported results, not an independent penetration test. No screenshot, original file bytes, database export, local command transcript, attachment UUID, exact custody timestamps or event MACs were supplied for independent examination. The automated results below were separately verified against GitHub Actions job status and logs. No secret, database or raw attachment is included in this report.

## Manual acceptance results

| Test ID | Acceptance criterion | Result | Reported observation |
|---|---|---|---|
| SEM-01 | Create synthetic TXT file | PASS | Synthetic file created |
| SEM-02 | Link attachment to E02 | PASS | Attachment associated with the access-review evidence record |
| SEM-03 | Store encrypted evidence | PASS | Storage operation completed successfully |
| SEM-04 | Verify integrity | PASS | Integrity verification passed |
| SEM-05 | Verify analyst ownership isolation | PASS | Other analyst did not have access to the uploaded attachment |
| SEM-06 | Verify viewer access restriction | PASS | Vault module unavailable to viewer |
| SEM-07 | Authenticate as admin | PASS | Admin sign-in completed |
| SEM-08 | Prepare verified download | PASS | Verified download prepared |
| SEM-09 | Compare SHA-256 hashes | PASS | Original and downloaded digests match |
| SEM-10 | Verify custody chain | PASS | Custody verification passed |
| SEM-11 | Validate actor, timestamp and sequence | PASS | Actor, timestamp and sequence checks passed |

**Summary:** 11 passed, 0 failed, 0 pending; acceptance rate = 11/11 × 100 = 100%.

## File integrity evidence

Evidence record: E02 (A.5.18, Access Rights). Digests supplied by the author, normalized to lowercase:

| Item | SHA-256 |
|---|---|
| Original file | `e181851dfff0d95f870a1bfe3647d3651e9878002bdcdf35ebfb5af9a09b8b37` |
| Downloaded file | `e181851dfff0d95f870a1bfe3647d3651e9878002bdcdf35ebfb5af9a09b8b37` |

Digest comparison: MATCH. This supports byte preservation for the reported round trip. The actual file bytes were not supplied; independent digest recomputation was not performed. A matching digest does not establish the source's authenticity or ISO compliance.

## Security control traceability

| Requirement | Manual evidence | Automated coverage |
|---|---|---|
| SEC-11 — Authorized synthetic upload | SEM-01–03 | Consent, evidence linkage, filename, content, size and quota tests |
| SEC-12 — Authenticated encryption and integrity | SEM-03–04, SEM-08–09 | Encrypted storage, exact retrieval, ciphertext/metadata tampering tests |
| SEC-13 — Ownership and keyed custody | SEM-05–07, SEM-10–11 | Ownership/RBAC, session revocation, custody modification/deletion tests |
| SEC-14 — Key provisioning and limits | Supporting automated evidence only | Missing/wrong key, overwrite refusal and quota tests |

The manual storage result does not independently inspect ciphertext at rest; the automated encryption test supplies complementary evidence. The UI isolation checks complement server-side authorization tests. DOWNLOAD_PREPARED records preparation, not proof of actual delivery. No exact custody event count or individual event timestamp is asserted.

## Automated assurance — verified code baseline

| Check | Verified result | Source |
|---|---|---|
| Functional CI | 94 tests, all passed (4.902 s) | [Push CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48401152433) |
| SAST / Bandit | 1,611 lines, 0 medium/high findings | [Security run](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48401152756) |
| SCA / pip-audit | 39 packages, 0 known vulnerabilities reported | Same security run |
| Secret Scanning / Gitleaks | Reachable Git history and checked-out directory passed | Same security run |
| Pull request checks | Functional CI and all three security jobs succeeded | [PR CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48401168951), [PR security](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48401168844) |

These findings are scoped to the code baseline, scanner configurations and resolved dependencies at execution time. Low-severity Bandit findings are outside the blocking threshold. Scanners cannot establish absence of all vulnerabilities or secrets. The manual and automated test populations are separate; their pass rates are not a measure of total security coverage.

## Acceptance and residual risk

The defined SEM manual milestone is accepted based on the author's explicit report. There were no reported failed or pending SEM tasks. The module remains restricted to synthetic data and loopback operation. No antivirus, key rotation, full-database encryption, external custody anchoring or independent security audit is provided. Local key compromise or database rollback remains a material residual risk. This report does not close unrelated ISMS audit-trail requirements, general manual security acceptance, mandatory branch protection or release gates.

Recommended evidence retention: sanitized screenshots and local test transcripts, with passwords, tokens and cryptographic keys excluded. Re-run acceptance if the vault, authentication, authorization or cryptographic implementation changes.

**Disposition:** Secure Evidence Management milestone accepted; PR #8 remains open for the remaining v0.5 work.
