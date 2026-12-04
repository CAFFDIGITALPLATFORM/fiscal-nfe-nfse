# Site de documentação (GitHub Pages)

O site é um único arquivo estático, sem dependências externas e sem
JavaScript: `site/index.html` (PT-BR, cores CAFF — creme, tinta, laranja
e teal). Ele apresenta o projeto, o passo a passo completo (baixar,
instalar MCP/Skill, wizard + vault + A1, homologação primeiro, emitir,
eventos, validação XSD, monitoramento), links para cada documento do
repositório, a seção de doação (chave Pix **leo@venhapix.com**) e o link
de download do ZIP do `main`.

## URLs

- Site: https://caffdigitalplatform.github.io/fiscal-nfe-nfse/
- Repositório: https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse
- Download (ZIP do main): https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/archive/refs/heads/main.zip

## Como o Pages está configurado

Fonte: branch `main`, pasta `/` (raiz), via API do GitHub Pages
(`POST /repos/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/pages` com
`source.branch=main`, `source.path=/`). A API do Pages **só aceita**
`/` ou `/docs` como pasta — `/site` foi rejeitado com HTTP 422 — por
isso o site real continua em `site/index.html` e há um `index.html` na
raiz que redireciona para `./site/` (a URL
https://caffdigitalplatform.github.io/fiscal-nfe-nfse/site/ também
serve o site diretamente). O GitHub Pages pode levar
alguns minutos para propagar depois do primeiro push — se o site ainda
não responder, aguarde e confira o status com:

```bash
gh api repos/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/pages --jq '{status, html_url}'
curl -sI https://caffdigitalplatform.github.io/fiscal-nfe-nfse/
```

## Como atualizar

1. Edite `site/index.html` no pacote local.
2. Publique no repositório (mesmo processo da publicação do pacote:
   árvore limpa, sem `vault/` real, sem `simulacao/staging/`, sem `.pfx`).
3. O Pages republica automaticamente a cada push no `main`. Não é
   preciso tocar na configuração do Pages novamente.

## O que o site NÃO faz

- Não executa nada: é só documentação estática, sem backend, sem
  formulário e sem coleta de dados.
- Não carrega o editor XML nem o MCP — esses continuam locais
  (`editor/editor.html`, `mcp/server.py`).
