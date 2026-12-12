# Changelog

## 0.5.0 — In development
- SED-001: replace protected browser file downloads with authenticated offline CLI, exclusive local delivery, final permission recheck, session logout, original report and attachment contracts; AI JSON literal session copy. Add export regression tests, browser A12 transition, documentation and acceptance criteria. BRS-F01 remediation submitted; verification pending; no schema/key migration.
- Review b273c89 cross-platform runtime results: 3 × 12/12, Windows push 9/12 (A10); A05 passed all four. Synchronize selected-record form in A10 and add sanitized failure diagnostics. BRS-F01 reproduced in three complete runs; explicit release blocker, remediation decision record, ASVS 8.3.1 I → P. No application/data changes.
- BRS runtime triage: Linux push 12/12, PR 11/12, author-reported Windows 4/12. Extend browser assertion timeout, add sanitized A05 diagnostics and Windows CI, use unique admin document export and validate CSV schema/fixture. BRS-F01 open: anonymous access to prepared synthetic CSV observed in Linux push; post-logout denial observed. No ASVS promotion or release approval.
- Fix BRS startup name shadowing in HTTP helper; add four standard-library harness regression tests and sanitized failure locations. Both prior CI browser runs and the author’s Windows run stopped before security checks; rerun required.
- BRS-001: add isolated real-browser and HTTP verification, 12 blocking checks, two media-access diagnostics, ten manual criteria and ASVS traceability. Initial browser installation failed on Ubuntu 26.04; pin browser runner to Ubuntu 24.04 and rerun. Execution evidence pending; no application/data changes.
- ASVS-GA-001: versioned OWASP ASVS 5.0.0 gap assessment of all 70 L1 requirements and 31 selected higher-level requirements; SCTM-001 maps SEC-01–17; SRP-001 defines proposed remediation and release gates. No ASVS level claim.
- Implement ATI-F01–ATI-F04: transactional no-op prevention after security checks, structured verified change viewer, UTC authentication timestamps and Integrity Scope presentation label. Preserve existing history and checkpoints; add regression tests and manual acceptance plan. Automated baseline `f4b90da`: 127/127 tests passed, all push/PR security jobs passed. Local manual regression acceptance pending.
- SAR-ATI-001 Revision 2 (2026-12-11): reviewed nine technical evidence files, recorded archive SHA-256 and successful CRC/read check, verified structural checkpoint/CLI/CSV consistency and supplementary Git metadata. Original pre-change MATCH remains author-reported; independent HMAC authentication and external retention are not established.
- Confirmed ATI-F01 by complete JSON object comparison: six no-op updates out of seven exported events (85.7% of this sample). Remediation remains open; no history, application code, raw evidence or keys changed or published.
- Revision 1 documentation commit `2a5333b8` passed all four push/PR functional and security workflows.
- Audit Trail Integrity & External Audit Checkpoint manual acceptance: 11/11 passed as reported by the author on 2026-12-10; screenshot observations and reported checkpoint outcomes documented in SAR-ATI-001.
- Verified automated baseline: 116/116 tests, Bandit 0 medium/high findings (1,889 lines), pip-audit 0 known vulnerabilities reported (39 packages), Gitleaks passed both scopes; push and PR workflows succeeded.
- Two manual milestones accepted (SEM and ATI, 22/22 criteria reported passed); four ATI usability/quality observations recorded for follow-up, no code or historical data changes.
- Hardened corrupt-record handling, isolated test key paths from inherited local configuration, and ensured test backup connections close on Windows.
- ISMS Audit Trail Integrity: explicit offline enrollment, authenticated legacy baseline, HMAC-linked post-enrollment changes, atomic rollback and fail-closed Gateway writes.
- External Audit Checkpoint: authenticated enrollment/sequence/head snapshot, exclusive external JSON export and explicit prefix verification; 21 additional backend tests and one workspace test.
- Secure Evidence Management manual acceptance: 11/11 passed as reported by the author on 2026-12-09, including matching original/downloaded SHA-256; documented in SAR-SEM-001.
- Verified automated baseline: 94/94 tests, Bandit 0 medium/high findings (1,611 lines), pip-audit 0 known vulnerabilities reported (39 packages), and Gitleaks passed both scopes; push and PR CI succeeded.
- Secure Evidence Management: synthetic text uploads, strict file validation, quotas, server-side ownership checks, AES-256-GCM encrypted BLOBs, SHA-256 verification, explicit offline key provisioning and HMAC-linked custody events.
- Thirteen evidence security tests, one workspace test and viewer navigation assertion; no change to legacy evidence records or report contracts.
- Previous SQL remediation passed all three DevSecOps jobs and functional CI.
- Initial SAST triage: four B608 alerts addressed with fixed SQL statements and parameter binding; two additional regression tests. No scanner exclusions added for these alerts.
- DevSecOps workflow: Bandit SAST, pip-audit SCA, checksum-verified Gitleaks secret scanning, weekly scheduled scans and short-lived evidence artifacts.
- Pinned scanner versions and GitHub Action commit references; fail on findings or incomplete scans, no automatic vulnerability exceptions.
- English technical naming standard and UI presentation labels; preserve v0.4 persisted enums, evidence bytes and report contracts.
- Server-side input validation: field allowlist, type checks, length limits, control-character rejection, canonical dates and atomic write transaction before reading previous state.
- Seven additional negative and compatibility tests; 78/78 passed in development CI.
- Threat Modeling STRIDE, registro de ameaças e requisitos de segurança.
- Autenticação local, provisionamento CLI, sessões revogáveis e RBAC no Gateway.
- Redefinição offline de senhas com novo salt, revogação transacional de sessões, evento de segurança e três testes adicionais.
- Migração idempotente de autoria do histórico e eventos de segurança.
- Configuração loopback, testes negativos e guia de homologação. Sem exposição remota.

