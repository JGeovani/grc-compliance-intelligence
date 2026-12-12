# Security Remediation Plan — SRP-001

Revision 1, 2026-12-11. Derived from [ASVS-GA-001](ASVS_GAP_ASSESSMENT.md) and [SCTM-001](SECURITY_CONTROL_MATRIX.md). Proposed priorities and acceptance criteria, not accepted risks or committed dates. Owner: project maintainer (proposed); no assignment to external parties.

| ID | Priority | Gap / decision | Proposed treatment and acceptance evidence |
|---|---|---|---|
| G01 | Release boundary | HTTP loopback, no WSS/HSTS/TLS; external service not in scope | Keep local synthetic-only scope; verify effective bind, no remote access. Before any network deployment require TLS/WSS, secure cookies, HSTS, certificate and header tests. Record explicit scope limitation; do not mark ASVS gaps passed. |
| G02 | High | Password self-service/current-password confirmation, denylist, MFA, exact input | Implement authenticated change with current/new password, session revocation, >=3,000 policy-compatible common passwords screened, test Unicode and paste behavior. MFA is a selected L2 gap; design before any higher-assurance claim. Preserve offline recovery. |
| G03 | High | Global throttle can deny legitimate access; missing throttled-event logging; session rationale | Design bounded anti-automation controls and rate-limited event logging without credential disclosure; test lockout/resilience and document session timeout rationale. |
| G04 | High | Key lifecycle, external checkpoint retention, custody rollback, auth log integrity | Maintain key inventory, document rotation/recovery and backup/restore tests on disposable data. Verify retained checkpoint copy and independent custody; design separate log protection/anchoring. Never regenerate live keys to resolve errors. |
| G05 | High | Data classification, plaintext metadata, log coverage/retention and independent logging | Inventory assets and log streams, define protection and retention, restrict access, evaluate encryption and log collection; test coverage and redaction without publishing raw records. |
| G06 | High | Browser/framework verification and error handling | Local runtime checks for headers, CORS/XSRF, cookie behavior, download authorization/lifecycle, safe rendering, client cleanup, response types, error disclosure and minimal fields. Use synthetic data and disposable sessions. Verify effective loopback bind. |
| G07 | High | Dependency SLA and merge enforcement | Define risk-based remediation deadlines and review cadence, record resolved versions and review status; require CI + three security jobs on main after verifying exact names and owner approval. |
| G08 | Medium / before untrusted files | No antivirus | Keep synthetic text-only policy; evaluate scanner and quarantine/fail-closed behavior before allowing untrusted real files; test safely with benign fixtures. |
| G09 | Medium | Full CSV escaping coverage | Test RFC-compatible serialization and null/control-character handling; retain original raw schema and safe spreadsheet export behavior. |
| G10 | Medium | Workflow sequencing and resilience | Add business-flow negative tests and dependency failure/timeout cases; document approval boundary and AI human review. |

## Release sequencing

1. Complete ATI-R01–R08 and general application manual acceptance. Preserve historical evidence and record actual results.
2. Verify local runtime boundary and browser controls (G06/G01); retain independent checkpoint (G04).
3. Prioritize authentication, logging, dependency governance and remaining gaps; implement or explicitly disposition each in the local laboratory scope. Do not waive ASVS requirements by relabeling missing controls as N/A.
4. Obtain owner approval for any residual risk and branch rules; rerun CI and scanners; update assessment against exact commit.
5. Publish final security acceptance report and release only after the release decision. No production claim; no merge or release performed by this assessment.

Any decision to expose the app to a network, process real data or claim an ASVS level requires a new scope and evidence review. A local laboratory release may be considered with explicit limitations, but cannot be labeled ASVS compliant on this evidence.

## G01/G06 verification implementation (2026-12-12)

[BRS-001](acceptance/BRS_ACCEPTANCE_PLAN.md) adds a real-browser regression suite and manual criteria. G01/G06 remain open until execution evidence and diagnostic findings are reviewed. A green browser job does not resolve prepared-media authorization, TLS or other untested controls.

## G06 release blocker — BRS-F01 (2026-12-12)

Confirmed anonymous retrieval of the exact prepared synthetic CSV in three complete b273c89 browser runs. Do not merge/release v0.5 as accepted until the delivery boundary is remediated and verified. Review all download call sites, not only the observed CSV. Proposed architecture and acceptance criteria: [BRS-F01 remediation decision record](acceptance/BRS_F01_REMEDIATION_PLAN.md). The local synthetic-only restriction remains mandatory. No risk acceptance or application change in this review.

SED-001 offline delivery remediation implemented; BRS-F01 remains a release blocker pending exact-commit CI and manual acceptance. G06 is broader than BRS-F01 and remains open. See [Secure Export](SECURE_EXPORT.md) and [acceptance](acceptance/SED_ACCEPTANCE_PLAN.md).
