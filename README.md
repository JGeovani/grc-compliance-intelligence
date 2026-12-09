# GRC Compliance Intelligence — ISO/IEC 27001:2022

**Autor:** Geovani dos Santos | MVP de portfólio (v0.4 — integrada; homologação local do LLM pendente)

Aplicação local para apoiar a manutenção de um SGSI fictício de uma prestadora de serviços digitais. Demonstra GRC, análise de dados, automação e análise assistida opcional por LLM local. Não é uma auditoria real, uma certificação, uma implementação integral da ISO ou um produto comercial.

## Executar (Windows PowerShell)

Requisitos: Python 3.12 recomendado, internet para instalar dependências. Clone o repositório ou extraia o ZIP e abra o PowerShell na pasta que contém `app.py`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Abra http://localhost:8501 se o navegador não abrir automaticamente. Para interromper, pressione Ctrl+C. Não é necessário alterar a política de execução do PowerShell. Se `py -3.12` não estiver disponível, use `python -m venv .venv` com uma versão compatível.

Linux/macOS: `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, `.venv/bin/python -m streamlit run app.py`.

## Módulos

- Dashboard: KPIs/KRIs calculados dos registros atuais.
- Controles e SoA: 12 registros iniciais, aplicabilidade, justificativa, implementação, avaliação e responsável.
- Cobertura ISO: 93 referências do Anexo A e 30 itens detalhados das cláusulas 4–10; registro de decisões e exportação do catálogo/checklist.
- Checklist: 7 macrotemas históricos das cláusulas 4–10, incluindo observação sobre a emenda climática de 2024.
- Riscos: pontuações inerente e residual, matriz 5×5, vínculo com controle, tratamento e status.
- Documentos: versão, responsável, prazo de revisão e status.
- Evidências: metadados, referências fictícias, validade, status e vínculo com controles.
- Planos de ação: achados, ações, responsáveis, prazos, vínculos e verificação de encerramento.
- Conscientização: campanhas, público, meta e conclusões.
- Inteligência e alertas: regras determinísticas e geração de prompt para revisão externa.
- Assistente de GRC: baseline por regras ou análise opcional com LLM local de evidências sintéticas.
- Histórico e exportação: registro local de alterações, CSV por módulo e pacote ZIP de revisão com indicadores, alertas e manifesto SHA-256.

Cada cadastro permite inserir e atualizar registros; não há exclusão pela interface. A base é criada automaticamente em `data/grc.db`, com datas relativas à primeira execução. Alterações persistem após reiniciar. Para reiniciar a demonstração, pare o aplicativo, faça backup e renomeie o banco. O aplicativo criará outro banco na próxima execução.

## Arquitetura

```
Streamlit (app.py)
    ↓ formulários / dashboards / exportação
Python + Pandas (core.py)
    ↓ validação, consultas SQL, métricas, regras
