# Changelog

## 0.4.0 — engenharia integrada; release pendente de homologação
- Assistente de GRC com baseline determinística e integração opcional com Ollama local.
- Análise de três evidências sintéticas, esquema JSON, verificação literal de trechos e revisão humana em sessão.
- Limites de entrada/saída e tokens, consentimento explícito, exportação JSON e testes com transporte simulado.

- Benchmark CLI com referência sintética, classificação humana, métricas e sete testes adicionais.

- CI do PR #6: 45/45 testes aprovados; integração à main. Inferência real e avaliação semântica ainda pendentes.

- Otimização híbrida e diagnóstico de falhas; 8 testes adicionais previstos; nova homologação pendente.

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
