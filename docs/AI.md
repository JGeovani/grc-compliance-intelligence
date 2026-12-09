# AI-powered GRC — v0.4 (em revisão)

## Executar
O modo Regras funciona sem instalar modelos. Para usar IA generativa real, instale Ollama (https://ollama.com/download/windows) e baixe um dos modelos locais permitidos:

```powershell
ollama pull qwen2.5:3b
```

Confirme que o serviço está ativo em 127.0.0.1:11434. Se necessário, execute `ollama serve` em terminal separado. Configure Ollama para funcionamento local sem funcionalidades de nuvem. O modelo 7B é opcional; disponibilidade e desempenho dependem de RAM, CPU/GPU e disco. A instalação e o download exigem internet. Não há custo de API previsto para inferência local, mas há consumo de recursos.

Na aplicação, abra Assistente de GRC, selecione uma das três evidências sintéticas, inspecione o conteúdo, selecione LLM local e autorize a chamada. Compare com o modo Regras (baseline determinística, não IA). Revise as observações, registre decisão justificada e exporte o JSON. A aplicação não atualiza automaticamente controles, riscos ou evidências.

## Arquitetura e segurança
- Catálogo fechado de arquivos de demonstração; sem upload arbitrário nem leitura de dados do SQLite para o LLM.
- Endpoint HTTP de loopback fixo, sem proxy ou redirects. Nenhuma chave de API.
- Autorização explícita por análise, esquema JSON, verificação de trechos literais, limite de entrada de 12 KB, resposta de 64 KiB, geração de 900 tokens, timeout de socket de 60 segundos.
- Conteúdo da evidência é tratado como dado não confiável; modelo não tem ferramentas ou capacidade de escrever no banco.
- A verificação de trechos não comprova a correção de inferências; as instruções não garantem imunidade a prompt injection.
- Revisão humana na sessão e exportação JSON com hash, motor, latência e tokens quando informados. Sem trilha inviolável nem autenticação.
- Em hospedagem remota, localhost aponta para o servidor, não o computador do visitante. Não exponha Ollama à internet. Use regras para demonstração pública isolada.

## Avaliação
A CI testa baseline, validação de esquema, rejeição de citações inventadas, limites, autorização e integração com transporte simulado; não executa modelo real.
Faça um teste manual com Ollama em E02, E03 e E04. Compare com os fatos conhecidos da amostra; anote achados corretos, omissões, falsas inferências, latência e tokens. Não confunda uma resposta JSON válida com qualidade semântica.

Referência da API: https://docs.ollama.com/api/chat
