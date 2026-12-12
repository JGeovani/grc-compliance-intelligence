# Security Control Traceability Matrix — SCTM-001

Revision 1, 2026-12-11. Source: [Threat Model](THREAT_MODEL.md), [ASVS-GA-001](ASVS_GAP_ASSESSMENT.md), code baseline `f4b90da`, documentation baseline `465c133`. All 17 internal security requirements are mapped. I = implementation evidence supports the internal requirement; P = partial assurance or residual gap. ASVS links are related requirements, not one-to-one equivalence or compliance decisions. Test names refer to the repository's automated suite; see [ATI improvement plan](acceptance/ATI_IMPROVEMENT_PLAN.md) for verified runs. Manual SEM/ATI results are author-reported; ATI regression and general acceptance pending.

| Internal ID | Threat IDs | Control | Implementation | Test / evidence | Related ASVS v5.0.0 IDs | Status | Residual / limitation |
|---|---|---|---|---|---|---|---|
| SEC-01 | TM-01 | Anonymous gate | auth_ui.py; security.py; app.py | test_anonymous_gate; test_anonymous_no_database | v5.0.0-7.2.1, v5.0.0-8.3.1 | I | Local runtime general acceptance pending |
| SEC-02 | TM-03,05,15 | Server-side RBAC | secure_store.py; security.py; evidence_vault.py | test_viewer_cannot_write_export_audit_or_ai; test_access_control_and_ownership | v5.0.0-8.1.1, v5.0.0-8.2.1, v5.0.0-8.2.2, v5.0.0-8.3.1 | P | BRS-F01 confirmed prepared CSV authorization gap; G06 |
| SEC-03 | TM-02 | No default credentials and password storage | security.py; manage_users.py | test_password_storage; test_unprovisioned_fails | v5.0.0-6.2.1, v5.0.0-6.3.2, v5.0.0-11.4.2 | I | Password change/denylist/MFA separately G02 |
| SEC-04 | TM-06 | Session expiry and revocation | security.py; auth_ui.py | test_session_idle_and_absolute; test_revocation; test_new_login_revokes_previous; test_reset_revokes_sessions_and_preserves_role | v5.0.0-7.2.4, v5.0.0-7.4.1, v5.0.0-7.4.2, v5.0.0-7.3.1, v5.0.0-7.3.2 | I | Browser cleanup G06 |
| SEC-05 | TM-04,12 | Attribution and atomic audit write | core.py; audit_trail.py; secure_store.py | test_analyst_write_actor_and_export_denied; test_atomic_rollback_if_chain_append_fails | v5.0.0-16.2.1, v5.0.0-16.5.3 | I | No independent non-repudiation |
| SEC-06 | TM-11 | Loopback configuration | .streamlit/config.toml; SECURITY.md | Configuration review; runtime network test pending | v5.0.0-3.4.2, v5.0.0-3.5.1, v5.0.0-4.4.1, v5.0.0-12.1.1 | P | G01/G06 |
| SEC-07 | TM-01,03,06 | Negative security tests | tests/test_security.py; tests/test_app.py | 127-test CI baseline; anonymous/role/session tests | v5.0.0-8.3.1, v5.0.0-7.4.1 | I | Not penetration testing |
| SEC-08 | TM-13 | Reject malformed writes | input_validation.py; sql_queries.py; core.py | test_input_security.py; test_core.py; test_noop_requires_actor_and_valid_input | v5.0.0-1.2.4, v5.0.0-2.2.1, v5.0.0-2.2.2 | I | Runtime browser tests separate |
| SEC-09 | TM-13 | Presentation/storage separation | terminology.py; audit_ui.py | test_display_does_not_change_storage; test_display_labels_and_raw_values_preserved | v5.0.0-3.2.2 | I | Internal compatibility requirement; not equivalent to ASVS encoding PASS |
| SEC-10 | TM-10 | DevSecOps scans | .github/workflows/security.yml; DEVSECOPS.md | Bandit/SCA/Gitleaks push and PR jobs | v5.0.0-15.1.1, v5.0.0-15.2.1 | P | G07; branch enforcement pending |
| SEC-11 | TM-14 | Authorized synthetic upload | evidence_vault.py; evidence_ui.py | test_consent_and_link_required; test_content_and_size_validation; test_filename_allowlist | v5.0.0-5.2.1, v5.0.0-5.2.2, v5.0.0-5.3.2 | I | Antivirus absent G08 |
| SEC-12 | TM-16 | AEAD and digest verification | evidence_vault.py | test_upload_encryption_and_exact_download; test_tampered_ciphertext; test_tampered_metadata | v5.0.0-11.3.2, v5.0.0-11.3.3, v5.0.0-11.4.1 | I | Metadata and other DB tables plaintext |
| SEC-13 | TM-15,17 | Ownership and custody chain | evidence_vault.py | test_access_control_and_ownership; test_tampered_custody; test_deleted_upload_event | v5.0.0-8.2.2, v5.0.0-16.4.2 | P | External custody anchor absent; G04/G06 |
| SEC-14 | TM-18 | Key provisioning and quotas | manage_evidence.py; evidence_vault.py | test_key_missing_wrong_and_no_overwrite; test_quota_and_no_partial_event | v5.0.0-11.1.1, v5.0.0-13.3.1, v5.0.0-5.2.1 | P | Rotation, recovery, ACL verification G04 |
| SEC-15 | TM-19 | Authenticated ISMS history | audit_trail.py; core.py | test_event_tampering_blocks_next_write; test_legacy_baseline_preserved; test_atomic_rollback_if_chain_append_fails; test_noop_preserves_historical_noop_and_checkpoint | v5.0.0-16.4.2, v5.0.0-16.5.3 | I | ATI manual 11/11 reported; regression pending |
| SEC-16 | TM-20,21 | External checkpoint verification | audit_trail.py; manage_audit.py | test_checkpoint_match_and_extension; test_checkpoint_detects_database_restore; test_checkpoint_detects_coordinated_tail_removal | v5.0.0-16.4.2 | P | Independent retention and key lifecycle G04 |
| SEC-17 | TM-12,19,21 | Admin history and trusted offline CLI | secure_store.py; audit_trail.py; manage_audit.py | test_gateway_write_requires_enrollment; test_noop_viewer_denied; test_viewer_cannot_write_export_audit_or_ai | v5.0.0-8.2.1, v5.0.0-8.3.1, v5.0.0-16.4.2 | I | OS operator trusted; manual ATI regression pending |

