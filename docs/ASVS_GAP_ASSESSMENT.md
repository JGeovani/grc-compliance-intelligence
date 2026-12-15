# OWASP ASVS Gap Assessment — ASVS-GA-001

**Revision:** 2 | **Date:** 2026-12-12 | **Assessment type:** first-party source/document/test evidence review  
**Target:** v0.5 development, PR #8; implementation baseline [f4b90da](https://github.com/JGeovani/grc-compliance-intelligence/commit/f4b90dac9642c29200cf971508fc3e71bfdadc42); reviewed documentation baseline [465c133](https://github.com/JGeovani/grc-compliance-intelligence/commit/465c133d9e86bb89269465d864708ea64fc1667f).  
**Decision:** gap assessment completed for the defined scope; no ASVS level attainment or production approval.

## Reference and scope

Reference: [OWASP ASVS 5.0.0 stable release](https://github.com/OWASP/ASVS/releases/tag/v5.0.0), [versioned English JSON catalog](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/docs_en/OWASP_Application_Security_Verification_Standard_5.0.0_en.json), Git blob `16a314527781b79f2e499ac8f1e33eaf76234d22`. OWASP ASVS project, CC BY-SA 4.0. Requirement identifiers and levels are checked against that catalog; control focus and assessments are original project-specific summaries, not the normative text.

The catalog contains 345 requirements. This review enumerates all 70 L1 requirements plus 31 selected higher-level requirements relevant to this laboratory. The remaining 244 requirements are outside this assessment and not assessed; this is not a complete L2/L3 assessment. Scope: local Streamlit browser/process, SQLite, local auth, vault, audit chain, local Ollama and CI. Synthetic data only; no public deployment. Trusted OS operator and process; no independent penetration test, browser traffic inspection, production TLS, external log collector or OS ACL verification. Framework behavior is not assumed verified from configuration.

## Method and status

I = implementation supported by reviewed source/documentation and relevant test evidence where available; not an independent ASVS PASS. P = partial evidence/control or material verification gap. G = missing control. U = not assessed/insufficient evidence. NA = feature absent or explicit scope exclusion, with reason. NA does not excuse a missing control for a present feature. No weighted compliance score or risk acceptance inferred. Higher-level selection is based on the project's threat model, not a claim of full level coverage.

| Scope | I | P | G | U | NA | Total |
|---|---:|---:|---:|---:|---:|---:|
| All L1 | 24 | 17 | 7 | 5 | 17 | 70 |
| Selected L2/L3 | 9 | 19 | 3 | 0 | 0 | 31 |
| Total reviewed | 33 | 36 | 10 | 5 | 17 | 101 |

## Level 1 — complete requirement inventory

| ASVS ID | Level | Status | Control focus | Evidence / limitation | Follow-up |
|---|---:|---|---|---|---|
| v5.0.0-1.2.1 | 1 | P | Contextual output encoding | Streamlit text/table widgets in app.py and audit_ui.py; browser HTML/header contexts not exercised | G06 |
| v5.0.0-1.2.2 | 1 | NA | Dynamic URL safety | No user-built URLs; ai_grc.py fixes the Ollama host and endpoint | — |
| v5.0.0-1.2.3 | 1 | P | JavaScript/JSON output safety | json.dumps and framework widgets; no dedicated browser injection test | G06 |
| v5.0.0-1.2.4 | 1 | I | Database query safety | sql_queries.py fixed statements, core.py bound parameters; test_input_security.py SQL text and invalid table tests; security.py and vault use bound values | — |
| v5.0.0-1.2.5 | 1 | NA | OS command construction | Application has no user-driven OS command execution; offline CLI is not a shell execution feature | — |
| v5.0.0-1.3.1 | 1 | NA | Untrusted HTML editor | No WYSIWYG or HTML upload/rendering feature; vault text is not previewed | — |
| v5.0.0-1.3.2 | 1 | I | Dynamic code execution | Reviewed application paths use data parsing and fixed dispatch, not eval or dynamic execution; Bandit baseline | — |
| v5.0.0-1.5.1 | 1 | NA | XML parsing | No XML input or parser in application scope | — |
| v5.0.0-2.1.1 | 1 | I | Validation documentation | SECURITY.md and EVIDENCE_SECURITY.md define record fields, types, limits and upload rules | — |
| v5.0.0-2.2.1 | 1 | I | Business input validation | input_validation.py, SQLite constraints, evidence_vault.py; test_core.py, test_input_security.py, test_evidence_vault.py | — |
| v5.0.0-2.2.2 | 1 | I | Trusted-layer validation | core.save and EvidenceVault validate server-side; negative tests bypass UI | — |
| v5.0.0-2.3.1 | 1 | P | Business flow order | Audit enrollment and atomic writes, vault verify before download, human AI review; no comprehensive workflow abuse test; formal approval workflow absent | G10 |
| v5.0.0-3.2.1 | 1 | P | Response rendering context | evidence_ui.py octet-stream download and no preview; actual response headers and direct download access not verified | G06 |
| v5.0.0-3.2.2 | 1 | P | Safe text rendering | Streamlit dataframe, text and code widgets; no unsafe HTML option observed in reviewed paths; browser test pending | G06 |
| v5.0.0-3.3.1 | 1 | G | Secure cookie transport | HTTP loopback only; required secure cookie transport not established | G01 |
| v5.0.0-3.4.1 | 1 | G | HSTS | No TLS/HSTS deployment | G01 |
| v5.0.0-3.4.2 | 1 | P | CORS policy | enableCORS=true; actual allowed origins and headers not verified | G06 |
| v5.0.0-3.5.1 | 1 | P | Request forgery protection | enableXsrfProtection=true; no runtime negative request test | G06 |
| v5.0.0-3.5.2 | 1 | U | Preflight-dependent protection | Framework transport behavior and preflight dependence not established; do not assume N/A | G06 |
| v5.0.0-3.5.3 | 1 | U | Sensitive request semantics | Streamlit HTTP/WebSocket runtime methods and origin checks not independently inspected | G06 |
| v5.0.0-4.1.1 | 1 | U | HTTP response media type | Explicit download MIME in UI; actual all-response headers not captured | G06 |
| v5.0.0-4.4.1 | 1 | G | WebSocket TLS | Local Streamlit HTTP deployment has no configured WSS | G01 |
| v5.0.0-5.2.1 | 1 | I | File size limits | 1 MiB per file, count/total quotas, Streamlit limit; test_evidence_vault.py content and quota tests; load test not implied | — |
| v5.0.0-5.2.2 | 1 | I | File type validation | TXT/CSV/JSON allowlist, UTF-8, structural parsing and CSV checks; test_evidence_vault.py content validation | — |
| v5.0.0-5.3.1 | 1 | NA | Public executable uploads | No public upload directory; encrypted SQLite BLOBs; static serving disabled | — |
| v5.0.0-5.3.2 | 1 | I | Trusted file paths | Upload filename metadata only, strict allowlist; fixed synthetic fixture paths; filename and unknown fixture tests | — |
| v5.0.0-6.1.1 | 1 | P | Anti-automation design | SECURITY.md documents global 10/minute limiter and DoS tradeoff; no account lockout resilience design | G03 |
| v5.0.0-6.2.1 | 1 | I | Password length | security.py enforces 15–128 characters for add/reset; reset invalid test | — |
| v5.0.0-6.2.2 | 1 | G | User password change | Only trusted operator reset, no authenticated self-service change | G02 |
| v5.0.0-6.2.3 | 1 | G | Current password confirmation | No self-service password change with current/new password; offline reset is a different operation | G02 |
| v5.0.0-6.2.4 | 1 | G | Common-password screening | No denylist check in add/reset | G02 |
| v5.0.0-6.2.5 | 1 | I | Password composition | Length-only policy in security.py; no composition restrictions | — |
| v5.0.0-6.2.6 | 1 | I | Masked password entry | auth_ui.py password widget type=password; CLI getpass; browser runtime verification still useful | — |
| v5.0.0-6.2.7 | 1 | U | Password manager compatibility | Paste/autofill/password-manager behavior not tested | G06 |
| v5.0.0-6.2.8 | 1 | P | Exact password handling | Backend UTF-8 KDF uses exact string; UI max_chars and Unicode round-trip not independently tested | G02 |
| v5.0.0-6.3.1 | 1 | I | Implemented rate limit | Atomic global limiter as documented; test_global_rate_limit; DoS residual tracked separately | — |
| v5.0.0-6.3.2 | 1 | I | No default accounts | Explicit CLI provisioning, empty initial auth store, anonymous gate and unprovisioned tests | — |
| v5.0.0-6.4.1 | 1 | NA | Generated initial secrets | Operator chooses password; no generated activation code or initial secret feature | — |
| v5.0.0-6.4.2 | 1 | I | No knowledge-based recovery | manage_users.py offline reset only; no hints/security questions | — |
| v5.0.0-7.2.1 | 1 | I | Backend session verification | AuthStore.principal and Gateway.require; test_security.py session and role tests | — |
| v5.0.0-7.2.2 | 1 | I | Dynamic session tokens | secrets.token_urlsafe(32), hashed server-side reference | — |
| v5.0.0-7.2.3 | 1 | I | Session token entropy | 32 random bytes via secrets; no static session token | — |
| v5.0.0-7.2.4 | 1 | I | New token on login | Login deletes prior account sessions and generates token; test_new_login_revokes_previous | — |
| v5.0.0-7.4.1 | 1 | I | Session invalidation | Logout and expiry checked server-side; test_revocation and test_session_idle_and_absolute | — |
| v5.0.0-7.4.2 | 1 | I | Disabled account sessions | disable_user deletes sessions and principal checks enabled; test_revocation | — |
| v5.0.0-8.1.1 | 1 | I | Authorization rules documented | SECURITY.md and EVIDENCE_SECURITY.md role and ownership matrices | — |
| v5.0.0-8.2.1 | 1 | P | Function authorization | Gateway checks and UI gate tested; BRS-F01 confirms anonymous retrieval of a prepared synthetic CSV | G06 |
| v5.0.0-8.2.2 | 1 | P | Object authorization | Vault ownership and admin preparation tested; BRS-F01 confirms missing authorization on the tested prepared CSV; vault media not yet tested | G06 |
| v5.0.0-8.3.1 | 1 | P | Server-side authorization | Gateway and vault checks exist; BRS-F01 demonstrates incomplete enforcement at the media delivery boundary | G06 |
| v5.0.0-9.1.1 | 1 | NA | Self-contained token integrity | Opaque server-side reference sessions; no JWT or self-contained session token | — |
| v5.0.0-9.1.2 | 1 | NA | Self-contained token algorithms | No self-contained token feature | — |
| v5.0.0-9.1.3 | 1 | NA | Token issuer keys | No self-contained token issuer or validation keys | — |
| v5.0.0-9.2.1 | 1 | NA | Self-contained token lifetime claims | No self-contained tokens; server-side expiry assessed under V7 | — |
| v5.0.0-10.4.1 | 1 | NA | OAuth redirect validation | No OAuth/OIDC authorization server | — |
| v5.0.0-10.4.2 | 1 | NA | OAuth authorization code reuse | No OAuth/OIDC authorization server | — |
| v5.0.0-10.4.3 | 1 | NA | OAuth code lifetime | No OAuth/OIDC authorization server | — |
| v5.0.0-10.4.4 | 1 | NA | OAuth grant restriction | No OAuth/OIDC authorization server | — |
| v5.0.0-10.4.5 | 1 | NA | OAuth refresh token replay | No OAuth/OIDC authorization server | — |
| v5.0.0-11.3.1 | 1 | I | Avoid weak encryption modes | Evidence vault AES-GCM; no weak block mode in reviewed cryptographic paths | — |
| v5.0.0-11.3.2 | 1 | I | Approved encryption mode | AES-256-GCM via cryptography; test_upload_encryption_and_exact_download and tamper tests | — |
| v5.0.0-11.4.1 | 1 | I | Approved hashes | SHA-256, HMAC-SHA256, HKDF-SHA256, PBKDF2-HMAC-SHA256 in reviewed paths | — |
| v5.0.0-12.1.1 | 1 | G | TLS protocol configuration | No TLS deployment; local-only constraint is not TLS compliance | G01 |
| v5.0.0-12.2.1 | 1 | NA | External-facing HTTP transport | No external-facing HTTP service in declared scope; remote exposure prohibited; local HTTP gaps remain under V3/V4/V12.1 | — |
| v5.0.0-12.2.2 | 1 | NA | External-facing certificate trust | No external-facing service or certificate in declared scope | — |
| v5.0.0-13.4.1 | 1 | P | Source-control metadata isolation | Static serving disabled; development checkout contains .git accessible to local process; no deployed artifact or direct HTTP test | G06 |
| v5.0.0-14.2.1 | 1 | P | Sensitive data outside URLs | Server-side session state and form input; no application token query parameter; framework network trace not reviewed | G06 |
| v5.0.0-14.3.1 | 1 | P | Client data cleanup | auth_ui clears session state on logout/invalid session; browser DOM/cache and delivered files not verified or revocable | G06 |
| v5.0.0-15.1.1 | 1 | P | Dependency remediation deadlines | DEVSECOPS.md triage and periodic review; no explicit risk-based time frames | G07 |
| v5.0.0-15.2.1 | 1 | U | Dependency remediation SLA | 39 dependencies scanned without known findings at baseline; no defined SLA or component-age evidence | G07 |
| v5.0.0-15.3.1 | 1 | P | Data minimization | AuthStore.principal returns username/role; vault list selects metadata, not ciphertext; broad ISMS snapshots and browser payload not comprehensively reviewed | G06 |

## Selected higher-level controls

| ASVS ID | Level | Status | Control focus | Evidence / limitation | Follow-up |
|---|---:|---|---|---|---|
| v5.0.0-1.2.10 | 3 | P | CSV formula safety (L3) | reporting.safe_csv neutralizes common prefixes; test_reporting.py; full RFC/null-character coverage not verified | G09 |
| v5.0.0-1.3.6 | 2 | I | Server-side request destination | Fixed loopback Ollama host/port/path; fixture/model allowlists; test_ai_grc.py unknown fixture/model and consent tests | — |
| v5.0.0-5.1.1 | 2 | P | Upload policy | EVIDENCE_SECURITY.md specifies types and size; no malware scanning response process | G08 |
| v5.0.0-5.4.3 | 2 | G | Antivirus scanning | Structural validation only; no malware scanner | G08 |
| v5.0.0-6.3.3 | 2 | G | MFA | Password-only authentication; no approved compensating-control rationale for L2 | G02 |
| v5.0.0-7.1.1 | 2 | P | Session lifetime rationale | 15 min idle, 8 h absolute documented; NIST comparison/rationale not recorded | G03 |
| v5.0.0-7.1.2 | 2 | I | Concurrent session policy | One session per account documented and tested | — |
| v5.0.0-7.3.1 | 2 | I | Idle expiry | AuthStore.principal enforces 15 minutes; test_session_idle_and_absolute; risk rationale tracked separately | — |
| v5.0.0-7.3.2 | 2 | I | Absolute expiry | 8-hour server-side expiry; test_session_idle_and_absolute | — |
| v5.0.0-7.4.3 | 2 | I | Revoke sessions on password reset | Offline reset revokes all sessions automatically; test_reset_revokes_sessions_and_preserves_role | — |
| v5.0.0-7.4.4 | 2 | I | Visible logout | auth_ui.gate renders sidebar Sign out for authenticated modules | — |
| v5.0.0-11.1.1 | 2 | P | Key lifecycle | Separate offline keys, ACL/backup guidance; no complete lifecycle/rotation/recovery standard | G04 |
| v5.0.0-11.1.2 | 2 | P | Cryptographic inventory | Algorithms and key locations described across security guides; no maintained consolidated inventory | G04 |
| v5.0.0-11.3.3 | 2 | I | Authenticated encryption | AES-GCM with metadata AAD and digest check; tampered ciphertext/metadata tests | — |
| v5.0.0-11.4.2 | 2 | I | Password KDF | PBKDF2-HMAC-SHA256 600k iterations, random 16-byte salt; storage/reset tests; no independent performance benchmark | — |
| v5.0.0-13.3.1 | 2 | P | Backend secrets management | Separate operator-controlled files, exclusive provisioning, Git exclusion; no managed lifecycle or verified OS ACLs | G04 |
| v5.0.0-14.1.1 | 2 | P | Sensitive data classification | Threat model lists assets; synthetic-only policy; no complete classification inventory | G05 |
| v5.0.0-14.1.2 | 2 | P | Protection policy by class | Vault encryption and key backup guidance; no complete retention/encryption policy for all data classes | G05 |
| v5.0.0-14.2.4 | 2 | P | Data protection implementation | Encrypted attachments only; auth/ISMS metadata and logs plaintext; ACLs not independently verified | G05 |
| v5.0.0-16.1.1 | 2 | P | Logging inventory | Three distinct histories documented; no consolidated retention and stack-wide inventory | G05 |
| v5.0.0-16.2.1 | 2 | P | Log metadata | ISMS actor/old/new/time and custody metadata; auth events have limited context, failed login actor omitted | G05 |
| v5.0.0-16.2.2 | 2 | P | UTC and clock synchronization | UTC presentation and UTC timestamps; clock synchronization not verified | G05 |
| v5.0.0-16.2.5 | 2 | P | Sensitive log handling | No passwords/tokens in auth events; ISMS old/new values are retained; no classification-driven redaction policy | G05 |
| v5.0.0-16.3.1 | 2 | P | Authentication event coverage | LOGIN_OK/FAILED, logout, reset; throttled attempts return before event insertion and factor metadata limited | G03 |
| v5.0.0-16.3.2 | 2 | P | Authorization failure logging | AuthStore.require logs ACCESS_DENIED for valid principal lacking permission; invalid sessions and vault ownership denial not comprehensively logged | G05 |
| v5.0.0-16.3.3 | 2 | P | Security bypass event logging | Selected events recorded; input validation failures and rate-limit rejections not consistently logged | G05 |
| v5.0.0-16.4.2 | 2 | P | Log protection | ISMS HMAC chain and custody chain; auth events not authenticated, local operator trusted, external checkpoint custody pending | G04 |
| v5.0.0-16.4.3 | 2 | G | Separate log system | No independent log collector or alerting; offline checkpoint is not log transmission | G05 |
| v5.0.0-16.5.1 | 2 | P | Generic error handling | Login and vault use generic messages for sensitive failures; app.py exposes exception text on some saves; no comprehensive error review | G06 |
| v5.0.0-16.5.2 | 2 | P | Secure dependency failure | Ollama timeout/invalid output handled; no comprehensive fault-injection or resilience test | G10 |
| v5.0.0-16.5.3 | 2 | I | Fail-closed transactions | Audit verification before write, rollback on append failure, invalid input rejected; vault integrity and AI rejection tests | — |

## Evidence baseline

- [ATI regression plan](acceptance/ATI_IMPROVEMENT_PLAN.md): 127/127 automated tests on push and PR, Bandit 2,000 lines / zero medium-high findings, pip-audit 39 dependencies / zero known vulnerabilities reported, Gitleaks both scopes passed. [CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48863892051), [security](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48863891990).
- Documentation-only baseline `465c133` also passed [push CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48864140616), [push security](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48864140677), [PR CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48864150983) and [PR security](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48864150945).
- [SEM](acceptance/SEM_ACCEPTANCE_REPORT.md) and [ATI](acceptance/ATI_ACCEPTANCE_REPORT.md): 22 manual criteria reported passed by the author; ATI Revision 2 supplementary structural evidence reviewed. No independent HMAC recomputation or external custody demonstrated.
- ATI-F01–F04 implemented and automated tests passed; eight local regression criteria remain pending. No raw evidence, secrets, local database or checkpoints published.
- See [control traceability](SECURITY_CONTROL_MATRIX.md) and [remediation plan](SECURITY_REMEDIATION_PLAN.md). Reassess on changes to deployment, roles, sensitive data, dependencies, uploads or AI integration.

**Disposition:** retain local-only synthetic scope. Do not claim ASVS L1 compliance; close or explicitly disposition applicable gaps, execute pending runtime tests and obtain release approval. Any network deployment requires a new threat model and security review.

## Runtime evidence follow-up (2026-12-12)

[BRS-001](acceptance/BRS_ACCEPTANCE_PLAN.md) maps automated and manual runtime checks to the versioned ASVS requirements, with explicit sample limitations. Cross-platform evidence at b273c89: three complete 12/12 runs, one Windows 9/12 run (A10 failure); all four A05 passed. BRS-F01 reproduced in the three complete runs. Revision 2 retains 8.2.1 and 8.2.2 as P and changes 8.3.1 from I to P because authorization is incomplete at the delivery boundary. The three requirement meanings were checked against the versioned ASVS JSON. 7.4.1 remains I for server-side session invalidation; D02 denial is limited evidence, not universal revocation. No requirement is promoted based on these runs. G01/G06 remain open; release blocked by BRS-F01 pending remediation and verification. See [decision record](acceptance/BRS_F01_REMEDIATION_PLAN.md).

## SED-001 remediation submitted (2026-12-12)

The maintainer approved offline authenticated export. All application download widgets were removed; CLI reuses AuthStore, Gateway, verified history, report generators and EvidenceVault, checks permission again before exclusive local delivery, and revokes its session in finally. AI JSON is literal session text for copy. See [Secure Export](SECURE_EXPORT.md) and [SED-001](acceptance/SED_ACCEPTANCE_PLAN.md). 8.2.1, 8.2.2 and 8.3.1 remain P until evidence review; Revision 2 counts unchanged. G06 remains open for other browser controls. No claim of HTTP denial for absent media URLs, no ASVS level or release approval.