SQLite (data/grc.db)
```

Relacionamentos: controles 1:N evidências; controles 1:N riscos; controles/riscos 1:N planos de ação. Documentos, checklist e campanhas são cadastros independentes nesta versão. O histórico registra o JSON anterior e posterior das alterações feitas pela interface/backend. Os dados iniciais não geram entradas de histórico.

## Indicadores e definições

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

## Roteiro de demonstração (5 minutos)

1. Mostre o dashboard: no cenário inicial, 6 de 11 controles aplicáveis conformes (54,5%), uma ação atrasada e dois riscos residuais altos/críticos em aberto.
2. Abra A.5.18 e mostre o vínculo com E02 (evidência vencida), R01 (risco de acesso indevido) e AC01 (ação atrasada).
3. Em Evidências, crie uma nova referência sintética para A.5.18. Valide a evidência após avaliar seu conteúdo fictício. O indicador de cobertura aumenta, mas a conformidade não muda automaticamente.
4. Em Planos de ação, conclua AC01 somente após preencher a verificação de efetividade simulada. Confira a redução das ações atrasadas e o histórico. Não altere o risco residual nem marque o controle conforme sem reavaliação humana.
5. Mostre os alertas e exporte o prompt para discussão em IA. Explique a distinção entre automação determinística e IA generativa.

## Testes

Com as dependências instaladas: `python -m unittest discover -s tests -v`. Os testes usam bancos temporários. A suíte anterior teve 45 testes aprovados na [CI do PR #6](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48327954600), incluindo 13 testes de IA, sete testes de benchmark e um teste adicional de interface (exige Streamlit). O arquivo `test-results.txt` registra a execução histórica da v0.2. A v0.3 teve 24 testes aprovados na [CI do PR #5](https://github.com/JGeovani/grc-compliance-intelligence/actions/runs/48301285516). A CI executa a suíte com Streamlit instalado.

## Limites e evolução

- Catálogo didático de 93 referências e 30 itens detalhados; a base inicial possui 12 decisões de aplicabilidade e 7 macrotemas históricos. Os demais controles permanecem pendentes, não não aplicáveis. Os itens detalhados não são automaticamente avaliados a partir dos macrotemas. Os textos são paráfrases curtas, não cópia da norma. Uma SoA completa exige avaliação de todos os controles de referência, controles adicionais necessários, justificativas e escopo real.
- A emenda de 2024 é sinalizada no checklist, sem avaliação integral.
- Evidências são referências fictícias; não há upload, verificação de conteúdo ou cadeia de custódia. Um registro validado não comprova sozinho a efetividade de um controle.
- Não há autenticação, RBAC, criptografia aplicada, armazenamento seguro de anexos, aprovação formal de riscos ou log inviolável. Uso local, individual e sintético. Não publicar com dados sensíveis.
- IA generativa: integração local opcional com Ollama; validação estrutural e de trechos não garante qualidade semântica. Testes usam transporte simulado; inferência real exige homologação local.
- Próximas versões: revisar o catálogo contra referência normativa licenciada; vincular documentos e treinamentos a controles, adicionar aprovação de riscos e implantar ambiente demonstrativo isolado.

## Referências oficiais

- ISO/IEC 27001:2022: https://www.iso.org/standard/27001
- ISO/IEC 27001:2022/Amd 1:2024: https://www.iso.org/standard/88435.html
- ISO/IEC 27002:2022: https://www.iso.org/standard/75652.html
- Streamlit: https://docs.streamlit.io/

As normas são protegidas por direitos autorais. Consulte exemplares licenciados para uso normativo. Os dados são sintéticos e não correspondem a clientes reais.

## Integração com GitHub

O workflow `.github/workflows/ci.yml` executa testes em Python 3.12 para pushes, pull requests e acionamento manual. A configuração Dependabot propõe atualizações mensais. O arquivo `.gitignore` exclui banco local, ambientes e segredos; revise os arquivos antes de publicar. Veja [guia de publicação](docs/GITHUB.md).

## Exportação para revisão

Na seção Histórico e exportação, o pacote ZIP reúne tabelas do SGSI, catálogo, checklist detalhado, cobertura ISO, alertas e indicadores calculados a partir de uma leitura consistente. O manifesto registra SHA-256 de cada arquivo. Hashes não autenticam a autoria nem comprovam a validade das evidências. A exportação CSV neutraliza prefixos comuns de fórmulas em células textuais.

## Notas da versão

[Notas de lançamento v0.3.0](docs/releases/v0.3.0.md).

## Assistente de GRC

Modo determinístico offline ou integração opcional com Ollama local, usando exclusivamente três evidências sintéticas versionadas. Revisão humana e exportação JSON; sem alteração automática do SGSI. Benchmark reproduzível com avaliação semântica humana e métricas de precision, recall, F1, latência e tokens. Veja [guia de IA](docs/AI.md).

## Dossiê sintético e demonstração

Consulte [docs/demo/README.md](docs/demo/README.md) para a política de segurança, procedimento IAM, amostras de evidência e o exercício de tratamento de desvio. Os arquivos são exemplos estáticos ligados aos identificadores fictícios iniciais. O Assistente de GRC pode analisar três arquivos de evidências do catálogo fechado, mas não valida automaticamente sua efetividade nem aceita anexos arbitrários. O pacote de revisão exporta registros e metadados, não os arquivos do dossiê. Consulte os resultados atuais da CI na aba Actions.

### Otimização híbrida (em revisão; 53 testes previstos)
Fatos e cálculos determinísticos, seleção de ações autorizadas pelo LLM, diagnóstico de erros e avaliação separada das recomendações. Veja [rodada inicial](docs/experiments/round-01.md) e [guia](docs/AI.md).
