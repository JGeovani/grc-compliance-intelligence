# GRC Compliance Intelligence — ISO/IEC 27001:2022

**Author:** Geovani dos Santos | Portfolio MVP — v0.5 Application Security (development branch)

Aplicação local para apoiar a manutenção de um ISMS fictício de uma prestadora de serviços digitais. Demonstra GRC, análise de dados, automação e análise assistida opcional por LLM local. Não é uma auditoria real, uma certificação, uma implementação integral da ISO ou um produto comercial.

## Quick Start (Windows PowerShell)

Requisitos: Python 3.12 recomendado, internet para instalar dependências. Clone o repositório ou extraia o ZIP e abra o PowerShell na pasta que contém `app.py`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage_users.py add admin-local --role admin
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Abra http://localhost:8501 se o navegador não abrir automaticamente. Para interromper, pressione Ctrl+C. Não é necessário alterar a política de execução do PowerShell. Se `py -3.12` não estiver disponível, use `python -m venv .venv` com uma versão compatível.

Linux/macOS: `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, `.venv/bin/python manage_users.py add admin-local --role admin`, `.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1`.

## Local Security

A v0.5 exige conta provisionada pelo CLI, sessão autenticada e RBAC. Sem credenciais padrão. Consulte [Threat Modeling](docs/THREAT_MODEL.md) e [guia de segurança](docs/SECURITY.md). Uso exclusivamente local; não exponha na rede.

## Modules

- Dashboard: KPIs/KRIs calculados dos registros atuais.
- Controls & SoA: 12 registros iniciais, aplicabilidade, justificativa, implementação, avaliação e responsável.
- ISO Coverage: 93 referências do Anexo A e 30 itens detalhados das cláusulas 4–10; registro de decisões e exportação do catálogo/checklist.
- Requirements Checklist: 7 macrotemas históricos das cláusulas 4–10, incluindo observação sobre a emenda climática de 2024.
- Risk Matrix: pontuações inerente e residual, matriz 5×5, vínculo com controle, tratamento e status.
- Documents & Policies: versão, responsável, prazo de revisão e status.
- Evidence: metadados, referências fictícias, validade, status e vínculo com controles.
- Secure Evidence Management: role-scoped synthetic text attachments, AES-GCM, SHA-256 and keyed custody events.
- Action Plans: achados, ações, responsáveis, prazos, vínculos e verificação de encerramento.
- Security Awareness: campanhas, público, meta e conclusões.
- Intelligence & Alerts: regras determinísticas e geração de prompt para revisão externa.
- GRC Assistant: baseline por regras, modo híbrido com extração determinística e seleção de recomendações por LLM local, e modo LLM experimental.
- Audit Trail & Exports: registro local de alterações, CSV por módulo e pacote ZIP de revisão com indicadores, alertas e manifesto SHA-256.

Cada cadastro permite inserir e atualizar registros; não há exclusão pela interface. A base é criada automaticamente em `data/grc.db`, com datas relativas à primeira execução. Alterações persistem após reiniciar. Para reiniciar a demonstração, pare o aplicativo, faça backup e renomeie o banco. O aplicativo criará outro banco na próxima execução.

## Architecture

```
Streamlit (app.py)
    ↓ formulários / dashboards / exportação
Python + Pandas (core.py)
    ↓ validação, consultas SQL, métricas, regras
