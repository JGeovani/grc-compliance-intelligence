# Prepared Media Authorization — BRS-F01

**Date:** 2026-12-12 | **Status:** confirmed / remediation implemented / verification pending / release blocker  
**Owner:** project maintainer (proposed) | **Priority:** High (proposed release priority; not CVSS)  
**Baseline:** [b273c89](https://github.com/JGeovani/grc-compliance-intelligence/commit/b273c89e2ad039416c0786e7cb04018a061f3114) | G06, SEC-02; ASVS v5.0.0-8.2.1, 8.2.2, 8.3.1.

## Evidence and scope

The BRS-D01 diagnostic received exact prepared synthetic CSV bytes from an unrelated anonymous browser context in the Linux push, Linux PR and Windows PR jobs. D02 observed denial after logout in those same jobs. Windows push stopped at A10 before diagnostics. See [BRS-001](BRS_ACCEPTANCE_PLAN.md) for exact job links. The earlier Linux push at 4504913 also observed D01 access. No raw identifiers, URLs, credentials, response bodies or real data are published. No remote exposure or universal media access is established. The local synthetic-only boundary is mandatory.

## Root-cause hypothesis and affected surface

Source review shows authorization at the Gateway before generation of bytes, followed by Streamlit download widgets. The observed delivery did not enforce the same authorization for the unrelated context. Framework internals and all other download paths have not been independently verified. Treat the following as review scope, not additional confirmed findings:

| Source | Download surface | Intended authorization |
|---|---|---|
| app.py | Table/alerts/history CSV, individual table CSV, review ZIP, prompt | admin export; audit for history |
| iso_catalog.py | Full catalog and detailed checklist CSV | admin export |
| evidence_ui.py | Verified original attachment bytes | admin evidence_download; existing custody and integrity verification |
| ai_ui.py | Session analysis JSON | analyst/admin AI permission; own session |

## Approved decision — offline CLI

Prefer a local authenticated export CLI for database-backed files in this local laboratory. Eliminate protected browser media publication rather than depend on opaque resource identifiers. Reuse AuthStore, Gateway, existing safe CSV/ZIP generators, verified history and EvidenceVault. Require a fresh password prompt without echo, role checks, exclusive file creation in an operator-selected protected directory, and session revocation in finally. Stop the app before offline exports: existing single-session policy means fresh login invalidates the previous session for that account. Preserve schemas, original bytes, CSV formula protection, ZIP manifest and historical custody semantics. For session-only AI JSON, render literal text for authorized copy, preserving the report JSON; no new persistence. Prompt can be copied from the existing authorized view. Revisit browser download usability after a dedicated delivery architecture is approved.

Alternative: retain browser file downloads through a separately designed authenticated delivery endpoint, enforcing authorization on every request, object/session binding, expiry/revocation and secure transport as appropriate. Requires integration review, additional attack surface and regression tests; do not implement by relying solely on an unguessable URL or modifying undocumented Streamlit internals.

The maintainer approved the offline CLI. Implementation is recorded in [Secure Export](../SECURE_EXPORT.md) and [SED-001 acceptance plan](SED_ACCEPTANCE_PLAN.md). The browser endpoint alternative is deferred. No schema/key migration; no release or network exposure. Verification remains pending.

## Proposed acceptance gates

| ID | Required evidence |
|---|---|
| F01-R01 | Authorized admin obtains correct CSV and review ZIP; schemas and manifest unchanged |
| F01-R02 | Anonymous, viewer, analyst and revoked/expired session denied protected export at delivery boundary; no protected bytes returned |
| F01-R03 | Verified history export remains admin-only; original history and checkpoint prefix unchanged |
| F01-R04 | Admin obtains original synthetic attachment bytes, digest matches, custody preparation retained; non-admin denied |
| F01-R05 | Session AI report accessible only to authorized session; no cross-session prepared-media exposure |
| F01-R06 | All listed download paths reviewed; no protected media publication if offline architecture selected; no fallback to unauthenticated media |
| F01-R07 | Linux and Windows browser CI and ordinary CI/DevSecOps pass; manual tests and evidence reviewed |
| F01-R08 | No schema, key or historical record migration; no real data, no raw evidence in repository |

For the offline option, demonstrate absence of protected browser media generation plus positive/negative CLI authorization and file integrity tests; do not label an absent URL as observed HTTP denial. For a browser endpoint, exercise actual authenticated and unauthorized delivery before and after revocation. Existing delivered files cannot be recalled. Record exact commit and residual risks. ASVS statuses remain partial until evidence review. No production or ASVS compliance claim.

**Decision:** offline authenticated CLI implemented. Closure requires SED-001 evidence review; the finding remains a release blocker until verified.
