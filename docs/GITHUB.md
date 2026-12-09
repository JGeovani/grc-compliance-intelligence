# Publicação e fluxo de desenvolvimento

1. Crie um repositório vazio chamado `grc-compliance-intelligence` em https://github.com/new, sem README, licença ou .gitignore inicial. Escolha a visibilidade conscientemente.
2. Abra o PowerShell na pasta extraída que contém app.py (não dentro do projeto antigo).
3. Execute os comandos abaixo; revise a lista de arquivos antes do commit. Não publique bancos, evidências reais ou chaves.

```powershell
git init -b main
git add .
git status --short
git diff --cached --stat
git commit -m "feat: GRC portfolio MVP with automated validation"
git remote add origin https://github.com/JGeovani/grc-compliance-intelligence.git
git push -u origin main
```

Se o Git solicitar autenticação, use o Git Credential Manager ou o fluxo oficial do GitHub CLI. Nunca armazene tokens nos arquivos. Se o repositório já tiver commits, clone-o e adicione os arquivos em uma branch; não faça push forçado.

Na aba Actions, verifique o workflow CI — Python. O selo só comprova uma execução aprovada quando o workflow efetivamente terminar com sucesso. Para evoluções, use branches e pull requests, por exemplo `feature/catalogo-controles`. Se quiser uma aplicação web executável, Streamlit Community Cloud pode usar esse repositório; GitHub Pages por si só não executa Python. Não hospede dados reais neste protótipo.
