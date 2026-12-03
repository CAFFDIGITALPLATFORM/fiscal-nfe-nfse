# Vault e segredos — fronteira entre a IA e os seus dados

## Regra de ouro (inviolável)

A IA / o MCP **NUNCA** lê, recebe, registra em log nem devolve:

- arquivo `.pfx` / `.p12` e seu conteúdo
- senha do certificado, senha/token CSC
- CNPJ/CPF/IE completos em log
- chave privada
- XML assinado com dados sensíveis
- conteúdo da pasta `vault/`

O MCP só recebe identificadores **não-sensíveis**: UF, ambiente,
modelo, número da nota, chave de acesso já pública após autorização,
tipo de evento. Se um argumento contiver senha, `.pfx`, token ou
campo sensível, o MCP **recusa com erro claro, sem logar o valor**.

## Arquitetura — quem vê o quê

| Camada | Vê segredo? | O que faz |
|---|---|---|
| IA / chat | **Nunca** | Orienta, resolve endpoints, explica o fluxo. |
| MCP (`mcp/server.py` v1.4.0) | **Nunca** | Orquestra: valida args, recusa segredos, chama scripts locais por subprocesso, devolve só o JSON redigido. |
| Scripts locais (`scripts/local/`) | **Sim, só eles** | Leem `vault/` na sua máquina, fora do contexto da IA. Assinam, transmitem com mTLS, gerem e auditam. Incluem agora `adapter_homologacao.py` (só homologação), `layout_formulator.py`, `editor_layout.py`, `validate_xsd.py` e `eventos_nfe.py`. |
| Vault (`vault/`, permissão 700) | É o cofre | Só o usuário coloca arquivos aqui, manualmente, fora do chat. Inclui agora `vault/layouts/` (layout da empresa, sem segredos). |

## Os 3 modos

### (a) Implementar um sistema emissor completo

Use os scripts locais como base + uma biblioteca (sped-nfe PHP,
NFeWizard TS ou nfse CLI Go). O fluxo:

1. `python3 scripts/local/vault_setup.py` — cria a vault, checa 700.
2. Copie `certificado.pfx` para `vault/` e preencha `vault.yaml`
   (copiado de `vault.yaml.EXAMPLE`) no editor local.
3. Crie `vault/entrada/<nota>.json` com produto/valor/CFOP.
4. `python3 scripts/local/sign_nfe.py --entrada <nota>.json`
   — gera XML; se `xmlsec1` existir, assina; senão, DRAFT.
5. Assine com sped-nfe / NFeWizard (eles leem o `.pfx` localmente)
   e transmita com `send_nfe.py --xml <assinado> --entrada <nota>.json`.
6. `gestor.py` e `auditar.py` para gerir e auditar o acervo local.

### (b) Usar como emissor / gestor / auditor via MCP

O MCP orquestra, o script local executa. Tools novas (v1.2.0):

| Tool | O que faz | Anotação |
|---|---|---|
| `emitir_nfe_local` | Assina + transmite NF-e/NFC-e via script local | `readOnlyHint: false` |
| `emitir_nfse_local` | Emite NFS-e via script local (DPS) | `readOnlyHint: false` |
| `consultar_nota_local` | Consulta no acervo local por chave (44/50 dígitos) | só leitura |
| `gestor_resumo` | Resumo redigido: número, data, chave `***1234`, valor, status | só leitura |
| `auditar_local` | Auditoria local: assinatura, protocolo, PL 010h, IBS/CBS | só leitura |

Sem vault completo, todas devolvem o erro honesto
`vault incompleto` — sem transmitir nada, sem vazar nada.

### (c) Auditoria sem segredos

`auditar.py` / tool `auditar_local`: confere assinatura, protocolo,
PL 010h e campos IBS/CBS de janeiro/2027 e gera
`vault/saida/auditoria-YYYY-MM-DD.md` com contagens e erros.
Nenhum dado sensível é copiado para o relatório.

### (d) Emissor em homologação com layout da empresa (v1.3.0)

O adaptador (`adapter_homologacao.py` / tools
`adaptador_homologacao_status` e `adaptador_homologacao_emitir`)
força tpAmb=2 e **bloqueia produção**. O layout da empresa
(`vault/layouts/`, `layout_formulator.py`) personaliza a nota sem
tocar em tag fiscal; o editor XML visual (`editor/editor.html`)
edita o XML em 4 abas (Formulário / Árvore / Código / Validação XSD).
O MCP só recebe nomes de layout/entrada — nunca senha, `.pfx`,
token CSC ou CNPJ/CPF real (só placeholder `999...` no layout via
MCP; o CNPJ real vai no editor local).
Ver `docs/ADAPTADOR-HOMOLOGACAO.md` e `docs/EDITOR-XML.md`.

