# Application Security — operação local (v0.5 em desenvolvimento)

## Provisionar contas

Pare o aplicativo e faça backup do banco SGSI. No diretório do projeto:

```powershell
.\.venv\Scripts\python.exe manage_users.py add admin-local --role admin
.\.venv\Scripts\python.exe manage_users.py add analista-local --role analyst
.\.venv\Scripts\python.exe manage_users.py add leitor-local --role viewer
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

As senhas (15–128 caracteres) são solicitadas sem eco. Não use senhas reais de outras contas; não passe senhas por argumento. Não existem contas padrão ou registro público. Banco separado `data/auth.db` (ou GRC_AUTH_DB_PATH). O CLI roda apenas sob controle do operador local. Revogar conta: `python manage_users.py disable leitor-local`. Contas duplicadas são rejeitadas; recuperação/rotação de senha e gestão online não fazem parte deste incremento. Proteja arquivos e backups com ACL do SO; em Windows, revise permissões NTFS. Não apague o banco para resolver falhas de login sem backup.

## RBAC

| Permissão | viewer | analyst | admin |
|---|---|---|---|
| Ler SGSI | Sim | Sim | Sim |
| Cadastrar/alterar SGSI | Não | Sim | Sim |
| Assistente IA (inclui exportação JSON da própria análise) | Não | Sim | Sim |
| Exportar tabelas/ZIP SGSI | Não | Não | Sim |
| Histórico e eventos de segurança | Não | Não | Sim |
| Provisionar/revogar contas | Não | Não | Operador CLI do SO, não via UI |

Não é segregação formal de aprovação de riscos. O analista pode alterar os registros de GRC; workflow de dupla aprovação é futuro. Leitores podem copiar dados visíveis; RBAC não é DLP. O Gateway valida permissões no servidor antes das operações; chamadas diretas a core.py pelo operador local são fora da fronteira e não protegidas por RBAC.

## Controles

- PBKDF2-HMAC-SHA256, 600.000 iterações, sal aleatório de 16 bytes; senha não armazenada. Limite global persistente de 10 tentativas/minuto, incluindo sucessos; resposta genérica. Pode causar DoS local; não é proteção distribuída.
- Token aleatório de 32 bytes mantido em estado de sessão servidor; somente hash SHA-256 no SQLite. Expiração por inatividade de 15 minutos e absoluta de 8 horas, verificada em operações/reruns. Uma sessão ativa por conta; novo login invalida a anterior. Logout revoga token e limpa estado, desabilitar conta revoga sessões.
- Gate antes de carregar banco SGSI; deny by default; Gateway verifica a sessão e o papel a cada chamada. Nenhum papel definido via formulário.
- Coluna actor adicionada à tabela changes por migração idempotente, sem alterar registros anteriores. Eventos locais de segurança registram login, saída, expiração e negação; sem senhas/tokens. Histórico não inviolável.
- Bind 127.0.0.1, CORS/XSRF habilitados, static serving desligado, detalhes de erro ocultos por configuração. HTTP local somente, não publicar na internet. O operador pode sobrescrever a configuração; verificar comando e endereço efetivo.
- Não há upload, autenticação federada, MFA, criptografia do SQLite, TLS remoto, log externo, rate limit distribuído ou validação de produção. Arquivos de download já entregues não podem ser revogados. Processos locais/OS confiáveis podem contornar a aplicação.

## Homologação manual
Teste leitor, analista e admin em sessões separadas. Verifique acesso anônimo, escrita negada, ausência de exportações SGSI para não admins, eventos e ator de uma alteração, logout, revogação e preservação do banco. CI testa lógica de autorização e interface; não certifica segurança. Veja [Threat Modeling](THREAT_MODEL.md).