SQLite (data/grc.db)
```

Relacionamentos: controles 1:N evidências; controles 1:N riscos; controles/riscos 1:N planos de ação. Documentos, checklist e campanhas são cadastros independentes nesta versão. O histórico registra o JSON anterior e posterior das alterações feitas pela interface/backend. Os dados iniciais não geram entradas de histórico.

## Metrics & Definitions

| Indicador | Fórmula |
|---|---|
| Conformidade dos controles | Conformes / aplicáveis ×100 (não avaliados ficam no denominador) |
| Cobertura de avaliação | Avaliados / aplicáveis ×100 |
| Cobertura de evidências | Aplicáveis com ≥1 evidência validada e vigente / aplicáveis ×100 |
| Ações atrasadas | Abertas ou em andamento com prazo anterior à data atual |
| Riscos residuais altos/críticos em aberto | P residual × I residual ≥15, excluindo tratados e aceitos |
| Adesão a treinamento | Soma de conclusões / soma de metas ×100 |
| Revisões vencidas | Documentos com revisão anterior à data atual |
| Macrotemas históricos conformes | Macrotemas históricos conformes / total histórico ×100 |

Escala ilustrativa de risco: probabilidade e impacto de 1 a 5; 1–4 baixo, 5–9 moderado, 10–14 elevado, 15–25 alto/crítico. Não é uma escala prescrita pela ISO. Aceite formal, avaliação da efetividade e suficiência de evidências exigem revisão humana. Percentuais não constituem nota de certificação.

## Demo Walkthrough (5 minutes)

1. Mostre o dashboard: no cenário inicial, 6 de 11 controles aplicáveis conformes (54,5%), uma ação atrasada e dois riscos residuais altos/críticos em aberto.
2. Abra A.5.18 e mostre o vínculo com E02 (evidência vencida), R01 (risco de acesso indevido) e AC01 (ação atrasada).
3. Em Evidence, crie uma nova referência sintética para A.5.18. Valide a evidência após avaliar seu conteúdo fictício. O indicador de cobertura aumenta, mas a conformidade não muda automaticamente.
4. Em Action Plans, conclua AC01 somente após preencher a verificação de efetividade simulada. Confira a redução das ações atrasadas e o histórico. Não altere o risco residual nem marque o controle conforme sem reavaliação humana.
5. Mostre os alertas e abra o GRC Assistant. Compare regras, modo híbrido e LLM experimental; revise sugestões e exporte o JSON. O modo com LLM exige Ollama local e consentimento.

## Testing

Com as dependências instaladas: `python -m unittest discover -s tests -v`. Os testes usam bancos temporários. A nova suíte prevê 68 testes; CI da branch confirmará a execução. The v0.5 development branch passed 78/78 tests in [CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48394144909), including 7 new input validation and naming compatibility tests. A v0.4 teve 53/53 testes aprovados na [CI do PR #7](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48347258198) e CI aprovada [após o merge](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48357242331). A suíte inclui 13 testes de backend, 3 de exportação, 5 de catálogo ISO, 13 de IA, 4 de interface, 7 de benchmark e 8 de arquitetura híbrida. Os testes de integração LLM usam transporte simulado. O arquivo `test-results.txt` registra a execução histórica da v0.2. A v0.3 teve 24 testes aprovados na [CI do PR #5](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48301285516). A CI executa a suíte com Streamlit instalado.

## Limitations & Roadmap

- Catálogo didático de 93 referências e 30 itens detalhados; a base inicial possui 12 decisões de aplicabilidade e 7 macrotemas históricos. Os demais controles permanecem pendentes, não não aplicáveis. Os itens detalhados não são automaticamente avaliados a partir dos macrotemas. Os textos são paráfrases curtas, não cópia da norma. Uma SoA completa exige avaliação de todos os controles de referência, controles adicionais necessários, justificativas e escopo real.
- A emenda de 2024 é sinalizada no checklist, sem avaliação integral.
- Evidências são referências fictícias; o catálogo legado usa referências; o vault separado oferece upload sintético, integridade e cadeia de custódia limitada. Um registro validado não comprova sozinho a efetividade de um controle.
- Autenticação local e RBAC implementados nesta branch; the evidence vault encrypts attachment bytes only; formal risk approval, whole-database encryption and tamper-proof logs remain out of scope. Uso local, individual e sintético. Não publicar com dados sensíveis.
- IA generativa: integração local opcional com Ollama; validação estrutural e de trechos não garante qualidade semântica. Dois experimentos locais foram realizados; a avaliação é restrita às três evidências sintéticas, com uma repetição por abordagem. Recomendações exigem revisão humana. Não há garantia de imunidade a prompt injection.
- Próximas versões: revisar o catálogo contra referência normativa licenciada; vincular documentos e treinamentos a controles, adicionar aprovação de riscos e implantar ambiente demonstrativo isolado.

## Official References

- ISO/IEC 27001:2022: https://www.iso.org/standard/27001
- ISO/IEC 27001:2022/Amd 1:2024: https://www.iso.org/standard/88435.html
- ISO/IEC 27002:2022: https://www.iso.org/standard/75652.html
- Streamlit: https://docs.streamlit.io/

As normas são protegidas por direitos autorais. Consulte exemplares licenciados para uso normativo. Os dados são sintéticos e não correspondem a clientes reais.

## GitHub Integration

O workflow `.github/workflows/ci.yml` executa testes em Python 3.12 para pushes, pull requests e acionamento manual. A configuração Dependabot propõe atualizações mensais. O arquivo `.gitignore` exclui banco local, ambientes e segredos; revise os arquivos antes de publicar. Veja [guia de publicação](docs/GITHUB.md).

## Review Package

Using the authenticated offline CLI (see [Secure Export](docs/SECURE_EXPORT.md)), the review ZIP contains tabelas do ISMS, catálogo, checklist detalhado, cobertura ISO, alertas e indicadores calculados a partir de uma leitura consistente. O manifesto registra SHA-256 de cada arquivo. Hashes não autenticam a autoria nem comprovam a validade das evidências. A exportação CSV neutraliza prefixos comuns de fórmulas em células textuais.

## Release Notes

- [Notas de lançamento v0.4.0](docs/releases/v0.4.0.md) | [Release publicada](https://github.com/JGeovani/grc-compliance-intelligence/releases/tag/v0.4.0)
- [Notas de lançamento v0.3.0](docs/releases/v0.3.0.md)

## GRC Assistant

Três modos: Rules (no AI), Hybrid (Ollama + rules) e Local LLM (experimental), usando exclusivamente três evidências sintéticas versionadas. Revisão humana e exportação JSON; sem alteração automática do ISMS. Benchmark reproduzível com avaliação semântica humana e métricas de precision, recall, F1, latência e tokens. Veja [guia de IA](docs/AI.md).

## Synthetic Dossier & Demo

Consulte [docs/demo/README.md](docs/demo/README.md) para a política de segurança, procedimento IAM, amostras de evidência e o exercício de tratamento de desvio. Os arquivos são exemplos estáticos ligados aos identificadores fictícios iniciais. O GRC Assistant pode analisar três arquivos de evidências do catálogo fechado, mas não valida automaticamente sua efetividade nem aceita anexos arbitrários. O pacote de revisão exporta registros e metadados, não os arquivos do dossiê. Consulte os resultados atuais da CI na aba Actions.

## Hybrid AI Optimization & Experimental Results

Fatos e cálculos determinísticos, seleção de ações autorizadas pelo LLM, diagnóstico de erros e avaliação separada das recomendações. Veja [rodada inicial](docs/experiments/round-01.md) e [guia](docs/AI.md).

| Métrica | Rodada 1 — LLM experimental | Rodada 2 — híbrida |
|---|---:|---:|
| Respostas válidas | 2/3 (66,7%) | 3/3 (100%) |
| TP / FP / FN (avaliação estrita assistida) | 0 / 3 / 4 | 4 / 0 / 0 |
| Precision / Recall / F1 dos achados | 0% / 0% / 0% | 100% / 100% / 100% |
| Latência mediana das respostas válidas | 49,8515 s | 6,469 s |
| Tokens de entrada reportados | 539 | 982 |
| Tokens de saída reportados | 554 | 96 |
| Total de tokens reportados | 1.093 | 1.078 |
| Recomendações consideradas pertinentes na revisão assistida | Não mensurado | 4/4 |

Experimentos locais de 09/12/2026 com Qwen 2.5 3B, três evidências sintéticas (E02, E03, E04), uma repetição por abordagem. Classificações semânticas e aceitação das recomendações propostas em revisão assistida; o aceite humano final não foi confirmado separadamente. No híbrido, fatos e prioridades são extraídos por regras específicas das amostras; o LLM seleciona uma ação de um catálogo autorizado. O F1 do híbrido não mede a capacidade autônoma de detecção do LLM. As tarefas são diferentes e não constituem benchmark de generalização. A primeira rodada reporta latência e tokens apenas para duas chamadas válidas. A redução observada da mediana de latência foi de aproximadamente 87,0%; a redução de tokens de saída reportados, de 82,7%. Não são garantias de desempenho.

### Reproduce the Hybrid Experiment

```powershell
.\.venv\Scripts\python.exe ai_benchmark.py run --engine hybrid --model qwen2.5:3b --consent-local --out hybrid-v04.json
```

Revise os campos de classificação e recomendações conforme o guia de IA. Use o comando `ai_benchmark.py score` sobre o arquivo revisado. Relatórios brutos locais não são publicados.

## DevSecOps Security Pipeline

The [Security workflow](.github/workflows/security.yml) runs SAST (Bandit), SCA (pip-audit) and Secret Scanning (Gitleaks) on pushes, pull requests, manual dispatch and a weekly schedule on the default branch. Medium/high SAST findings, known dependency vulnerabilities, secret matches and incomplete scans fail their respective jobs. Security reports are retained for 14 days; raw secret matches are not uploaded. See [DevSecOps Guide](docs/DEVSECOPS.md). Security checks are not enforced as mandatory merge gates until repository rules are configured.

## Application Security — v0.5

v0.5 — local authentication, session management, RBAC, STRIDE Threat Modeling, server-side input validation and English presentation labels. See [Threat Model](docs/THREAT_MODEL.md), [Security Guide](docs/SECURITY.md) and [English Technical Naming Standard](docs/TERMINOLOGY.md). Data and legacy export contracts remain compatible. Provision an account before starting the application; do not expose it to a network. Secure Evidence Management adds encrypted synthetic attachments and a keyed custody chain; whole-database encryption remains out of scope. ISMS change history now supports authenticated enrollment and externally retained checkpoints. Evidence custody and authentication events are not anchored by these checkpoints. The Secure Evidence Management code baseline passed functional CI and all three DevSecOps scans; mandatory repository merge enforcement still requires separate configuration.

## Secure Evidence Management

See [Secure Evidence Guide](docs/EVIDENCE_SECURITY.md) for local key provisioning, supported files, access control, custody and backup requirements. Attachments are excluded from the existing review package and AI analyzer. Never upload real evidence.

### Security Acceptance — 2026-12-09

The author reported 11/11 manual Secure Evidence Management checks passed, including ownership isolation, viewer restriction, matching original/downloaded SHA-256 and custody verification. Verified automated results for commit `5d9aeae`: 94/94 tests passed; Bandit scanned 1,611 lines with zero medium/high findings; pip-audit checked 39 packages with zero known vulnerabilities reported; Gitleaks passed both scopes. See [Security Acceptance Report — SEM](docs/acceptance/SEM_ACCEPTANCE_REPORT.md), [CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48401152433) and [Security workflow](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48401152756). Manual results are author-reported, not independent certification. The PR remains open.

## Audit Trail Integrity & External Audit Checkpoint

Before saving ISMS records in v0.5, stop the application and run the one-time audit enrollment described in [Audit Integrity Guide](docs/AUDIT_INTEGRITY.md). Existing records are sealed as a legacy baseline without retroactive attestation. New changes are HMAC-linked and transactionally recorded. Admin history verification and an offline external checkpoint CLI support tamper and rollback detection within the documented trust model. Keep the audit key and latest checkpoint separately protected. No automatic external checkpoint enforcement or independent timestamping.

### Audit Integrity Security Acceptance — 2026-12-10

The author reported 11/11 manual ATI checks passed. Runtime screenshots show VERIFIED, seven protected events, zero legacy records, and D01 version 1.2 → 1.3 in the first visible change. Revision 2 (2026-12-11) inspected nine technical files: five JSON files, the complete audit CSV and three Git metadata files. The baseline/latest sequences (0/7), VERIFIED/EXTENDED/MATCH outputs and seven CSV events are structurally consistent; the original pre-change MATCH remains author-reported. Full JSON comparison confirmed six no-op updates (85.7% of this seven-event sample); ATI-F01 remediation is open. The archive SHA-256 and review method are recorded in SAR-ATI-001. Raw evidence and secrets are not published. Independent HMAC verification and external storage custody remain unproven. Verified code baseline `7aaeb12`: 116/116 tests passed; Bandit scanned 1,889 lines with zero medium/high findings; pip-audit checked 39 packages with zero known vulnerabilities reported; Gitleaks passed both scopes. See [SAR-ATI-001](docs/acceptance/ATI_ACCEPTANCE_REPORT.md), [CI](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48465235472) and [Security workflow](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48465235454). Together with SEM, 22/22 defined manual criteria were reported passed. This is scoped laboratory acceptance, not independent security certification or release approval. The PR remains open.

### Audit Trail Quality & Usability Improvements

ATI-F01–ATI-F04 remediation is submitted for review: validated no-op prevention, structured read-only field comparison, human-readable UTC authentication timestamps and standardized Integrity Scope label. Existing history, checkpoint format and raw CSV contract remain unchanged. See [regression acceptance plan](docs/acceptance/ATI_IMPROVEMENT_PLAN.md). Automated baseline `f4b90da`: 127/127 tests passed on push and PR; Bandit scanned 2,000 lines with zero medium/high findings; pip-audit checked 39 dependencies with zero known vulnerabilities reported; Gitleaks passed both scopes. Local manual regression acceptance remains pending.

### OWASP ASVS Gap Assessment

[ASVS-GA-001](docs/ASVS_GAP_ASSESSMENT.md) covers all 70 ASVS 5.0.0 L1 requirements and 31 selected higher-level requirements. [SCTM-001](docs/SECURITY_CONTROL_MATRIX.md) maps all 17 internal security requirements; [SRP-001](docs/SECURITY_REMEDIATION_PLAN.md) tracks residual gaps. First-party evidence review, not ASVS level attainment, independent testing or production approval. Local manual regression and release gates remain pending.

### Browser & Runtime Security Verification

[BRS-001](docs/acceptance/BRS_ACCEPTANCE_PLAN.md) adds a separate real Chromium/HTTP regression workflow with disposable accounts, data and keys. Twelve blocking checks, two nonblocking media-access diagnostics and ten manual criteria. At b273c89, three Linux/Windows runs passed 12/12 and one Windows run stopped at A10 (9/12). BRS-F01 reproduced in all three complete runs: anonymous prepared CSV access. Release remains blocked; see [remediation decision record](docs/acceptance/BRS_F01_REMEDIATION_PLAN.md). Existing data and application behavior are unchanged by the test review.

### Secure Export & Delivery (SED-001)

BRS-F01 remediation replaces browser file downloads with authenticated offline exports. Stop Streamlit, use the same database/key configuration, and run `python manage_exports.py documents --username admin-local --out-dir <existing-protected-directory>` (replace placeholders). Existing CSV, review ZIP, original attachment and prompt contracts are preserved; session-only AI JSON is copied from its authorized view. See [Secure Export](docs/SECURE_EXPORT.md) and [SED acceptance plan](docs/acceptance/SED_ACCEPTANCE_PLAN.md). No schema or key migration. Verification and release disposition pending.
