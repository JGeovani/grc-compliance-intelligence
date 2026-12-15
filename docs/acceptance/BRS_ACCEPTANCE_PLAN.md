# Browser & Runtime Security Verification — BRS-001

**Revision:** 3 | **Date:** 2026-12-12 | **Status:** historical runtime evidence retained; SED-001 implemented; new regression and manual acceptance pending.  
Scope: local synthetic Streamlit application, real Chromium and HTTP/WebSocket requests. Related: [ASVS-GA-001](../ASVS_GAP_ASSESSMENT.md), G01/G06 in [SRP-001](../SECURITY_REMEDIATION_PLAN.md). This is first-party regression testing, not a penetration test or ASVS level assessment.

## Automated verification

Run `python tests/runtime_security.py` explicitly. The suite starts a separate server using the checked-in configuration, copies only Python source, config and synthetic demo fixtures into a temporary directory, overrides all four GRC paths, removes inherited GRC/Streamlit environment overrides, provisions random disposable accounts, and uses independent browser contexts. No existing database, key or checkpoint is opened. No Ollama call. Server logs, screenshots, traces, URLs containing media identifiers, cookies and raw response bodies are not published. Test-only Playwright dependency is separate from runtime requirements.

| ID | Blocking criterion | Related ASVS 5.0.0 |
|---|---|---|
| BRS-A01 | Health ready; root HTML response has matching media type and charset | 4.1.1 (sample only) |
| BRS-A02 | Selected static, source and database paths do not expose sentinel or database/source bytes | 13.4.1, 3.2.1 (sample only) |
| BRS-A03 | Foreign-origin WebSocket upgrade rejected (403); normal browser session exercised by A05–A12 | 3.4.2, 3.5.1 (origin behavior, not full CORS/CSRF coverage) |
| BRS-A04 | Tokenless upload PUT rejected (403) | 3.5.1, 3.5.3 (one route/method) |
| BRS-A05 | Anonymous login gate; masked password; no ISMS initialization | 6.2.6, 8.2.1 |
| BRS-A06 | Invalid credentials generic; valid viewer login; no URL query | 6.3.1, 14.2.1, 16.5.1 (sample only) |
| BRS-A07 | Viewer read-only; no write, export, audit, AI or vault UI | 8.2.1, 8.3.1 |
| BRS-A08 | Logout and reload return to login; dashboard absent | 7.4.1, 14.3.1 (visible UI only) |
| BRS-A09 | Analyst write UI available; admin export/audit UI absent | 8.2.1 |
| BRS-A10 | Synthetic HTML marker remains literal in record form; no matching image or script marker | 1.2.1, 3.2.2 (sample only) |
| BRS-A11 | Offline account disable followed by rerun rejects prior session | 7.4.2 |
| BRS-A12 | Admin verifies authenticated ISMS history; sampled former download surfaces have no download widget; offline CLI documents/review/attachment positive controls | 8.2.1, 16.4.2 (positive control) |

Historical BRS-D01/D02 diagnostics (before SED-001) replayed a prepared synthetic CSV URL before/after logout; the original results below are retained. With SED-001, no protected browser download is prepared; A12 checks sampled UI surfaces and offline CLI delivery. The diagnostic label is NOT_APPLICABLE_NO_PROTECTED_MEDIA, not OBSERVED_DENIAL or proof of universal framework resource authorization. See [SED-001](SED_ACCEPTANCE_PLAN.md).

A failed blocking check exits nonzero; subsequent checks are not executed and must not be reported as passed. Setup/cleanup failure is nonzero. The suite is deliberately not included in unittest discovery, so ordinary backend tests do not require a browser.

## Local execution (Windows PowerShell)

From a clean repository checkout with Python 3.12, stop any unnecessary local test servers. Existing application data need not be moved or reinitialized.

```powershell
py -3.12 -m venv .browser-venv
.\.browser-venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-browser.txt
.\.browser-venv\Scripts\python.exe -m playwright install chromium
.\.browser-venv\Scripts\python.exe tests/runtime_security.py
```

Linux CI installs Chromium with system dependencies. Browser tooling is test-only; do not use it for untrusted browsing. Review its version and dependency security separately. The test uses a free ephemeral loopback port and terminates its child server in finally. Port contention, browser installation and environment failures are not security PASS results.

## Manual acceptance (disposable instance only)

