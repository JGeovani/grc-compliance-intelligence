# Threat Model — Application Security v0.5

Escopo: execução individual/local de Streamlit, SQLite, dossiê sintético, exportações, Ollama em loopback e CI. Usuários locais autorizados, visitantes não autenticados, processos locais e dependências são atores relevantes. Não é certificação ASVS, teste de invasão ou autorização de produção. O operador do sistema operacional e o código Python são confiáveis; quem controla arquivos/processos locais pode contornar a aplicação.

## Data Flow Diagram & Trust Boundaries

```mermaid
flowchart LR
  U[Browser / User] -->|F1: HTTP loopback| A[Streamlit / Session Gate]
  A -->|F2: Session token & permission| G[Authorization Gateway]
  G -->|F3: Read/write operations| D[(ISMS Database (SQLite))]
  A -->|F4: authentication| S[(Authentication Database (SQLite))]
  G -->|F5: Records & manifest| X[Local Exports]
  A -->|F6: Synthetic evidence| L[Ollama loopback]
  L -->|F7: Untrusted JSON| A
  C[CLI Operator] -->|F8: Offline provisioning| S
  R[GitHub / Dependencies] -->|F9: Code & packages| A
```

B1: navegador ↔ processo Streamlit; B2: processo ↔ arquivos SQLite/exportações; B3: Streamlit ↔ Ollama (resposta não confiável); B4: cadeia de suprimentos ↔ ambiente local. HTTP apenas loopback; não expor na rede. Credenciais, token de sessão, dados ISMS, logs, arquivos de evidência, relatórios, disponibilidade e integridade do código são ativos.

## STRIDE Threat Register

Escala didática: probabilidade e impacto 1–5, risco = P × I; >=15 prioritário. Residual é estimativa de projeto, não medição. Estado implementado significa controle em código, sujeito a testes.

| ID | STRIDE | Threat / Flow | Initial likelihood × impact | Security control | Estimated residual risk | Status |
|---|---|---|---:|---|---:|---|
| TM-01 | S | F1 acesso anônimo ao ISMS | 5×5=25 | Gate antes de inicializar/ler banco, contas CLI sem padrão | 2×5=10 | Implemented |
| TM-02 | S | F4 tentativas de senha | 4×4=16 | PBKDF2 SHA-256 600k, sal, comparação constante, limite global | 2×4=8 | Implemented |
| TM-03 | T/E | F3 alteração por leitor | 5×5=25 | Gateway valida sessão e permissão write antes de salvar | 2×5=10 | Implemented |
| TM-04 | R | F3 alterações sem autor | 4×4=16 | Ator derivado de sessão e registro na mesma transação | 2×4=8 | Implemented; não inviolável |
| TM-05 | I | F5 exportação não autorizada | 4×4=16 | Exportação ISMS e histórico reservados a admin | 2×4=8 | Implemented; dados visíveis podem ser copiados |
| TM-06 | S/E | F1 sessão reutilizada após saída/inatividade | 4×5=20 | Token aleatório, hash no servidor, revogação, 15 min idle/8 h absoluto | 2×5=10 | Implemented |
| TM-07 | T/I | F6/F7 prompt injection ou saída inventada | 3×4=12 | Catálogo sintético fechado, validação, ações autorizadas no híbrido | 2×4=8 | Partially mitigated in v0.4 |
| TM-08 | D | F4/F6 esgotamento de CPU ou bloqueio | 4×4=16 | Limite global login, timeout Ollama e limites de saída | 3×4=12 | Partial; throttle pode ser abusado para DoS |
| TM-09 | I/T | F3/F4 acesso aos arquivos no SO | 4×5=20 | ACL do SO, backup, segregação e criptografia planejada | 4×5=20 | Open |
| TM-10 | T/E | F9 dependência comprometida | 3×5=15 | Pinned scanner versions, verified Gitleaks binary, SAST/SCA/secret scanning, CI and Dependabot | 3×5=15 | Pipeline scans passed at documented baseline; merge enforcement pending |
| TM-11 | I/T | F1 exposição remota / requisições cross-origin | 4×5=20 | Bind loopback, CORS/XSRF, static serving desabilitado | 2×5=10 | Configured; network test pending |
| TM-12 | R/T | F2 adulteração do histórico ou logs pelo operador | 3×5=15 | Authenticated ISMS change history and offline external checkpoint; auth events remain local | 3×5=15 | Partially mitigated; independent retention required |

## Security Requirements & Acceptance Criteria

SEC-01 negar acesso anônimo antes de carregar dados; SEC-02 autorização server-side para leitura, alteração, IA, exportação e auditoria; SEC-03 credenciais sem senha padrão; SEC-04 logout e expiração/revogação; SEC-05 atribuição de alterações; SEC-06 configuração loopback; SEC-07 testes negativos. Consulte [guia de segurança](SECURITY.md). Reavaliar ameaças ao adicionar upload, rede, OIDC, novos papéis ou serviços externos.