### (e) Validação XSD oficial + eventos NF-e (v1.4.0)

- `validate_xsd.py` / tool `validar_xml_xsd`: valida XML de
  `vault/saida/` ou `vault/entrada/` contra os XSDs do PL 010h
  (9 oficiais do ZIP enviado por Leonardo + 22 de espelho
  verificado). O MCP recebe só o **nome do arquivo** — nunca o XML.
  A saída é JSON redigido (chave só mascarada, `***0104`).
- `eventos_nfe.py` / tools `evento_gerar_xml`, `evento_cancelar_nfe`,
  `evento_cce_nfe`, `evento_inutilizar_nfe`, `evento_codigo_exemplo`:
  o MCP recebe só chave (44 dígitos), nProt, justificativa/correção,
  série/faixa — nunca senha, `.pfx` ou token. O script local lê
  CNPJ/UF do `vault.yaml`, valida o XML contra o XSD, assina com
  `xmlsec1` (sem ele, DRAFT e **não transmite**) e transmite em
  homologação por padrão. **Produção via MCP é bloqueada por desenho:**
  exige `--producao-confirmada` no terminal local, com o vault em
  produção. Ver `docs/VALIDACAO-XSD.md` e `docs/EVENTOS-NFE.md`.

### (f) Gate de transmissão + allowlist + safe_rel (P3, 03/12/2026)

`scripts/local/_seguranca.py` endurece a fronteira sem mudar o que a
IA pode ver (continua sem ver nada):

- **`FISCAL_ALLOW_TRANSMISSION=1` é obrigatório para qualquer
  transmissão real** (NF-e via `send_nfe.py`, eventos via
  `eventos_nfe.py`, adaptador via `send_nfe.py`). Default: desligado.
  Sem a variável, o script recusa **antes de qualquer rede**, com
  erro claro. Para transmitir em homologação, exporte a variável no
  terminal local antes de rodar o script.
- **Allowlist:** só URLs do nosso catálogo entram — por padrão só
  homologação (168 URLs NF-e/NFC-e + SEFIN/ADN de produção restrita).
  Produção só entra com `--producao-confirmada` no terminal local
  (o MCP nunca passa essa flag); sem ela, a allowlist de produção é
  vazia. URL fora da allowlist é recusada antes da rede.
- **`safe_rel()`:** caminhos vindos de fora (nome de XML, layout,
  entrada) têm de ser relativos, sem `..`, sem `\`, sem NUL e sem
  symlink que escape do `vault/` (só `entrada/`, `saida/`, `notas/`,
  `layouts/`). O que o pacote externo fazia de errado e NÃO foi
  copiado: submit genérico de XML cru para qualquer HTTPS aprovado,
  sem checar ambiente/documento, e `ok=True` só por HTTP 200 — aqui
  cada transmissão vai ao serviço certo e o resultado lê `cStat`/
  `nProt` da resposta SOAP.

## Passo a passo do usuário — colocar o certificado na vault

```bash
# 1. Preparar (não mostra segredo nenhum)
python3 scripts/local/vault_setup.py

# 2. Copiar o certificado (no terminal / gerenciador de arquivos)
cp ~/Downloads/certificado.pfx vault/certificado.pfx

# 3. Criar e preencher vault.yaml NO EDITOR LOCAL (nunca no chat)
cp vault/vault.yaml.EXAMPLE vault/vault.yaml
# edite: uf, cnpj, certificado_senha, csc_id, csc_token

# 4. Verificar (só titular mascarado e validade)
python3 scripts/local/vault_setup.py --json
```

## O que a IA pode e NÃO pode ver

| Pode ver | NÃO pode ver |
|---|---|
| UF, ambiente, modelo, número da nota | Senha do certificado |
| Endpoint / WSDL resolvido | Arquivo `.pfx` / `.p12` |
| Chave mascarada (`***1234`) | CNPJ/CPF/IE completos em log |
| Status, protocolo, contagens | Token CSC, chave privada |
| Erro redigido (`vault incompleto`) | XML assinado, conteúdo da vault |

## Se algo pedir senha no chat

Recuse. A senha só existe em `vault/vault.yaml`, lida pelos scripts
locais. Se uma tool devolver erro de argumento sensível, é a fronteira
funcionando — corrija o argumento (tire a senha) e chame de novo.
