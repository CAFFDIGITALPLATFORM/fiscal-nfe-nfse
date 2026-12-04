# Vault and secrets — the boundary between the AI and your data

## Golden rule (inviolable)

The AI / MCP **NEVER** reads, receives, logs or returns:

- a `.pfx` / `.p12` file and its contents
- the certificate password, CSC password/token
- full CNPJ/CPF/IE in logs
- the private key
- signed XML with sensitive data
- the contents of the `vault/` folder

The MCP only receives **non-sensitive** identifiers: UF, environment,
model, note number, access key already public after authorization,
event type. If an argument contains a password, `.pfx`, token or
sensitive field, the MCP **refuses with a clear error, without logging the value**.

## Architecture — who sees what

| Layer | Sees secrets? | What it does |
|---|---|---|
| AI / chat | **Never** | Guides, resolves endpoints, explains the flow. |
| MCP (`mcp/server.py` v1.4.0) | **Never** | Orchestrates: validates args, refuses secrets, calls local scripts via subprocess, returns only the redacted JSON. |
| Local scripts (`scripts/local/`) | **Yes, only they** | Read `vault/` on your machine, outside the AI's context. They sign, transmit with mTLS, manage and audit. They now include `adapter_homologacao.py` (homologation only), `layout_formulator.py`, `editor_layout.py`, `validate_xsd.py` and `eventos_nfe.py`. |
| Vault (`vault/`, permission 700) | It is the safe | Only the user puts files here, manually, outside the chat. It now includes `vault/layouts/` (company layout, no secrets). |

## The 3 modes

### (a) Implement a complete issuing system

Use the local scripts as a base + a library (sped-nfe PHP,
NFeWizard TS or nfse CLI Go). The flow:

1. `python3 scripts/local/vault_setup.py` — creates the vault, checks 700.
2. Copy `certificado.pfx` to `vault/` and fill in `vault.yaml`
   (copied from `vault.yaml.EXAMPLE`) in the local editor.
3. Create `vault/entrada/<nota>.json` with product/value/CFOP.
4. `python3 scripts/local/sign_nfe.py --entrada <nota>.json`
   — generates XML; if `xmlsec1` exists, it signs; otherwise, DRAFT.
5. Sign with sped-nfe / NFeWizard (they read the local `.pfx`)
   and transmit with `send_nfe.py --xml <assinado> --entrada <nota>.json`.
6. `gestor.py` and `auditar.py` to manage and audit the local collection.

### (b) Use as issuer / manager / auditor via MCP

The MCP orchestrates, the local script executes. New tools (v1.2.0):

| Tool | What it does | Annotation |
|---|---|---|
| `emitir_nfe_local` | Signs + transmits NF-e/NFC-e via local script | `readOnlyHint: false` |
| `emitir_nfse_local` | Issues NFS-e via local script (DPS) | `readOnlyHint: false` |
| `consultar_nota_local` | Queries the local collection by key (44/50 digits) | read-only |
| `gestor_resumo` | Redacted summary: number, date, key `***1234`, value, status | read-only |
| `auditar_local` | Local audit: signature, protocol, PL 010h, IBS/CBS | read-only |

Without a complete vault, all of them return the honest error
`vault incompleto` — transmitting nothing, leaking nothing.

### (c) Audit without secrets

`auditar.py` / `auditar_local` tool: checks signature, protocol,
PL 010h and January/2027 IBS/CBS fields and generates
`vault/saida/auditoria-YYYY-MM-DD.md` with counts and errors.
No sensitive data is copied into the report.

### (d) Homologation issuer with company layout (v1.3.0)

The adapter (`adapter_homologacao.py` / tools
`adaptador_homologacao_status` and `adaptador_homologacao_emitir`)
forces tpAmb=2 and **blocks production**. The company layout
(`vault/layouts/`, `layout_formulator.py`) customizes the note without
touching any fiscal tag; the visual XML editor (`editor/editor.html`)
edits the XML in 4 tabs (Form / Tree / Code / XSD Validation).
The MCP only receives layout/input names — never a password, `.pfx`,
CSC token or real CNPJ/CPF (only the `999...` placeholder in the layout via
MCP; the real CNPJ goes in the local editor).
See `docs/ADAPTADOR-HOMOLOGACAO.md` and `docs/EDITOR-XML.md`.