Use a fresh disposable checkout/data directory with explicit GRC_DB_PATH, GRC_AUTH_DB_PATH, GRC_AUDIT_KEY_PATH and GRC_EVIDENCE_KEY_PATH; do not run destructive or revocation checks against existing accounts. Run automated suite first. For manual work use synthetic accounts and files, not the automated suite's temporary directory (it is removed after execution). Record date, commit, OS/browser and sanitized outcomes. Do not share raw network traces, cookies, keys, URLs, databases or evidence.

| ID | Criterion | Evidence / expected outcome | ASVS 5.0.0 |
|---|---|---|---|
| BRS-M01 | Effective listener | Get-NetTCPConnection -State Listen -LocalPort 8501 (or chosen port); only loopback, no wildcard or external bind | 12.1.1 boundary only; no TLS claim |
| BRS-M02 | Browser response headers | Inspect root, health, upload/download and WebSocket responses; record header names and sanitized values; note missing HSTS/Secure/WSS and cache behavior | 3.3.1, 3.4.1, 3.4.2, 4.1.1, 4.4.1 |
| BRS-M03 | Cross-origin and method behavior | Review actual origin/preflight and upload method; compare allowed and rejected requests on disposable instance; no broad claim from A03/A04 | 3.5.1, 3.5.2, 3.5.3 |
| BRS-M04 | Password entry | Paste and password-manager behavior, Unicode round trip, masked entry; no credentials captured | 6.2.6, 6.2.7, 6.2.8 |
| BRS-M05 | Session lifecycle | Logout, back/reload, new login invalidates old session, idle/absolute expiry and account disable; inspect visible DOM/cache/storage without collecting tokens | 7.2.4, 7.4.1, 7.4.2, 14.3.1 |
| BRS-M06 | Role and ownership | Separate viewer/analyst/admin sessions; synthetic attachment owned by one analyst not listed/verified by another; admin offline CLI attachment export positive | 8.2.1, 8.2.2, 8.3.1 |
| BRS-M07 | Prepared media access | Review historical D01/D02; inspect former protected download surfaces and CLI exports per SED-001; record any remaining media publication or inconclusive result | 8.2.1, 8.2.2, 7.4.1 |
| BRS-M08 | Safe rendering and errors | Inert text marker in record and audit viewer; malformed input and missing disposable key fail securely without internal details | 1.2.1, 3.2.2, 16.5.1, 16.5.3 |
| BRS-M09 | Data minimization | Inspect selected response payloads and URLs for unnecessary fields or credential material; record only field categories, not values | 14.2.1, 15.3.1 |
| BRS-M10 | Historical preservation | Verify existing ATI regression separately using its plan; no production data changes by BRS suite; preserve checkpoint and historical events | 16.4.2, 16.5.3 |

All ten manual criteria are pending. Use PASS / FAIL / INCONCLUSIVE / NOT RUN, with rationale and evidence. A local boundary check does not satisfy TLS/HSTS requirements. No blanket ASVS status upgrades before actual evidence review. Browser behavior may differ across framework versions, OS and browsers.

## Release decision

Review exact commit's browser job, existing CI and security scans, diagnostic results, manual acceptance and G01/G06 residuals. No production exposure, real data processing, merge or release authorized by this plan. Runtime SCA remains separate from test-tool dependency governance. No branch rule is changed.

## Initial CI infrastructure triage

The first PR browser job ([48923341414](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48923341414)) installed Python dependencies successfully but failed before tests: ubuntu-latest resolved to Ubuntu 26.04, unsupported by Playwright 1.57.0. Pin the browser runner to Ubuntu 24.04 (supported by the selected browser tooling); retain the browser installation and all blocking checks. This is an infrastructure failure, not an application finding or a PASS. Re-execution required.

## Startup harness defect (2026-12-12)

After the runner correction, both [push](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48923404880) and [PR](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48923408795) browser runs reached the harness and reported `STARTUP FAIL (AttributeError)` / 0 of 12 PASS. The author reported the same result on Windows. Source review identified Python name shadowing: `def http` replaced the imported `http` package binding, so `http.client.HTTPConnection` and the readiness exception handler could not resolve the standard-library client. Rename the helper to `http_request` and alias the module to `http_client`. Add four standard-library harness regression tests to ordinary CI, and report only exception type and harness line number (no raw exception messages, credentials, URLs, response bodies or locals). Playwright is imported lazily so these tests do not require browser tooling. The prior failures are harness failures, not application control failures. All 12 blocking checks and two diagnostics remain intact; execution evidence pending. No application or persisted data changes.

