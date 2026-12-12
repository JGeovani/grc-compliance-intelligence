# Application Security — Local Operation (v0.5 development)

## Account Provisioning

Pare o aplicativo e faça backup do banco ISMS. No diretório do projeto:

```powershell
.\.venv\Scripts\python.exe manage_users.py add admin-local --role admin
.\.venv\Scripts\python.exe manage_users.py add analista-local --role analyst
.\.venv\Scripts\python.exe manage_users.py add leitor-local --role viewer
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

As senhas (15–128 caracteres) são solicitadas sem eco. Não use senhas reais de outras contas; não passe senhas por argumento. Não existem contas padrão ou registro público. Banco separado `data/auth.db` (ou GRC_AUTH_DB_PATH). O CLI roda apenas sob controle do operador local. Revogar conta: `python manage_users.py disable leitor-local`. Contas duplicadas são rejeitadas. Redefinição offline disponível; recuperação autônoma e gestão online permanecem fora do escopo. Proteja arquivos e backups com ACL do SO; em Windows, revise permissões NTFS. Não apague o banco para resolver falhas de login sem backup.

## Offline Password Reset

Pare o Streamlit (Ctrl+C), faça backup protegido do banco de autenticação e execute na pasta do projeto:

```powershell
.\.venv\Scripts\python.exe manage_users.py reset-password admin-local
.\.venv\Scripts\python.exe manage_users.py reset-password analista-local
.\.venv\Scripts\python.exe manage_users.py reset-password leitor-local
```

Use o nome real de cada conta. Informe e confirme uma nova senha exclusiva de 15–128 caracteres, sem eco. A operação exige acesso ao ambiente local confiável, não a senha anterior. Gera novo salt e hash, revoga todas as sessões daquela conta e registra PASSWORD_RESET_OFFLINE em uma transação. Preserva papel, estado de habilitação e dados do ISMS. Contas desabilitadas não são reativadas. Não exclua auth.db nem grc.db; não envie senhas ou backups ao GitHub. A restrição global de tentativas de login continua válida.

## RBAC

| Permission | viewer | analyst | admin |
|---|---|---|---|
| Read ISMS records | Yes | Sim | Yes |
| Create/update ISMS records | No | Yes | Sim |
| GRC Assistant (own analysis JSON copy) | No | Yes | Yes |
| Export ISMS tables/review package | No | Não | Yes |
| Audit Trail & Security Events | No | Não | Yes |
| Account provisioning/revocation | No | Não | OS operator via CLI, not UI |

Não é segregação formal de aprovação de riscos. O analista pode alterar os registros de GRC; workflow de dupla aprovação é futuro. Leitores podem copiar dados visíveis; RBAC não é DLP. O Gateway valida permissões no servidor antes das operações; chamadas diretas a core.py pelo operador local são fora da fronteira e não protegidas por RBAC.

## Security Controls

- PBKDF2-HMAC-SHA256, 600.000 iterações, sal aleatório de 16 bytes; senha não armazenada. Limite global persistente de 10 tentativas/minuto, incluindo sucessos; resposta genérica. Pode causar DoS local; não é proteção distribuída.
- Token aleatório de 32 bytes mantido em estado de sessão servidor; somente hash SHA-256 no SQLite. Expiração por inatividade de 15 minutos e absoluta de 8 horas, verificada em operações/reruns. Uma sessão ativa por conta; novo login invalida a anterior. Logout revoga token e limpa estado, desabilitar conta revoga sessões.
- Gate antes de carregar banco ISMS; deny by default; Gateway verifica a sessão e o papel a cada chamada. Nenhum papel definido via formulário.
- Coluna actor adicionada à tabela changes por migração idempotente, sem alterar registros anteriores. Eventos locais de segurança registram login, saída, expiração e negação; sem senhas/tokens. Histórico não inviolável.
- Bind 127.0.0.1, CORS/XSRF habilitados, static serving desligado, detalhes de erro ocultos por configuração. HTTP local somente, não publicar na internet. O operador pode sobrescrever a configuração; verificar comando e endereço efetivo.
- O upload limita-se ao vault sintético criptografado. Não há autenticação federada, MFA, criptografia do SQLite, TLS remoto, log externo, rate limit distribuído ou validação de produção. Arquivos de download já entregues não podem ser revogados. Processos locais/OS confiáveis podem contornar a aplicação.

## Manual Security Acceptance
Teste leitor, analista e admin em sessões separadas. Verifique acesso anônimo, escrita negada, ausência de exportações ISMS para não admins, eventos e ator de uma alteração, logout, revogação e preservação do banco. CI testa lógica de autorização e interface; não certifica segurança. Veja [Threat Modeling](THREAT_MODEL.md).

## Server-side Input Validation

New writes require an exact set of columns, integer fields with integer types and SQLite-range bounds, text fields with maximum 4,096 characters (identifiers 128), no unsupported ASCII control characters, and canonical ISO dates (YYYY-MM-DD). SQL parameters and database constraints remain in place. A write transaction obtains a lock before reading the previous record, keeping old/new audit data consistent with the write. Rejected input does not create a successful change event. Existing records are not rewritten. The limits are laboratory defaults, not production requirements.

## English Technical Naming

See [English Technical Naming Standard](TERMINOLOGY.md). UI labels are translated independently of legacy stored values and evidence bytes. The report schema and original evidence stay unchanged.

## DevSecOps Security Pipeline

See [DevSecOps Guide](DEVSECOPS.md) for scope, security gates, evidence retention, triage and repository rules. Scanners do not replace manual security review or runtime testing. Raw potential secrets are not published as workflow artifacts.

## Secure Evidence Management

See [Secure Evidence Guide](EVIDENCE_SECURITY.md). Attachment bytes are encrypted; metadata, authentication database and other ISMS data are not. Custody events are keyed and linked, but rollback and tail truncation require external anchoring to detect reliably.

## Secure Evidence Management Acceptance

[Security Acceptance Report — SEM](acceptance/SEM_ACCEPTANCE_REPORT.md) records the author's 11/11 manual acceptance and verified 94-test / DevSecOps baseline. The result covers the evidence vault only; general application acceptance and remaining v0.5 gates are tracked separately.

## ISMS Audit Trail Integrity

[Audit Integrity Guide](AUDIT_INTEGRITY.md) describes mandatory one-time enrollment before authenticated ISMS writes, verification, key backup and external checkpoints. This is distinct from the evidence vault key and custody history. The legacy history is sealed at enrollment only. An external checkpoint protects the retained prefix, not all subsequent activity or current ISMS state.

## Audit Integrity Acceptance

[Security Acceptance Report — ATI](acceptance/ATI_ACCEPTANCE_REPORT.md) records the author's 11/11 manual acceptance and verified 116-test / DevSecOps baseline. Revision 2 adds a nine-file evidence review, archive SHA-256, consistent checkpoint sequences 0/7 and CLI outputs, and six confirmed no-op updates (ATI-F01, implementation remediated subsequently; local regression pending). The original baseline MATCH remains author-reported. Independent HMAC verification and independent storage custody are not demonstrated; raw evidence and keys are not published. SEM and ATI together cover 22 reported manual criteria; general application acceptance, ASVS gap assessment and mandatory merge enforcement remain separate gates.

## Audit quality regression assurance

ATI-F01–ATI-F04 remediation passed 127/127 automated tests and all security jobs at implementation commit `f4b90da`. See [ATI improvement acceptance plan](acceptance/ATI_IMPROVEMENT_PLAN.md) for evidence and eight local regression criteria. No-op prevention retains authorization and integrity checks; presentation changes do not rewrite history or exports. Local manual regression acceptance remains pending; ASVS gap assessment is documented separately.

## ASVS evidence review

See [ASVS-GA-001](ASVS_GAP_ASSESSMENT.md), [SCTM-001](SECURITY_CONTROL_MATRIX.md) and [SRP-001](SECURITY_REMEDIATION_PLAN.md). The scoped review does not establish ASVS compliance. No network deployment or real data processing is approved.

## Browser and runtime verification

[BRS-001](acceptance/BRS_ACCEPTANCE_PLAN.md) defines real-browser and HTTP checks in a disposable environment. Prepared media access diagnostics are not passing assertions; any observed access or inconclusive outcome requires review. No ASVS status promotion or deployment approval before evidence review.

## Prepared media authorization — open release blocker

BRS-F01 was reproduced in Linux and Windows CI: an unrelated anonymous browser context received the exact prepared synthetic CSV while the admin session was active. Do not use browser downloads for confidential data or expose this laboratory to a network. This is not evidence of access to real data or every media resource. [Remediation decision record](acceptance/BRS_F01_REMEDIATION_PLAN.md) defines alternatives and acceptance gates; SED-001 replaces the browser download workflow with authenticated offline delivery. Verification remains pending; see [Secure Export](SECURE_EXPORT.md).

## Secure Export & Delivery

All protected browser download widgets removed. Use [manage_exports.py](SECURE_EXPORT.md) with fresh interactive authentication, server-side role checks and exclusive local file creation. The AI report is literal session text for copy. No new schema, key or report contract; local OS and destination trusted. Stop old Streamlit instances before use. [SED-001 acceptance](acceptance/SED_ACCEPTANCE_PLAN.md) remains pending; no release approval.
