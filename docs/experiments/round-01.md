# Experimento 01 — Qwen 2.5 3B (2026-12-09)

Dados agregados da primeira execução local, fornecida pelo autor: três casos, uma repetição. Revisão estrita assistida: 0 TP, 3 FP, 4 FN; F1 0%; 2/3 respostas aceitas pelo validador (66,7%); latência mediana das respostas aceitas 49.851,5 ms; 1.093 tokens informados nas duas respostas aceitas. Não inclui duração ou tokens da chamada rejeitada. Avaliação flexível de IAM-02: F1 28,6%; não atende a meta de 80%.

E02: omissão de privilégio administrativo com justificativa pendente; menção parcial à ausência de comprovação de revogação, citação do cabeçalho sem fundamento suficiente. E03: ValueError sem diagnóstico específico. E04: confusão entre contagens absolutas e percentuais. Os 45 testes de engenharia não medem qualidade semântica do modelo.

Ação: manter modo experimental, acrescentar modo híbrido com fatos calculados por Python e seleção de recomendações predefinidas pelo LLM. Avaliar separadamente qualidade da extração e adequação da seleção. Não atribuir F1 dos fatos ao LLM; não comparar como se fossem a mesma tarefa. Não houve publicação de release definitiva.