## Browser execution triage (2026-12-12)

At commit `4504913786dcd04f3eec39b407a5787c98d8e4eb`, [push browser run](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49003145428) passed 12/12 on Linux; [PR browser run](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49003150903) passed A01–A11 and failed A12 at a generic assertion. Both resolved Streamlit 1.68.0 and Playwright 1.57.0. The author reported Windows A01–A04 PASS and A05 FAIL at line 205 (login button visibility), with A06–A12 not run. The local checkout and dependency versions are not independently verified. This is not evidence of anonymous data access; root cause remains unconfirmed. The default five-second Playwright assertion timeout may be insufficient on Windows. Increase to 30 seconds without weakening assertions; record platform/dependency/browser versions and fixed-label DOM counts, server liveness, ISMS existence and WebSocket event counts on A05 failure. No raw DOM, URL, token or trace. Add a Windows CI matrix job alongside Linux. For A12, use the uniquely named Export documents button in the audit workspace rather than a generic Export CSV after navigation; stale widget selection is a hypothesis, not a confirmed cause. Validate exact CSV schema and synthetic D01 title, add a regression test. Re-execution required.

### BRS-F01 — prepared media authorization (OPEN)

The successful Linux push run explicitly reported BRS-D01 OBSERVED_ACCESS and BRS-D02 OBSERVED_DENIAL. The unrelated anonymous context received the exact prepared synthetic CSV bytes before logout. This confirms an authorization gap for that tested media resource, not a claim about all downloads, real data or remote exploitability. Post-logout denial is a single observation and does not close the finding. Related ASVS 8.2.1, 8.2.2 and 7.4.1; G06 remains open. Proposed priority high for release disposition (not a CVSS score); retain local synthetic-only boundary. Investigate secure delivery architecture and add regression coverage before release; no risk acceptance granted. Do not publish raw media identifiers or bytes. No application changes in this triage commit.

## Cross-platform execution review — baseline b273c89 (2026-12-12)

| Event / platform | Blocking checks | D01 | D02 | Evidence |
|---|---|---|---|---|
| Push / Ubuntu 24.04 | 12/12 PASS | OBSERVED_ACCESS | OBSERVED_DENIAL | [Job 150727466888](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49004094960/job/150727466888) |
| Push / Windows 2025 | 9/12 PASS; A10 FAIL at line 323; A11–A12 not run | NOT RUN | NOT RUN | [Job 150727467158](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49004094960/job/150727467158) |
| PR / Ubuntu 24.04 | 12/12 PASS | OBSERVED_ACCESS | OBSERVED_DENIAL | [Job 150727481407](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49004099172/job/150727481407) |
| PR / Windows 2025 | 12/12 PASS | OBSERVED_ACCESS | OBSERVED_DENIAL | [Job 150727481241](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49004099172/job/150727481241) |

All four passed A05. Windows A10 failed at the Title value assertion in one run; a stale form during Streamlit rerun is a hypothesis, not a confirmed root cause. Scope the record selector and wait for the selected form with disabled ID and exact D01 value before asserting literal HTML and no execution. Add sanitized counts on failure. No assertion is removed and no retry converts a failed security assertion into PASS. The author's local Windows rerun remains pending. All four used Streamlit 1.68.0, Playwright 1.57.0 and Chromium 143.0.7499.4; Python 3.12.16 on Linux and 3.12.10 on Windows. [PR CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49004099115) passed 132 tests; [push CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49004094979), [push DevSecOps](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49004094976) and [PR DevSecOps](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/49004099177) also completed successfully. These results apply to b273c89, not subsequent commits.

BRS-F01 reproduced in all three completed A12 runs, including Windows. D02 denial observed in those same three runs; no inference about all resources or prior delivered bytes. Release remains blocked by the open finding, regardless of green blocking assertions. See [BRS-F01 remediation decision record](BRS_F01_REMEDIATION_PLAN.md). No application code, schema, existing data or keys changed in this review.

## SED-001 architecture transition

At 2859f04, all four browser jobs passed 12/12 while D01 access and D02 denial reproduced in each. See [SED-001](SED_ACCEPTANCE_PLAN.md) for links and new acceptance criteria. A12 now verifies history and sampled browser surfaces without protected download widgets, then stops the disposable server and exports documents, review ZIP and original attachment through the authenticated CLI. No prior diagnostic is erased or reclassified as denial. New CI and manual evidence pending.
