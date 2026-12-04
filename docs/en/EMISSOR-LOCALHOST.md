# Localhost issuer — NF-e / NFS-e (homologation)

`scripts/local/servidor_emissor.py` — a local server that serves the
visual editor (`editor/editor.html`) and a minimal API to generate NF-e
XML in homologation from the files in `vault/entrada/` and the layouts
in `vault/layouts/`. It binds **only to `127.0.0.1`** — never expose
this port outside the machine. Stdlib only, no new dependencies.

## The full flow

```
MCP orchestrates (fiscal-nfe-nfse, 25 tools)
        │  passes only file names — never secrets
        ▼
local scripts (outside the AI's context) — generate, sign, transmit
        │  layout_formulator.py, validate_xsd.py, sign_nfe.py,
        │  adapter_homologacao.py, send_nfe.py / send_nfse.py
        ▼
user interacts via localhost (this server)
        │  or drops files into vault/entrada/
        ▼
vault/saida/<numero>-layout.xml  (DRAFT → signed → transmitted)
```

- **MCP orchestrates:** the MCP resolves endpoints, documents the
  flow and calls the local scripts. It never sees passwords, `.pfx`,
  CSC token or the contents of `vault/`.
- **Local scripts generate/sign/transmit:** only the scripts in
  `scripts/local/` read `vault/`. They generate the XML, validate it
  against the official PL 010h XSD, sign it (XMLDSig) and transmit it
  to SEFAZ.
- **User interacts via localhost or drops files into
  `vault/entrada/`:** open `http://127.0.0.1:8765` in the browser to
  use the visual editor, or copy a JSON input to `vault/entrada/`
  and generate the XML via `POST /api/gerar`.

## How to start and stop

```bash
python3 scripts/local/servidor_emissor.py [--porta 8765]
# open http://127.0.0.1:8765
# stop with Ctrl+C
```

- Default port **8765**; change it with `--porta` or with the
  `FISCAL_PORTA` variable.
- Message language: `FISCAL_LANG=pt|en` (default `pt`). With
  `FISCAL_LANG=en`, the root `/` serves `editor/editor.en.html`.

## Endpoints

All responses are JSON (except the HTML page), with a generic error
and no sensitive detail. The access log records method, route and
status — never request bodies.

### GET / — visual editor

Serves `editor/editor.html` (or `editor.en.html` when
`FISCAL_LANG=en`).

```bash
curl -i http://127.0.0.1:8765/
# HTTP/1.1 200 OK — the editor page
```

`GET /editor.html` and `GET /editor.en.html` also serve the editor in
the corresponding language.

### GET /api/status — server and vault status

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

The vault is shown **only masked**: `vault_status()` returns
presence and counts, never values — a CNPJ shows as `***91`, and the
`faltando` list contains only names. The entradas/saidas/layouts
lists contain **file names only**, never content.

### GET /api/layouts — list layouts

```bash
curl http://127.0.0.1:8765/api/layouts
# {"status": "ok", "layouts": ["empresa-padrao.json"]}
```

### GET /api/layouts/<nome> — view one layout

```bash
curl http://127.0.0.1:8765/api/layouts/empresa-padrao.json
# {"status": "ok", "layout": "empresa-padrao.json", "conteudo": {...}}
```

The name is validated with `safe_layout_name` (basename `.json` only,
inside `vault/layouts/`) — path traversal is rejected with a generic
error. Layouts with a sensitive key or a forbidden custom field are
rejected by `validate_layout`.

### GET /api/entradas — list inputs

```bash
curl http://127.0.0.1:8765/api/entradas
# {"status": "ok", "entradas": ["exemplo-nfe-001.json", "exemplo-nfe-layout-001.json", "exemplo-nfse-001.json"]}
```

Names only — never content.

### POST /api/upload — send an input (.json/.xml)

Two ways. Multipart (field `arquivo`):

