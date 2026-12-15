# DevSecOps Security Pipeline

## Scope and security gates

The security workflow complements the functional CI workflow. It uses three independent jobs on push, pull_request, workflow_dispatch, and Mondays at 08:17 UTC (scheduled workflows run on the default branch after merge). The workflow token has contents: read only; no repository secrets are required. Actions are pinned to reviewed commit references. No pull_request_target trigger, write token, auto-fix or automatic finding suppression.

| Job | Tool version | Coverage | Gate |
|---|---|---|---|
| SAST / Bandit | 1.9.4 | Application Python files, excluding test directory and .git; medium/high severity at all confidence levels | Fail on reported findings, scanner errors or empty coverage |
| SCA / pip-audit | 2.10.1 | Resolved installed runtime dependencies, including transitive dependencies; separate scanner environment | Fail on known vulnerabilities, skipped dependencies or incomplete audit |
| Secret Scanning / Gitleaks | 8.30.1 | Git history reachable from checked-out HEAD and checked-out directory | Fail on potential secret detection or scanner failure |

Bandit excludes test-only fixtures to focus on application code; tests still run in CI and are included in secret scanning. Low-severity SAST findings are outside this blocking threshold. Gitleaks uses the official Linux x86-64 release artifact and checks a pinned SHA-256 digest before extraction. Tool versions are pinned, but transitive dependencies of scanners and application dependencies still resolve dynamically. The SCA report records the exact runtime dependency snapshot scanned; it is not a fully reproducible application lockfile. SCA queries a vulnerability database using package names and versions, not user data. Known vulnerabilities are not the same as all vulnerabilities.

## Evidence handling

- SAST JSON and SCA JSON plus resolved dependency list: artifacts retained for 14 days.
- Gitleaks: no raw report or matches are uploaded or printed; only pass/fail messages are exposed. Temporary scanner logs are not retained as workflow artifacts.
- A failed scan is not a passing result. Review the individual job status and investigate failures privately.
- No default ignore list, vulnerability exception list or baseline is introduced. If an exception is required, record the exact finding, rationale, compensating controls, owner, review/expiry date and approval. Never dismiss a secret solely because it is in old history.

## Local checks (Windows PowerShell)

Create an isolated scanner environment to avoid contaminating application dependencies. Run from the repository root:

```powershell
py -3.12 -m venv .security-venv
.\.security-venv\Scripts\python.exe -m pip install -r requirements-security.txt
.\.security-venv\Scripts\python.exe -m bandit -r . -x ./tests,./.git,./.venv,./.security-venv -ll
.\.security-venv\Scripts\python.exe -m pip_audit --strict --path .\.venv\Lib\site-packages
```

Install application requirements in .venv first. For Gitleaks, obtain the official Windows binary from the pinned version's release and verify its published checksum. Run:

```powershell
gitleaks git --log-opts=HEAD --redact=100 --no-banner .
gitleaks dir --redact=100 --no-banner .
```

Local directory scans can include ignored local files; never upload logs or authentication databases. CI scans a clean checkout.

## Merge enforcement

After the first successful workflow run, the repository owner must configure a branch protection rule or ruleset for main requiring pull requests and the CI test check plus the three security job checks. Keep checks up to date before merging and limit bypass privileges. The workflow itself fails jobs but does not establish branch protection. Do not enable an untested required check that would lock out maintainers; verify exact check names in GitHub.

## Triage and remediation

1. Investigate the report and distinguish a real issue, scanner false positive or infrastructure error.
2. Fix the underlying issue or update the dependency; retest functionality and security. For a secret finding, revoke/rotate the real credential first, then address history exposure under owner control.
3. Document residual risk and any explicitly approved, time-bounded exceptions. Rerun all required checks.
4. Review Dependabot pull requests before merge. Review scanner version pins and security requirements periodically.

## References

- [Bandit CLI](https://bandit.readthedocs.io/en/latest/man/bandit.html)
- [pip-audit](https://github.com/pypa/pip-audit)
- [Gitleaks](https://github.com/gitleaks/gitleaks)
- [Gitleaks v8.30.1 release](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1)
- [GitHub secure use reference](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)

## Initial SAST triage

The first push scan found four B608 medium-severity alerts in core.py (lines 68, 78, 80 and 87 in commit 5185ebd). The previous code restricted table names to an allowlist and bound record values as SQL parameters. The alerts were not proof of exploitable SQL injection; they identified dynamic query construction. Remediation replaces dynamic table/column interpolation with fixed read, select-by-ID and upsert statements in sql_queries.py, retaining parameter binding, database constraints and atomic audit writes. Two regression tests cover all seven write queries and invalid table identifiers. No Bandit suppressions were added.

Initial SCA checked 36 installed packages and reported zero known vulnerabilities. Gitleaks verified the binary checksum and passed both reachable-history and directory scans. See [initial security run](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48397753724). These results apply to the initial commit and must be reconfirmed after remediation.

## Browser runtime regression

The separate Browser Runtime / Chromium job runs on push, pull_request and workflow_dispatch with read-only contents permission and pinned Actions. It installs test-only Playwright and Chromium, executes twelve blocking checks without raw traces. Historical media diagnostics are retained in BRS-001; SED-001 replaces A12 with sampled no-download UI checks and offline CLI delivery. See [BRS-001](acceptance/BRS_ACCEPTANCE_PLAN.md). Runtime SCA does not cover browser test tooling; review it separately. Consider adding this check to required branch rules only after successful execution and owner approval. A green job does not disposition diagnostic findings.