## Additional threat coverage

TM-07/TM-08: AI input/output restrictions, fixed loopback endpoint, consent, timeouts and bounded output; tests/test_ai_grc.py and tests/test_ai_hybrid.py. No comprehensive resilience or prompt-injection assessment; G10. TM-09: OS ACLs, data classification and backup controls remain operational requirements, G04/G05. Threat scores remain illustrative; no automatic reduction from test success.

## Acceptance gates

22/22 reported manual SEM/ATI criteria; 127/127 automated tests at the implementation baseline. No-op/UI improvements require eight local regression criteria. General application acceptance, independent checkpoint retention, risk disposition and merge enforcement remain pending. Do not infer production readiness or formal ASVS certification.

## Runtime verification follow-up

[BRS-001](acceptance/BRS_ACCEPTANCE_PLAN.md) adds planned runtime evidence for SEC-01/02/04/06/07/09/13/15/17, with individual ASVS mappings and limitations. No internal control status or risk score changed before execution review.

Runtime review at b273c89: SEC-02 remains P; BRS-F01 reproduced on Linux and Windows. No risk score changes or approval. See [remediation decision record](acceptance/BRS_F01_REMEDIATION_PLAN.md).

SED-001 implements the offline delivery boundary in manage_exports.py and tests/test_exports.py; SEC-02/13 remain P pending evidence and residual review. No risk score change. See [SED-001](acceptance/SED_ACCEPTANCE_PLAN.md).