```bash
curl -F "arquivo=@nota.json" http://127.0.0.1:8765/api/upload
```

Or JSON with the content as text:

```bash
curl -X POST -H 'Content-Type: application/json' \
  -d '{"nome": "nota.json", "conteudo": "{...}"}' \
  http://127.0.0.1:8765/api/upload
```

Response (only the saved name and size):

```json
{"status": "ok", "arquivo": "nota.json", "tamanho_bytes": 271, "destino": "vault/entrada/", "aviso": "Arquivo recebido em homologacao. Nada foi transmitido."}
```

Rules: only `.json` or `.xml`, at most **2 MB**, name validated
against path traversal (`safe_rel` plus a basename check). `.pfx`,
`.p12`, `.yaml` and `.yml` are **never** accepted.

### POST /api/gerar — generate DRAFT XML + validate XSD

```bash
curl -X POST -H 'Content-Type: application/json' \
  -d '{"entrada": "exemplo-nfe-layout-001.json", "layout": "empresa-padrao.json"}' \
  http://127.0.0.1:8765/api/gerar
```

The endpoint loads the input with `load_entrada`, the layout with
`load_layout`, generates the XML with `build_xml`, writes it to
`vault/saida/<numero>-layout.xml` and runs `validate_xsd.py --json`
via subprocess. Response (a summary — never the XML or secrets):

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

**DRY-RUN BY DEFAULT:** this endpoint never transmits and never signs
with a real certificate. If the XML comes out DRAFT, the response says
so clearly (`modo: "DRAFT"`, `assinado: false`,
`transmitido: false`). **There is no production flag in this server.**

> Honest note about validation: a DRAFT XML (without `<Signature>`)
> is reported as `valido: false` by the XSD, with the error
> `Missing child element(s). Expected is ... Signature` — that is the
> expected behavior before signing, not a defect in the generated XML.
> After signing (see below), the same XML validates.

## Honest caveats

- **Real issuance requires the user's A1 certificate in `vault/`**,
  guided by the `vault_setup.py` wizard (see
  `docs/VAULT-E-SEGREDOS.md` and `vault/README-VAULT.md`). Without
  `vault.yaml` + `certificado.pfx` + password, the server generates
  DRAFT XML and the status shows what is missing — and nothing is
  transmitted.
- **Without `xmlsec1`, the XML comes out DRAFT and does not
  transmit.** XMLDSig signing is done by `sign_nfe.py` (via
  `xmlsec1`) or by the issuer libraries (sped-nfe / NFeWizard). The
  localhost server does not sign.
- **Homologation is the default** (`tpAmb=2`,
  `ambiente: "homologacao"`). A homologation note has no fiscal
  value. Production requires explicit confirmation **outside the
  server** — via the `send_nfe.py` / `send_nfse.py` scripts in the
  terminal, with a complete vault and `FISCAL_ALLOW_TRANSMISSION=1`.
- **Real transmission only via the `send_nfe.py` / `send_nfse.py`
  scripts in the terminal**, with a complete vault +
  `FISCAL_ALLOW_TRANSMISSION=1`. The localhost server has no
  transmission endpoint.
- **No direct A3 support.** A3 certificates (token/card) are not read
  by this server or by the local scripts — only A1 (`.pfx`).
- **Local bind only.** The server listens only on `127.0.0.1`. There
  is no authentication: any process on your machine can call the API
  — do not expose the port (there is no option for that) and do not
  run the server on a shared machine without understanding that risk.

## See also

- `docs/VAULT-E-SEGREDOS.md` — the secrets boundary and the wizard.
- `docs/EDITOR-XML.md` — the visual editor in detail.
- `docs/IMPLEMENTAR-EMISSOR.md` — PHP/TS issuer skeletons.
- `docs/VALIDACAO-XSD.md` — validation against the PL 010h XSDs.
- `docs/ADAPTADOR-HOMOLOGACAO.md` — homologation issuance via the adapter.