Referências: [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html), [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/), [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [Streamlit config](https://docs.streamlit.io/develop/api-reference/configuration/config.toml).

## Input validation and naming compatibility

| ID | STRIDE | Threat / flow | Initial risk | Control | Residual risk | Status |
|---|---|---|---:|---|---:|---|
| TM-13 | T/D | Invalid types, oversized strings, malformed dates and unexpected fields in F3 | 4×4=16 | Server-side input validation, parameterized SQL, database constraints and atomic write transaction | 2×4=8 | Implemented; residual score is illustrative |

SEC-08: reject malformed writes without modifying records or audit history. SEC-09: presentation labels must not affect persisted values or authorization. See [English Technical Naming Standard](TERMINOLOGY.md). Existing trusted local files may bypass application-level validation; not a production security boundary.

## Software Supply Chain Security

SEC-10: scan application Python source for medium/high severity issues; audit resolved runtime dependencies for known vulnerabilities; scan reachable Git history and checked-out files for secrets. Fail on findings or incomplete scans. Use least-privilege workflow tokens and pinned Action commits. See [DevSecOps Guide](DEVSECOPS.md). Residual risk remains open until enforcement and review; automated scanning does not prove absence of vulnerabilities or compromised dependencies.

## Evidence Vault Threats

New flows: F10 authorized browser upload -> validation -> encrypted BLOB; F11 offline key file -> vault; F12 verified download -> authorized admin; F13 custody event -> keyed local chain. Key and database are distinct assets; the operator and process remain trusted.

| ID | STRIDE | Threat | Initial risk | Security control | Residual estimate | Status |
|---|---|---|---:|---|---:|---|
| TM-14 | T/D | Malformed or oversized attachment, traversal | 4×4=16 | UTF-8 allowlist, no filename paths, quotas, no rendering | 2×4=8 | Implemented; malware screening absent |
| TM-15 | I/E | Unauthorized attachment access | 4×5=20 | Gateway permissions, analyst ownership, admin download | 2×5=10 | Implemented; local process trusted |
| TM-16 | T/I | Ciphertext or metadata modification/exposure | 4×5=20 | AES-GCM, unique nonce, authenticated metadata, SHA-256 | 2×5=10 | Implemented; metadata plaintext |
| TM-17 | R/T | Custody history modification or rollback | 4×4=16 | HMAC-linked events, inventory checks, atomic transactions | 3×4=12 | Partial; no external anchor |
| TM-18 | I/D | Key exposure or loss | 4×5=20 | Offline random key, exclusive creation, ACLs and separate backups | 3×5=15 | Open; operator controls and rotation needed |

SEC-11: synthetic-only authorized uploads; SEC-12: authenticated encryption and digest verification before release; SEC-13: ownership checks and keyed custody verification; SEC-14: explicit key provisioning and limits. See [Secure Evidence Guide](EVIDENCE_SECURITY.md).

## ISMS Audit Integrity & Checkpoint Threats

| ID | STRIDE | Threat | Initial risk | Security control | Residual estimate | Status |
|---|---|---|---:|---|---:|---|
| TM-19 | T/R | ISMS change record or chain modification | 4×5=20 | Authenticated legacy baseline, HMAC event links, transactional write gate | 2×5=10 | Implemented; trusted process/key |
| TM-20 | T/R | Coordinated tail deletion or database rollback | 4×5=20 | Authenticated external checkpoint and explicit prefix verification | 3×5=15 | Partial; latest trusted copy required |
| TM-21 | I/D | Audit key loss or compromise | 4×5=20 | Separate random offline key, exclusive enrollment, ACL/backup procedures | 3×5=15 | Open residual risk |

SEC-15–17: authenticated ISMS audit chain, external checkpoint verification and restricted history access. See [Audit Integrity Guide](AUDIT_INTEGRITY.md). Checkpoints do not anchor the evidence custody or authentication event tables and do not prove non-repudiation.

### Audit integrity acceptance evidence

See [SAR-ATI-001 — Revision 2](acceptance/ATI_ACCEPTANCE_REPORT.md) for manual, automated and supplementary evidence traceability of SEC-15–17. Checkpoint/CLI/CSV structural consistency was confirmed for sequences 0/7; this does not independently authenticate HMACs or establish external custody. ATI-F01 confirms redundant logging in six of seven sampled events, with subsequent implementation remediation and automated regression passed; local regression pending; it does not demonstrate chain compromise. TM-19 implementation passed the scoped acceptance; TM-20 remains dependent on the latest trusted externally retained checkpoint; TM-21 remains a residual key-management risk. No residual risk scores are reduced solely because acceptance tests passed.

## ASVS and internal control traceability

[ASVS-GA-001](ASVS_GAP_ASSESSMENT.md) and [SCTM-001](SECURITY_CONTROL_MATRIX.md) link the existing threat model to requirement-level evidence and [SRP-001](SECURITY_REMEDIATION_PLAN.md). No risk scores or acceptance decisions changed.

## SED-001 delivery boundary update

BRS-F01 confirmed the prepared-media authorization gap on prior builds. Remove all protected browser file publication; F5/F12 now flow through authenticated offline manage_exports.py to an operator-selected local directory. Browser still renders authorized data; AI JSON is session-only literal text for copy. Local OS/ACL, delivered plaintext files, concurrent revocation window and interrupted writes are residual risks. TM-05/TM-15 residual scores are not revised pending SED acceptance. No network deployment, new role or schema. See [Secure Export](SECURE_EXPORT.md).