## 0.4.0 — 2026-12-09
- Assistente de GRC com baseline determinística, integração opcional com Ollama e modo LLM experimental.
- Análise de três evidências sintéticas, esquema JSON, verificação de trechos, consentimento explícito e revisão humana em sessão.
- Limites de entrada/saída, tokens, diagnóstico de erros e exportação JSON com hash, latência e uso reportado.
- Benchmark CLI com referência sintética, classificação dos achados, avaliação das recomendações e métricas.
- Arquitetura híbrida: extração e cálculos por regras; seleção de ações predefinidas pelo LLM, sem alterações automáticas no SGSI.
- PRs #6 e #7 integrados à main; 53/53 testes aprovados no PR #7 e CI pós-merge aprovada.
- Duas rodadas locais com Qwen 2.5 3B: respostas válidas de 2/3 para 3/3; F1 dos achados de 0% para 100% em avaliação estrita assistida; quatro recomendações propostas para aceitação na rodada híbrida.
- Limitações: avaliação restrita às amostras conhecidas; F1 híbrido mede principalmente regras, não detecção autônoma do modelo. Aceite humano final não confirmado separadamente.
- Release v0.4.0 publicada; documentação consolidada posteriormente na main, sem alterar a tag original.

## 0.3.0 — 2026-12-09
- Catálogo com 93 referências e 30 itens detalhados; avaliações pendentes explícitas.
- Preservação dos registros existentes, sem migração destrutiva.
- Separação da métrica de macrotemas históricos da cobertura detalhada.
- Exportação de catálogo, checklist e cobertura no pacote de revisão.
- Dossiê sintético de políticas, procedimento IAM e evidências.
- Cinco testes de catálogo, um teste de interface adicional e ampliação dos testes de exportação.
- Validação de 24/24 testes na CI do PR #5 e integração à main.

## 0.2.0
- Preparação de integração contínua com GitHub Actions e configuração Dependabot.
- Leitura consistente de tabelas em uma transação SQLite.
- Exportação de pacote de revisão com manifesto SHA-256 e proteção CSV contra fórmulas.
- Configuração do caminho do banco e testes de exportação e interface.
- Documentação independente de portfólio.

## 0.1.0
- MVP de SGSI simulado: controles, riscos, evidências, documentos, planos de ação, conscientização, dashboard e prompts.
- 13 testes de backend.
