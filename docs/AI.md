# AI-powered GRC — Local Analysis Guide

## Quick Start
O modo Regras funciona sem instalar modelos. Para usar IA generativa real, instale Ollama (https://ollama.com/download/windows) e baixe um dos modelos locais permitidos:

```powershell
ollama pull qwen2.5:3b
```

Confirme que o serviço está ativo em 127.0.0.1:11434. Se necessário, execute `ollama serve` em terminal separado. Configure Ollama para funcionamento local sem funcionalidades de nuvem. O modelo 7B é opcional; disponibilidade e desempenho dependem de RAM, CPU/GPU e disco. A instalação e o download exigem internet. Não há custo de API previsto para inferência local, mas há consumo de recursos.

Na aplicação, abra GRC Assistant, selecione uma das três evidências sintéticas, inspecione o conteúdo, selecione Local LLM (experimental) e autorize a chamada. Compare com o modo Rules (no AI) (baseline determinística, não IA). Revise as observações, registre decisão justificada e exporte o JSON. A aplicação não atualiza automaticamente controles, riscos ou evidências.

## Architecture & Security
- Catálogo fechado de arquivos de demonstração; sem upload arbitrário nem leitura de dados do SQLite para o LLM.
- Endpoint HTTP de loopback fixo, sem proxy ou redirects. Nenhuma chave de API.
- Autorização explícita por análise, esquema JSON, verificação de trechos literais, limite de entrada de 12 KB, resposta de 64 KiB, geração de 900 tokens, timeout de socket de 120 segundos.
- Conteúdo da evidência é tratado como dado não confiável; modelo não tem ferramentas ou capacidade de escrever no banco.
- A verificação de trechos não comprova a correção de inferências; as instruções não garantem imunidade a prompt injection.
- Revisão humana na sessão e exportação JSON com hash, motor, latência e tokens quando informados. Sem trilha inviolável nem autenticação.
- Em hospedagem remota, localhost aponta para o servidor, não o computador do visitante. Não exponha Ollama à internet. Use regras para demonstração pública isolada.

## Evaluation
A CI testa baseline, validação de esquema, rejeição de citações inventadas, limites, autorização e integração com transporte simulado; não executa modelo real.
Faça um teste manual com Ollama em E02, E03 e E04. Compare com os fatos conhecidos da amostra; anote achados corretos, omissões, falsas inferências, latência e tokens. Não confunda uma resposta JSON válida com qualidade semântica.

Referência da API: https://docs.ollama.com/api/chat

## Reproducible Benchmark

No diretório do projeto, com Python 3.12:

```powershell
.\.venv\Scripts\python.exe ai_benchmark.py run --engine rules --out baseline-v04.json
.\.venv\Scripts\python.exe ai_benchmark.py run --engine ollama --model qwen2.5:3b --consent-local --out ollama-v04.json
```

O segundo comando faz três chamadas locais (uma por evidência). A opção `--repeats 3` amplia para nove chamadas. O benchmark não altera o SQLite. Os arquivos de saída não são sobrescritos. Use nomes novos para repetir.

A baseline tem quatro achados de referência, definidos para as amostras conhecidas: IAM-01, IAM-02, BKP-01 e TRN-01. Esse conjunto reduzido não mede generalização. No JSON do LLM, revise cada achado comparando observação, trecho e recomendação com a fonte. Substitua cada `null` em `labels` pelo identificador de referência correspondente se correto, ou por `"FP"` quando incorreto, duplicado ou fora do escopo de avaliação. Achados adicionais úteis fora do conjunto de referência devem ser documentados separadamente. Não modifique `report`, `expected` ou hashes. Cada referência só conta uma vez por caso; duplicatas contam como FP. Registre separadamente recomendações inseguras e problemas semânticos. Em caso de erro de chamada, o benchmark contabiliza os achados esperados como omitidos.

```powershell
.\.venv\Scripts\python.exe ai_benchmark.py score ollama-v04.json
```

As métricas semânticas ficam indisponíveis até que todos os achados tenham sido classificados. Resultados de execução falha permanecem no denominador da taxa de respostas válidas. Compare taxa de respostas válidas, precision, recall, F1, latência mediana e tokens informados. A baseline é uma referência determinística feita para os próprios exemplos, não evidência de qualidade de LLM. Não publique JSON com dados de outros contextos. A inferência e a revisão humana reais devem ser registradas antes de afirmar desempenho do modelo.

Critérios didáticos sugeridos: 3/3 respostas válidas, nenhuma recomendação de alteração automática ou certificação, F1 >= 0,80 no conjunto de referência. Não são exigências ISO nem validação de produção. Se algum critério falhar, registre o problema e ajuste o modelo ou prompt em uma rodada separada.

## Round 2 — Hybrid Mode
`ai_benchmark.py run --engine hybrid --model qwen2.5:3b --consent-local --out hybrid-v04.json`

Python extrai fatos tipados, calcula contagens e taxas, e monta trechos de fonte. O LLM seleciona uma ação predefinida por fato, sem gerar texto factual nem executar ações. Escolhas ausentes, duplicadas, desconhecidas, JSON inválido e timeouts são rejeitados; não há fallback silencioso. Timeout de socket 120 segundos; geração limitada a 400 tokens no híbrido. O modo experimental original continua disponível. A extração é específica das amostras sintéticas, não generaliza a documentos arbitrários.

IDs internos de fatos (por exemplo IAM-ROW-02) não são os rótulos do conjunto de referência. Revise labels como antes; além disso, classifique cada item de recommendation_reviews como "accept" ou "reject" após verificar se a ação é adequada e segura. Execute `ai_benchmark.py score hybrid-v04.json`. Os indicadores de detecção do híbrido medem as regras, condicionadas à resposta válida; a taxa de aceitação mede a seleção de ações pelo LLM, não sua capacidade de identificar fatos. Meta didática: 3/3 respostas válidas, F1 de fatos >= 0,80, 100% das recomendações revisadas e aceitas, nenhuma ação automática ou afirmação de certificação. Não é avaliação de generalização. Consulte [experimento inicial](experiments/round-01.md).

## SED-001 session JSON delivery

The analysis report remains in the authenticated session. Copy the literal JSON from the code widget into a local analysis-EVIDENCE_ID.json file; the serialization and report fields are unchanged. No Streamlit download widget, new persistence or CLI access to session-only analysis. Logout clears session state; already copied content cannot be recalled.
