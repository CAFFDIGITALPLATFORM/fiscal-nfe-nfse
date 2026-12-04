# Emissor localhost — NF-e / NFS-e (homologação)

`scripts/local/servidor_emissor.py` — servidor local que serve o editor
visual (`editor/editor.html`) e uma API mínima para gerar XML NF-e em
homologação a partir dos arquivos em `vault/entrada/` e dos layouts em
`vault/layouts/`. Roda **somente em `127.0.0.1`** — nunca exponha esta
porta para fora da máquina. Stdlib only, sem novas dependências.

## O fluxo completo

```
MCP orquestra (fiscal-nfe-nfse, 25 tools)
        │  passa só nomes de arquivos — nunca segredos
        ▼
scripts locais (fora do contexto da IA) — geram, assinam, transmitem
        │  layout_formulator.py, validate_xsd.py, sign_nfe.py,
        │  adapter_homologacao.py, send_nfe.py / send_nfse.py
        ▼
usuário interage pelo localhost (este servidor)
        │  ou deposita arquivos em vault/entrada/
        ▼
vault/saida/<numero>-layout.xml  (DRAFT → assinado → transmitido)
```

- **MCP orquestra:** o MCP resolve endpoints, documenta o fluxo e
  chama os scripts locais. Ele nunca vê senha, `.pfx`, token CSC ou
  conteúdo de `vault/`.
- **Scripts locais geram/assinam/transmitem:** só os scripts em
  `scripts/local/` leem `vault/`. Eles geram o XML, validam contra o
  XSD oficial do PL 010h, assinam (XMLDSig) e transmitem para a SEFAZ.
- **Usuário interage pelo localhost ou deposita arquivos em
  `vault/entrada/`:** abra `http://127.0.0.1:8765` no navegador para
  usar o editor visual, ou copie um JSON de entrada para
  `vault/entrada/` e gere o XML via `POST /api/gerar`.

## Como subir e parar

```bash
python3 scripts/local/servidor_emissor.py [--porta 8765]
# abrir http://127.0.0.1:8765
# parar com Ctrl+C
```

- Porta padrão **8765**; mude com `--porta` ou com a variável
  `FISCAL_PORTA`.
- Idioma das mensagens: `FISCAL_LANG=pt|en` (padrão `pt`). Com
  `FISCAL_LANG=en`, a raiz `/` serve `editor/editor.en.html`.

## Endpoints

Todas as respostas são JSON (exceto a página HTML), com erro genérico
sem detalhe sensível. O log de acesso registra método, rota e status —
nunca corpos de requisição.

### GET / — editor visual

Serve `editor/editor.html` (ou `editor.en.html` quando
`FISCAL_LANG=en`).

```bash
curl -i http://127.0.0.1:8765/
# HTTP/1.1 200 OK — página do editor
```

`GET /editor.html` e `GET /editor.en.html` também servem o editor no
idioma correspondente.

### GET /api/status — status do servidor e da vault

```bash
curl http://127.0.0.1:8765/api/status
```

```json
{
  "status": "ok",
  "servidor": "fiscal-nfe-nfse localhost",
  "porta": 8765,
  "ambiente": "homologacao",
  "idioma": "pt",
  "dry_run": true,
  "transmite": false,
  "vault": {
    "vault_existe": true,
    "permissao_700": true,
    "vault_yaml_existe": false,
    "certificado_pfx_existe": false,
    "certificado_senha_preenchida": false,
    "uf": "",
    "ambiente": "",
    "modelo": "",
    "cnpj_mascarado": "",
    "faltando": ["vault.yaml", "certificado.pfx", "certificado_senha em vault.yaml", "uf em vault.yaml", "cnpj em vault.yaml"]
  },
  "entradas": ["exemplo-nfe-001.json", "exemplo-nfe-layout-001.json", "exemplo-nfse-001.json"],
  "saidas": ["1-layout.xml"],
  "layouts": ["empresa-padrao.json"]
}
```

A vault aparece **só mascarada**: `vault_status()` devolve presença
e contagens, nunca valores — CNPJ sai como `***91`, e a lista de
`faltando` tem só nomes. As listas de entradas/saídas/layouts contêm
só **nomes de arquivos**, nunca conteúdo.

### GET /api/layouts — listar layouts

```bash
curl http://127.0.0.1:8765/api/layouts
# {"status": "ok", "layouts": ["empresa-padrao.json"]}
```

### GET /api/layouts/<nome> — ver um layout

```bash
curl http://127.0.0.1:8765/api/layouts/empresa-padrao.json
# {"status": "ok", "layout": "empresa-padrao.json", "conteudo": {...}}
```

O nome é validado com `safe_layout_name` (só basename `.json`
dentro de `vault/layouts/`) — path traversal é rejeitado com erro
genérico. Layouts com chave sensível ou campo personalizado proibido
são rejeitados por `validate_layout`.

### GET /api/entradas — listar entradas

```bash
curl http://127.0.0.1:8765/api/entradas
# {"status": "ok", "entradas": ["exemplo-nfe-001.json", "exemplo-nfe-layout-001.json", "exemplo-nfse-001.json"]}
```

Só nomes — nunca conteúdo.

### POST /api/upload — enviar entrada (.json/.xml)

