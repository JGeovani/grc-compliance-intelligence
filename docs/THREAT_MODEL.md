# Threat Modeling — Application Security v0.5 (primeira iteração)

Escopo: execução individual/local de Streamlit, SQLite, dossiê sintético, exportações, Ollama em loopback e CI. Usuários locais autorizados, visitantes não autenticados, processos locais e dependências são atores relevantes. Não é certificação ASVS, teste de invasão ou autorização de produção. O operador do sistema operacional e o código Python são confiáveis; quem controla arquivos/processos locais pode contornar a aplicação.

## DFD e fronteiras

```mermaid
flowchart LR
  U[Usuário no navegador] -->|F1: HTTP loopback| A[Streamlit / gate de sessão]
  A -->|F2: token e permissão| G[Gateway de autorização]
  G -->|F3: consultas e alterações| D[(SQLite SGSI)]
  A -->|F4: autenticação| S[(SQLite de segurança)]
  G -->|F5: dados e manifesto| X[Exportações locais]
  A -->|F6: amostras sintéticas| L[Ollama loopback]
  L -->|F7: JSON não confiável| A
  C[Operador CLI] -->|F8: provisionamento offline| S
  R[GitHub / dependências] -->|F9: código e pacotes| A
```

B1: navegador ↔ processo Streamlit; B2: processo ↔ arquivos SQLite/exportações; B3: Streamlit ↔ Ollama (resposta não confiável); B4: cadeia de suprimentos ↔ ambiente local. HTTP apenas loopback; não expor na rede. Credenciais, token de sessão, dados SGSI, logs, arquivos de evidência, relatórios, disponibilidade e integridade do código são ativos.

## Registro de ameaças STRIDE

Escala didática: probabilidade e impacto 1–5, risco = P × I; >=15 prioritário. Residual é estimativa de projeto, não medição. Estado implementado significa controle em código, sujeito a testes.

| ID | STRIDE | Cenário / fluxo | P×I inicial | Controle | Residual estimado | Estado |
|---|---|---|---:|---|---:|---|
| TM-01 | S | F1 acesso anônimo ao SGSI | 5×5=25 | Gate antes de inicializar/ler banco, contas CLI sem padrão | 2×5=10 | Implementado |
| TM-02 | S | F4 tentativas de senha | 4×4=16 | PBKDF2 SHA-256 600k, sal, comparação constante, limite global | 2×4=8 | Implementado |
| TM-03 | T/E | F3 alteração por leitor | 5×5=25 | Gateway valida sessão e permissão write antes de salvar | 2×5=10 | Implementado |
| TM-04 | R | F3 alterações sem autor | 4×4=16 | Ator derivado de sessão e registro na mesma transação | 2×4=8 | Implementado; não inviolável |
| TM-05 | I | F5 exportação não autorizada | 4×4=16 | Exportação SGSI e histórico reservados a admin | 2×4=8 | Implementado; dados visíveis podem ser copiados |
| TM-06 | S/E | F1 sessão reutilizada após saída/inatividade | 4×5=20 | Token aleatório, hash no servidor, revogação, 15 min idle/8 h absoluto | 2×5=10 | Implementado |
| TM-07 | T/I | F6/F7 prompt injection ou saída inventada | 3×4=12 | Catálogo sintético fechado, validação, ações autorizadas no híbrido | 2×4=8 | Mitigação parcial v0.4 |
| TM-08 | D | F4/F6 esgotamento de CPU ou bloqueio | 4×4=16 | Limite global login, timeout Ollama e limites de saída | 3×4=12 | Parcial; throttle pode ser abusado para DoS |
| TM-09 | I/T | F3/F4 acesso aos arquivos no SO | 4×5=20 | ACL do SO, backup, segregação e criptografia planejada | 4×5=20 | Aberto |
| TM-10 | T/E | F9 dependência comprometida | 3×5=15 | CI e Dependabot atuais; SCA/SAST/secret scan planejados | 3×5=15 | Aberto |
| TM-11 | I/T | F1 exposição remota / requisições cross-origin | 4×5=20 | Bind loopback, CORS/XSRF, static serving desabilitado | 2×5=10 | Configurado; não testado em rede |
| TM-12 | R/T | F2 adulteração do histórico ou logs pelo operador | 3×5=15 | Logs locais e ator; integridade/ancoragem externa futura | 3×5=15 | Aberto |

## Requisitos e critérios

SEC-01 negar acesso anônimo antes de carregar dados; SEC-02 autorização server-side para leitura, alteração, IA, exportação e auditoria; SEC-03 credenciais sem senha padrão; SEC-04 logout e expiração/revogação; SEC-05 atribuição de alterações; SEC-06 configuração loopback; SEC-07 testes negativos. Consulte [guia de segurança](SECURITY.md). Reavaliar ameaças ao adicionar upload, rede, OIDC, novos papéis ou serviços externos.

Referências: [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html), [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/), [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [Streamlit config](https://docs.streamlit.io/develop/api-reference/configuration/config.toml).

## Input validation and naming compatibility

| ID | STRIDE | Threat / flow | Initial risk | Control | Residual risk | Status |
|---|---|---|---:|---|---:|---|
| TM-13 | T/D | Invalid types, oversized strings, malformed dates and unexpected fields in F3 | 4×4=16 | Server-side input validation, parameterized SQL, database constraints and atomic write transaction | 2×4=8 | Implemented; residual score is illustrative |

SEC-08: reject malformed writes without modifying records or audit history. SEC-09: presentation labels must not affect persisted values or authorization. See [English Technical Naming Standard](TERMINOLOGY.md). Existing trusted local files may bypass application-level validation; not a production security boundary.