### (e) Official XSD validation + NF-e events (v1.4.0)

- `validate_xsd.py` / `validar_xml_xsd` tool: validates XML from
  `vault/saida/` or `vault/entrada/` against the PL 010h XSDs
  (9 official from the ZIP sent by Leonardo + 22 from a verified
  mirror). The MCP receives only the **file name** — never the XML.
  The output is redacted JSON (key only masked, `***0104`).
- `eventos_nfe.py` / tools `evento_gerar_xml`, `evento_cancelar_nfe`,
  `evento_cce_nfe`, `evento_inutilizar_nfe`, `evento_codigo_exemplo`:
  the MCP receives only the key (44 digits), nProt, justification/correction,
  series/range — never a password, `.pfx` or token. The local script reads
  CNPJ/UF from `vault.yaml`, validates the XML against the XSD, signs with
  `xmlsec1` (without it, DRAFT and **does not transmit**) and transmits in
  homologation by default. **Production via MCP is blocked by design:**
  it requires `--producao-confirmada` on the local terminal, with the vault in
  production. See `docs/VALIDACAO-XSD.md` and `docs/EVENTOS-NFE.md`.

### (f) Transmission gate + allowlist + safe_rel (P3, 03/12/2026)

`scripts/local/_seguranca.py` hardens the boundary without changing what the
AI can see (it still sees nothing):

- **`FISCAL_ALLOW_TRANSMISSION=1` is required for any
  real transmission** (NF-e via `send_nfe.py`, events via
  `eventos_nfe.py`, adapter via `send_nfe.py`). Default: off.
  Without the variable, the script refuses **before any network**, with
  a clear error. To transmit in homologation, export the variable on the
  local terminal before running the script.
- **Allowlist:** only URLs from our catalogue are allowed — by default only
  homologation (168 NF-e/NFC-e URLs + restricted-production SEFIN/ADN).
  Production only enters with `--producao-confirmada` on the local terminal
  (the MCP never passes that flag); without it, the production allowlist is
  empty. A URL outside the allowlist is refused before the network.
- **`safe_rel()`:** paths coming from outside (XML name, layout,
  input) must be relative, without `..`, without `\`, without NUL and without
  a symlink escaping `vault/` (only `entrada/`, `saida/`, `notas/`,
  `layouts/`). What the external package did wrong and was NOT
  copied: generic submission of raw XML to any approved HTTPS,
  without checking environment/document, and `ok=True` just for HTTP 200 — here
  each transmission goes to the right service and the result reads `cStat`/
  `nProt` from the SOAP response.

## User step-by-step — putting the certificate in the vault

```bash
# 1. Prepare (shows no secret at all)
python3 scripts/local/vault_setup.py

# 2. Copy the certificate (in the terminal / file manager)
cp ~/Downloads/certificado.pfx vault/certificado.pfx

# 3. Create and fill in vault.yaml IN THE LOCAL EDITOR (never in chat)
cp vault/vault.yaml.EXAMPLE vault/vault.yaml
# edit: uf, cnpj, certificado_senha, csc_id, csc_token

# 4. Verify (only masked holder and validity)
python3 scripts/local/vault_setup.py --json
```

## What the AI can and CANNOT see

| Can see | CANNOT see |
|---|---|
| UF, environment, model, note number | Certificate password |
| Resolved endpoint / WSDL | `.pfx` / `.p12` file |
| Masked key (`***1234`) | Full CNPJ/CPF/IE in logs |
| Status, protocol, counts | CSC token, private key |
| Redacted error (`vault incompleto`) | Signed XML, vault contents |

## If something asks for a password in chat

Refuse. The password only exists in `vault/vault.yaml`, read by the local
scripts. If a tool returns a sensitive-argument error, the boundary is
working — fix the argument (remove the password) and call again.