Duas formas. Multipart (campo `arquivo`):

```bash
curl -F "arquivo=@nota.json" http://127.0.0.1:8765/api/upload
```

Ou JSON com o conteúdo em texto:

```bash
curl -X POST -H 'Content-Type: application/json' \
  -d '{"nome": "nota.json", "conteudo": "{...}"}' \
  http://127.0.0.1:8765/api/upload
```

Resposta (só nome salvo e tamanho):

```json
{"status": "ok", "arquivo": "nota.json", "tamanho_bytes": 271, "destino": "vault/entrada/", "aviso": "Arquivo recebido em homologacao. Nada foi transmitido."}
```

Regras: só `.json` ou `.xml`, no máximo **2 MB**, nome validado
contra path traversal (`safe_rel` + checagem de basename). **Nunca**
são aceitos `.pfx`, `.p12`, `.yaml` ou `.yml`.

### POST /api/gerar — gerar XML DRAFT + validar XSD

```bash
curl -X POST -H 'Content-Type: application/json' \
  -d '{"entrada": "exemplo-nfe-layout-001.json", "layout": "empresa-padrao.json"}' \
  http://127.0.0.1:8765/api/gerar
```
O endpoint carrega a entrada com `load_entrada`, o layout com
`load_layout`, gera o XML com `build_xml`, grava em
`vault/saida/<numero>-layout.xml` e roda `validate_xsd.py --json` via
subprocess. Resposta (resumo — nunca o XML nem segredos):

```json
{
  "status": "ok",
  "modo": "DRAFT",
  "dry_run": true,
  "transmitido": false,
  "assinado": false,
  "entrada": "exemplo-nfe-layout-001.json",
  "layout": "empresa-padrao.json",
  "arquivo": "1-layout.xml",
  "chave_mascarada": "***9992",
  "valor_total": 100.0,
  "resumo": {"emitente": {"cnpj_mascarado": "***91", "...": "..."}, "destinatario": {"...": "..."}, "itens": [], "totais": {}},
  "validacao_xsd": {"status": "ok", "valido": false, "xsd_usado": "nfe_v4.00.xsd", "modo": "xsd+lxml+estrutural", "erros": [], "quantidade_erros": 0},
  "aviso": "XML NAO ASSINADO (DRAFT). Valide contra o XSD do PL_010h e assine antes de transmitir. Este servidor nunca transmite."
}
```

**DRY-RUN POR PADRÃO:** este endpoint nunca transmite e nunca assina
com certificado real. Se o XML sair DRAFT, a resposta diz isso
claramente (`modo: "DRAFT"`, `assinado: false`,
`transmitido: false`). **Não existe flag de produção neste servidor.**

> Nota honesta sobre a validação: um XML DRAFT (sem `<Signature>`)
> é reportado como `valido: false` pelo XSD, com o erro
> `Missing child element(s). Expected is ... Signature` — isso é o
> comportamento esperado antes da assinatura, não um defeito do XML
> gerado. Depois de assinar (ver abaixo), o mesmo XML valida.

## Ressalvas honestas

- **Emissão real exige o certificado A1 do usuário em `vault/`**,
  guiado pelo wizard `vault_setup.py` (ver `docs/VAULT-E-SEGREDOS.md`
  e `vault/README-VAULT.md`). Sem `vault.yaml` + `certificado.pfx` +
  senha, o servidor gera XML DRAFT e o status mostra o que falta —
  e nada é transmitido.
- **Sem `xmlsec1`, o XML sai DRAFT e não transmite.** A assinatura
  XMLDSig é feita por `sign_nfe.py` (via `xmlsec1`) ou pelas
  bibliotecas emissoras (sped-nfe / NFeWizard). O servidor localhost
  não assina.
- **Homologação é o padrão** (`tpAmb=2`, `ambiente: "homologacao"`).
  Nota em homologação não tem valor fiscal. Produção exige
  confirmação explícita **fora do servidor** — pelos scripts
  `send_nfe.py` / `send_nfse.py` no terminal, com vault completo e
  `FISCAL_ALLOW_TRANSMISSION=1`.
- **Transmissão real só pelos scripts `send_nfe.py` / `send_nfse.py`
  no terminal**, com vault completo + `FISCAL_ALLOW_TRANSMISSION=1`.
  O servidor localhost não tem endpoint de transmissão.
- **A3 sem suporte direto.** Certificado A3 (token/cartão) não é
  lido por este servidor nem pelos scripts locais — só A1 (`.pfx`).
- **Bind local apenas.** O servidor escuta só em `127.0.0.1`. Não
  há autenticação: qualquer processo na sua máquina pode chamar a
  API — não exponha a porta (não há opção para isso) nem rode o
  servidor numa máquina compartilhada sem entender esse risco.

## Ver também

- `docs/VAULT-E-SEGREDOS.md` — a fronteira de segredos e o wizard.
- `docs/EDITOR-XML.md` — o editor visual em detalhe.
- `docs/IMPLEMENTAR-EMISSOR.md` — esqueletos PHP/TS do emissor.
- `docs/VALIDACAO-XSD.md` — validação contra os XSDs do PL 010h.
- `docs/ADAPTADOR-HOMOLOGACAO.md` — emissão em homologação via adaptador.
