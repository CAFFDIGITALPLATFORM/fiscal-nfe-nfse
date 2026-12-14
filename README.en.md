# fiscal-nfe-nfse — NF-e / NFC-e / National NFS-e Endpoints

> **Language / Idioma:** this package is bilingual (PT/EN). You are reading the English version — [leia a versão em português](README.md). The Portuguese docs are in [`docs/`](docs/) and the Portuguese Skill in [`skills/nfe-nfse-emissao/SKILL.md`](skills/nfe-nfse-emissao/SKILL.md). In the CLI, use `fiscal-nfe-nfse --lang pt`; in the MCP, `FISCAL_LANG=pt`. The documentation site has a PT/EN selector.

Data package + **complete issuer** with tools, with **all official endpoints
for issuing NF-e (model 55), NFC-e (model 65) and National NFS-e**,
collected from the NF-e portal, `sped-nfe`, `NFeWizard` and
`nfse-emissor-go`, with the corrections made in the browser on 03/12/2026 and the
January/2027 Tax Reform timeline.

> **This package IS a complete issuer of NF-e / NFC-e / National NFS-e.**
> The MCP orchestrates issuing and the local scripts in `scripts/local/`
> (`layout_formulator`, `sign_nfe`, `send_nfe`, `send_nfse`, `eventos_nfe`,
> `validate_xsd`) generate the XML, sign it with your A1 certificate and
> transmit it via SEFAZ/SEFIN. You interact through the [localhost issuer](docs/en/EMISSOR-LOCALHOST.md)
> at http://127.0.0.1:8765 or by dropping the entry in `vault/entrada/`.
> Real issuing requires your A1 digital certificate in `vault/` (guided
> by the `vault_setup.py` wizard), always in **homologation first**
> (tpAmb=2).

> **Created by Leonardo Lima Borges — CAFF DIGITAL PLATFORM.**

## Two ways to use it: issuer or implementer

This system works in **two ways**, and you choose:

1. **As an issuer** — the package itself issues NF-e, NFC-e and National NFS-e for you: the MCP orchestrates issuing and the local scripts generate the XML, sign it with your A1 certificate and transmit it via SEFAZ/SEFIN (localhost issuer at http://127.0.0.1:8765 or `vault/entrada/`).
2. **As an implementer** — you build **your own issuer**, in your system, **in whatever programming language you want** (PHP, TypeScript, Go, Python, Java, C#...). In this mode, the MCP and the Skill are the implementation guide: official endpoints, layouts, schemas, validation rules and the integration step-by-step — **Python is not required**; the language is yours.

## Security: end-to-end encryption (mandatory)

The A1 certificate is the company's fiscal identity: whoever steals it issues in its name. So **if the private key/certificate (or its password) will stay on the server side, this system always requires end-to-end encryption**: encrypt **on the client**, with a key only the client knows; the server stores **only the ciphertext**; **decrypt always on the client side** — the server never sees the key in clear. Never store a certificate or password in clear in a database, nor encrypted with a key kept on the server itself (whoever breaks in takes the vault and the key together). That is how mass certificate theft is prevented when a system is breached. Full guide: [docs/en/SECURITY-ENCRYPTION.md](docs/en/SECURITY-ENCRYPTION.md). The MCP enforces the rule in its handshake instructions and in the `fiscal://seguranca-criptografia` resource.

## Support the project

This is a free, open-source project. If it helped you and you
can contribute to improvements, our Pix key is: **leo@venhapix.com** —
any amount is welcome and helps keep the project up to date.
Contributing is entirely optional.

- Documentation site: https://caffdigitalplatform.github.io/fiscal-nfe-nfse/
- Repository: https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse
- Install: `npm install -g fiscal-nfe-nfse`
- **License:** [MIT](LICENSE) — Copyright (c) 2026 CAFF DIGITAL (Leonardo Lima Borges). Free use, see the `LICENSE` file.

## Install via npm

> Package `fiscal-nfe-nfse` v1.5.4 — requires Node.js 18+ and Python 3.10+ (the MCP is Python stdlib).

```bash
npm install -g fiscal-nfe-nfse
fiscal-nfe-nfse --check     # lists the MCP's 25 tools
fiscal-nfe-nfse --simulate  # wizard simulation, 19 steps, no real A1
# or without installing: npx fiscal-nfe-nfse --check
```

MCP configuration (Claude Desktop): `command: fiscal-nfe-nfse`, no arguments. The npm package files are in `npm/` (`package.json`, `bin/fiscal-nfe-nfse.js`, `README.md`). To publish a new version on npm, after `npm login`: `cd npm && npm publish` (the `prepack` syncs `mcp/`, `scripts/`, `data/`, `docs/`, `editor/`, `site/`, `skills/` and the repo's `LICENSE` into the package).

## What's new in v1.5.4

- **NT 009 of the National NFS-e (layout v1.02) incorporated:** Sefin and ADN v2 endpoints (production since 08/12/2026, layout 1.02 only) in the catalog (`data/endpoints.json`), January/2027 schedule, Skill and monitor (new `sefin-v2-docs`/`adn-v2-docs` sources). Current endpoints remain in transition with layout 1.01 (NT004+NT007); adequacy recommended by 01/01/2027. Restricted-production v2 base URLs not confirmed (v2 docs blocked direct access on 14/12/2026) — recorded as unverified, no invented URL. Detected by the weekly surveillance of 14/12/2026.

## What's new in v1.5.3

- **NT 2026.002 v1.11 in monitoring:** the 14/12/2026 milestone in `data/endpoints.json` and `docs/en/JANEIRO-2027.md` now includes NT 2026.002 v1.11 and its three validation rules (I08-180/rejection 375, BA02-35 and VC02-40/rejection 679), which bar outbound NF-e from referencing NFC-e, CF-e-SAT or DANFE Simplificado Tipo 2, except complementary/return notes — the MCP now alerts about it.
- **Site:** the download (.zip) button was replaced by the `npm install -g fiscal-nfe-nfse` command.
- **CLI welcome screen:** on startup, `fiscal-nfe-nfse` shows a welcome screen with the two usage modes (issuer or implementer, in whatever language the user wants), project contribution info and credits — Leonardo Lima Borges, CAFF DIGITAL PLATFORM. READMEs, site and Skill spell out both modes.
- **End-to-end encryption (mandatory rule):** if the key/certificate will stay on the server, the MCP and the Skill require end-to-end encryption — encrypt on the client, the server stores only ciphertext, decrypt always on the client. Handshake instructions in the MCP, new `fiscal://seguranca-criptografia` resource and guide [docs/en/SECURITY-ENCRYPTION.md](docs/en/SECURITY-ENCRYPTION.md), to prevent certificate theft in system breaches.

## What's new in v1.5.0

- **Bilingual PT/EN package with language selection:** Portuguese stays the default; the English version is in `README.en.md`, `docs/en/` (14 docs), `skills/nfe-nfse-emissao/SKILL.en.md` and `editor/editor.en.html`. In the CLI, `fiscal-nfe-nfse --lang en`; in the MCP, `FISCAL_LANG=en`; the docs site has a PT/EN selector. SEFAZ field names, URLs, JSON keys and CLI flags never change language.
- **Localhost issuer mode:** `scripts/local/servidor_emissor.py` (Python stdlib only) serves the HTML interface at http://127.0.0.1:8765 — list/load layouts, receive file uploads into `vault/entrada/` and generate + validate the XML in homologation (DRAFT, dry-run, never transmits). See `docs/en/EMISSOR-LOCALHOST.md`.
- **Positioning corrected:** the package **is a full issuer** — the MCP orchestrates issuance and the local scripts generate, sign and transmit the note (older docs said it did not issue; see `docs/en/AUDIT.md`, §8). Real issuance still requires the user's A1 certificate in `vault/`, wizard-guided.

## Files

| File | What it is |
|---|---|
| `scripts/collect_endpoints.py` | Automated collector (Python stdlib). `--offline` generates everything from the embedded snapshot; `--online` re-downloads the sources; `--check` validates URLs; `--check-updates` compares the local PL with the portal |
| `data/endpoints.json` | Consolidated: NF-e 55, NFC-e 65, National NFS-e, auth, alerts, divergences, `janeiro_2027`, `cobertura_nacional` |
| `data/last_check.json` | State of the last `--check-updates` (date, PL seen, page hashes) |
| `docs/ENDPOINTS.md` | Complete tables by authorizer × environment × service |
| `docs/JANEIRO-2027.md` | IBS/CBS 2027 timeline (LC 214/2025, Acts 4 and 7/2026, NTs 2026.005–008) |
| `docs/UPDATES.md` | Latest update check |
| `data/other_dfe.json` | Other DF-e: CT-e, MDF-e, BP-e, NF3e, NFCom, DC-e, NFAg, NFGas, NF-e ABI, NFS-e Via, DeRE, DIR/Duimp (14 documents, 7 with verified endpoints) |
| `docs/en/EMISSOR-LOCALHOST.md` | Localhost issuer (server `scripts/local/servidor_emissor.py`, port 8765): HTML interface + `vault/entrada/` — the recommended way to issue |
| `docs/AUDIT.md` | Honest audit: what the package does and what it does NOT do (read before opening PL 010h) |
| `docs/OTHER-DFE.md` | Other DF-e: table, services verified on SVRS and what is still missing to integrate |
| `mcp/server.py` | MCP stdio server v1.5.4, spec **2025-11-25** (version negotiation, resources, prompts, `outputSchema`, annotations): 19 tools + 6 new (XSD validation + NF-e events) = **25 tools** — see "MCP Server" |
| `scripts/local/validate_xsd.py` | XML validation against the official PL_010h v1.03 XSDs (lxml) + structural check; says the origin of each XSD (official from the ZIP or mirror) |
| `scripts/local/simular_wizard.py` | **End-to-end wizard simulation, no real A1**: staging + simulated vault (test cert.), complete wizard, transmission mock (cStat 100 SIMULATED) and the MCP's 25 tools via stdio — see `docs/SIMULACAO.md` (19/19 PASS on 03/12/2026) |
| `scripts/local/eventos_nfe.py` | NF-e events: cancellation (110111), CC-e (110110) and inutilização (own service); validates XSD, signs with xmlsec1, transmits in homologation by default |
| `data/schemas/PL_010h_v1.03/` | 31 XSDs: 9 official from the ZIP sent by Leonardo + 22 from a verified mirror, with `MANIFEST.json` (sha256 + origin per file) |
| `docs/VALIDACAO-XSD.md` | Official XSD validation: origins, output, example XML result, layout pitfalls |
| `docs/EVENTOS-NFE.md` | NF-e events: rules, deadlines, limits, local and MCP use |
| `scripts/local/adapter_homologacao.py` | Homologation-only NF-e adapter (tpAmb=2; production blocked). Generates layout XML, signs and transmits in homologation |
| `scripts/local/layout_formulator.py` | Company layout formulator: validates layout + input, generates NF-e XML per the official PL_010h layout (cNF, cEAN, gIBSCBS, full ICMSTot) and already validates against the XSD; generates `docs/IMPLEMENTAR-EMISSOR.md` |
| `scripts/local/editor_layout.py` | Local editor operations: list/load/save layouts, validate XML in `vault/saida/` |
| `vault/layouts/empresa-padrao.json` | Default company layout (template, 999... placeholders) + `vault/layouts/README-LAYOUTS.md` |
| `editor/editor.html` | Visual XML editor: Form / Tree / Code / **XSD Validation**, validates PL 010h, exports XML and JSON input — served by the localhost issuer (http://127.0.0.1:8765) or as a local file |
| `site/index.html` | Documentation site (GitHub Pages, static, no dependencies): step-by-step, docs, installation and donation — see `docs/SITE.md` |
| `docs/SITE.md` | How the documentation site works and how to update it |
| `docs/ADAPTADOR-HOMOLOGACAO.md` | Homologation adapter: flow, production block, limits |
| `docs/EDITOR-XML.md` | Visual XML editor: tabs, use, editor MCP tools |
| `docs/IMPLEMENTAR-EMISSOR.md` | PHP (sped-nfe) and TS (NFeWizard) skeletons for implementing an issuer with the layout |
| `../custom-skills/nfe-nfse-emissao/SKILL.md` | Complete skill (when to use, PHP/TS/Go examples, alerts) |

## Counts (see `data/endpoints.json → cobertura_nacional`)

- **NF-e model 55:** 15 authorizers in `wsnfe` (AM, BA, GO, MG, MS, MT, PE,
  PR, RS, SP, SVAN, SVRS, SVC-AN, SVC-RS, AN) + SVC-AN/SVC-RS aliases →
  **224 URL entries** (production + homologation), 113 in production only.
  The `webservices.aspx` portal lists **96 rows in production** — the difference
  comes from the aliases, the AN's extra services and the two environments in `wsnfe`.
- **NFC-e model 65:** 28 keys (26 UFs + SVRS + aliases) → **170 entries**.
- **Unique URLs (55 + 65): 323.**
- **National NFS-e (REST): 13 endpoints** — 8 SEFIN + 2 ADN + 3 parametrization.
- **Coverage:** all 15 authorizers × production/homologation; SVRS portal
  with 160 rows (12 authorizers × 2 environments).

Exceptions already marked: ConsultaCadastro missing in AM, MG and SVAN (both
environments) and in RS/SVRS-homologation; Inutilização missing in SVC-RS;
SVAN/SVC-AN with 6 services, SVC-RS with 5, AN with 2 in the portal list.

## How to run

```bash
# 1. Generate everything from the embedded snapshot (zero network, zero research tokens)
python3 scripts/collect_endpoints.py --offline

# 2. Re-download the official sources and regenerate
python3 scripts/collect_endpoints.py --online

# 3. Validate URLs (HEAD, without transmitting a note)
python3 scripts/collect_endpoints.py --check

# 4. Check whether there is a newer PL/NT/URL than the local one (PL_010h v1.03)
python3 scripts/collect_endpoints.py --check-updates
```

Validate the code:

```bash
python3 -m py_compile scripts/collect_endpoints.py mcp/server.py
```

## MCP Server

```bash
python3 mcp/server.py   # JSON-RPC 2.0 over stdio
```

Example:

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"resolve_endpoint","arguments":{"uf":"SP","ambiente":"producao","servico":"NFeAutorizacao","modelo":"55"}}}' | python3 mcp/server.py
echo '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"check_updates","arguments":{"live":false}}}' | python3 mcp/server.py
```

Tools (25): `list_endpoints`, `resolve_endpoint`, `nfe_servicos`,
`nfse_endpoints`, `emitir_checklist`, `check_updates`, `list_other_dfe`,
`emitir_nfe_local`, `emitir_nfse_local`, `consultar_nota_local`,
`gestor_resumo`, `auditar_local` (v1.2.0) +
`editor_listar_layouts`, `editor_carregar_layout`,
`editor_salvar_layout`, `editor_gerar_xml`, `editor_validar_xml`,
`adaptador_homologacao_status`, `adaptador_homologacao_emitir` (v1.3.0) +
`validar_xml_xsd`, `evento_gerar_xml`, `evento_cancelar_nfe`,
`evento_cce_nfe`, `evento_inutilizar_nfe`, `evento_codigo_exemplo` (v1.4.0).
The MCP orchestrates local issuing: the issuing tools call the scripts
in `scripts/local/`, which generate the XML, sign it with the A1 from
`vault/` and transmit it via SEFAZ/SEFIN — the adapter only issues
in homologation (production blocked in it by design). The server never asks for a certificate.

**MCP standard (audit 03/12/2026):** server v1.5.4 on spec
**2025-11-25** — `initialize` negotiates the version (accepts 2024-11-05,
2025-03-26, 2025-06-18 and 2025-11-25; an unknown version falls back to
2025-11-25), capabilities `tools` + `resources` + `prompts`, resources
`fiscal://endpoints.json` and `fiscal://other-dfe.json`, prompt
`emitir_checklist`, `outputSchema` (response in `structuredContent`)
and `readOnlyHint` annotations on all tools. `notifications/cancelled`
and `ping` handled. Transport **stdio** (valid for a local server).
**Streamable HTTP is the current remote transport and is not
implemented** — it would only be needed if the MCP were exposed on the network,
in which case OAuth 2.1 would also be required. The 2026-07-28 revision
(stateless, emerging) was not adopted without testing.

## Homologation adapter + layout + XML editor (v1.3.0)

See `docs/ADAPTADOR-HOMOLOGACAO.md` and `docs/EDITOR-XML.md`.

```bash
# 1. Create the company layout (copy the template, edit locally)
cp vault/layouts/empresa-padrao.json vault/layouts/minha-empresa.json

# 2. Generate the XML (DRAFT) with the layout
python3 scripts/local/layout_formulator.py --layout minha-empresa.json \
    --entrada exemplo-nfe-layout-001.json

# 3. Adapter readiness (homologation only, tpAmb=2)
python3 scripts/local/adapter_homologacao.py --status --json

# 4. Issue in homologation (production is REFUSED by the adapter)
python3 scripts/local/adapter_homologacao.py --emitir \
    --entrada exemplo-nfe-layout-001.json --layout minha-empresa.json
```

Or open `editor/editor.html` in the browser (local file, no network):
Form → Tree → Code → **XSD Validation**, validates PL 010h,
exports XML and JSON input to `vault/entrada/`.

Limits: the generated XML follows the official PL 010h layout and is validated
against the XSD by the formulator — but it comes out DRAFT (without `<Signature>`) and
is never transmitted unsigned; homologation has no fiscal value.

## Official XSD validation + NF-e events (v1.4.0)

See `docs/VALIDACAO-XSD.md` and `docs/EVENTOS-NFE.md`.

```bash
# Validate the example XML against the official PL_010h XSD
python3 scripts/local/validate_xsd.py --xml 1-layout.xml --json
# Result on 03/12/2026: only 1 error — missing <Signature> (DRAFT).
# The XML conforms to the official layout; sign before transmitting.

# Generate an event (only generates + validates, does not transmit)
python3 scripts/local/eventos_nfe.py --gerar --tipo cancelar \
  --chave <44 digitos> --nprot <protocolo> \
  --justificativa "Cancelamento por erro de digitacao no valor" --json

# Transmit in homologation (production requires --producao-confirmada in the terminal)
python3 scripts/local/eventos_nfe.py --transmitir --tipo cce \
  --chave <44 digitos> --correcao "Correcao do endereco do destinatario." --json
```

XSDs: 9 official from the PL 010h ZIP sent by Leonardo (leiauteNFe,
events 110001/110300/412140) + 22 from a verified mirror
(`data/schemas/PL_010h_v1.03/MANIFEST.json` says the origin of each one).
Events: cancellation 110111 (xJust 15–255, nProt, 24h), CC-e 110110
(xCorrecao 15–1000, max. 20/NF-e), inutilização via its own service
`NFeInutilizacao`. Production via MCP requires explicit confirmation
(`FISCAL_ALLOW_TRANSMISSION=1` + `ambiente=producao` +
`--producao-confirmada`); without it, it is blocked.

## Wizard simulation — 100% without the real A1 (see `docs/SIMULACAO.md`)

The A1 belongs to the user, placed following the Skill's wizard. The simulation
proves that, after the A1, nothing breaks:

```bash
python3 scripts/local/simular_wizard.py --modo all
# Result on 03/12/2026: 19/19 PASS — APPROVED
```

It copies the package to `simulacao/staging/`, creates a SIMULATED vault
with a fake TEST certificate (openssl, CN=SIMULACAO-TESTE, CNPJ
999...), walks through the wizard (vault_setup, layout, generate XML, validate
official XSD, 3 events, homologation adapter, editor, endpoints),
simulates transmission with a mock (cStat 100 SIMULATED, no real SEFAZ) and
exercises the MCP's 25 tools via stdio — without touching the real `vault/`.
**The only step that depends on the real A1 is actually signing/transmitting.**

## Limitations — read before promising issuance (audit, `docs/AUDIT.md`)

- **This package issues NF-e / NFC-e / National NFS-e.** The MCP orchestrates
  and the local scripts sign (with your A1) and transmit via
  SEFAZ/SEFIN — through the localhost issuer (http://127.0.0.1:8765, see
  `docs/en/EMISSOR-LOCALHOST.md`) or via `vault/entrada/`. Homologation
  (tpAmb=2) is the default; production requires explicit confirmation
  (`FISCAL_ALLOW_TRANSMISSION=1` + `ambiente=producao` +
  `--producao-confirmada`). The v1.3.0 adapter, by design, only issues
  in homologation.
- **Without `xmlsec1`, nothing is signed or transmitted.** `xmlsec1` is not installed:
  without it, the XML comes out DRAFT (without `<Signature>`) and is not
  transmitted. With `xmlsec1` + A1 in the vault, `sign_nfe.py` signs and
  `send_nfe.py` / `send_nfse.py` transmit. The package does not generate
  DANFE/DANFSe. Official XSD validation (v1.4.0) already works:
  `validate_xsd.py` / `validar_xml_xsd` tool.
- **A3 is not supported directly** by the libs (A1 only); A3 requires
  the token's middleware.
- **NFS-e only in the National Issuer.** A municipality with its own system that has
  not joined is not covered; Lucro Presumido/Real follow the city hall.
- **Other DF-e:** only CT-e, CT-e OS, GTV-e, MDF-e, BP-e, NF3e and NFCom
  have verified endpoints; DC-e, NFAg, NFGas and NF-e ABI only have the
  portal mapped; NFS-e Via, DeRE and DIR/Duimp have no verified
  endpoint (see `docs/OTHER-DFE.md`).
- **Can any agent create endpoints/integration with this
  MCP?** In part: any MCP client lists and resolves endpoints and
  receives the checklist. But complete integration still requires
  certificate, XMLDSig signing, building the XML per PL,
  homologation, rejection handling, contingency, DANFE and tax
  rules (CST, cClassTrib, NBS, IBS/CBS). The MCP delivers
  addressing and orchestrates local issuing — it is not just a catalogue.

## Entrepreneur flow — from zero to the first note

1. **Active CNPJ + Inscrição Estadual** (NF-e) or municipal registration (NFS-e).
2. **Registration with the SEFAZ** of the UF (or with the National Issuer, for Simples/MEI NFS-e).
3. **ICP-Brasil A1 digital certificate** (e-CNPJ). A3 only with middleware.
4. **NFC-e:** register CSC (security code) and `idCSC` with the SEFAZ.
5. **Homologation first (tpAmb=2):** issue in homologation, check the response, only then go to production.
6. **Issue** through the localhost issuer (http://127.0.0.1:8765), the
   local scripts (`sign_nfe.py` + `send_nfe.py` / `send_nfse.py`) or
   the MCP tool — or, if you prefer, with the chosen library (PHP
   sped-nfe, TS NFeWizard, Go nfse CLI); the library step-by-step is in
   `docs/IMPLEMENTAR-EMISSOR.md`.
7. **Store** the authorized XML + protocol + locally generated DANFE/DANFSe.
8. **Events afterwards:** cancellation (110111 NF-e / 101101 NFS-e), CC-e (110110), recipient manifestation, inutilização (where it exists).
9. **January/2027:** check `docs/JANEIRO-2027.md` and run `check_updates` before issuing with a new layout.

## Other DF-e (summary — details in `docs/OTHER-DFE.md`)

CT-e 57, CT-e OS 67, GTV-e 64, MDF-e 58, BP-e 63, NF3e 66 and NFCom 62
with endpoints verified on the SVRS portal (`list_other_dfe` tool).
DC-e 99, NFAg 75, NFGas 76 and NF-e ABI 77: known portal, endpoints
not verified. NFS-e Via, DeRE and DIR/Duimp: no verified endpoint
(DeRE and DIR/Duimp are not SEFAZ webservices).

### Install the MCP in your client (generic example, Claude Desktop / MCP)

```json
{
  "mcpServers": {
    "fiscal-nfe-nfse": {
      "command": "python3",
      "args": ["/home/hatch/workspace/fiscal-nfe-nfse/mcp/server.py"]
    }
  }
}
```

Adjust the path if the package is elsewhere. The Skill goes in
`~/workspace/custom-skills/nfe-nfse-emissao/SKILL.md`.

## Watching for updates — hash monitoring (P1, 03/12/2026)

`scripts/local/monitorar.py` downloads 29 official sources (NF-e portal,
SVRS NF-e/CT-e/MDF-e/BP-e/NFCom/NF3e/NFAg/NFGas, SEFIN/ADN, gov.br
NFS-e, RTC timeline), computes the SHA-256 of the stable content (visible
text + service links — without server noise, e.g. the
rotating `<!-- SRVPRO... -->` on SVRS), compares with
`data/snapshots.json` and records changes in `data/changes.json`
(previous/new hash, date, source). A source that fails does not generate a false
change or erase the last valid snapshot. One retry after 5s
on 503/429 and a 1s pause between sources avoid the SVRS rate limit.

The Fazenda portal **blocks direct HTTP** (the schemas page closes the
connection for non-browser clients — verified on 03/12/2026).
So the check may return `UNKNOWN` even with SVRS responding
(first round: 19/29 OK, 0 content changes, 19 baselines).
In that case, check the schemas page in the browser and run the check again.

To watch weekly, run (manually or in your scheduler):

```bash
# Every Monday, for example (example crontab — NOT installed by this package):
# 0 9 * * 1 cd /home/hatch/workspace/fiscal-nfe-nfse && python3 scripts/local/monitorar.py >> docs/UPDATES.log 2>&1
python3 scripts/local/monitorar.py
# or the old path (delegates to the monitor):
python3 scripts/collect_endpoints.py --check-updates
```

What the check does:

- downloads the 29 sources and computes the SHA-256 of each one's stable content;
- compares with `data/snapshots.json`; a change becomes an entry in
  `data/changes.json` (up to 1000);
- looks for new PLs (`010i+`, `011a–011k`) and NTs on the schemas page;
- compares with the local PL (**010h v1.03, 13/11/2026**);
- returns `OK`, `WARNING` (there is a new PL/NT/content — update the package
  before issuing with a new layout) or `UNKNOWN` (some source
  unreachable — incomplete check, nothing confirmed);
- writes `data/snapshots.json`, `data/changes.json`,
  `data/last_check.json` (date, PL seen, sources, changes) and
  `docs/UPDATES.md`.

The MCP warns the same way: `check_updates` tool
(`live: true` runs the monitor; `live: false` reads the last recorded check
+ the latest changes from `data/changes.json`).

## Transmission gate (P3)

No real transmission happens without `FISCAL_ALLOW_TRANSMISSION=1`
on the local terminal (default: off), and only to allowlist URLs —
by default only homologation (168 catalogue URLs + restricted-production SEFIN/ADN); production also requires `--producao-confirmada` on the
local terminal. File paths coming from outside pass through
`safe_rel()` (`scripts/local/_seguranca.py`): absolute, `..` and
symlinks outside the vault are refused. See `docs/VAULT-E-SEGREDOS.md`.

## January/2027 — summary (details in `docs/JANEIRO-2027.md`)

- **01/01/2027:** CBS starts being actually charged; PIS/Cofins end
  (Lucro Presumido/Real and Standard Regime). IBS stays at 0.1% in 2027–2028.
  Simples NFS-e with IBS/CBS; intangible goods, condominiums and leases.
- **01/03/2027:** Simples NF-e/NFC-e on sales of goods with IBS/CBS;
  NFS-e from digital platforms, software, streaming and municipal collective
  transport; NF-e ABI and BP-e (metro/air).
- **02/02/2027:** Selective Tax begins (only some products).
- **PL 010h NTs (production 14/12/2026, except 2026.007 on 16/11/2026):**
  2026.005 Simples, 2026.006 Split Payment, 2026.007 NF-e without IE via SVRS,
  2026.008 net value.
- **CBS 2027: `a_confirmar`** — to be set by the Senate by 15/12/2026.
  Do not hard-code any value until then.

## Sources (verbatim URLs in `data/endpoints.json → fontes`)

NF-e Portal (`webservices.aspx`, Manuals and Schemas lists),
`raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/`,
`dfe-portal.svrs.rs.gov.br/Nfe/Servicos`,
`portal.fazenda.sp.gov.br/servicos/nfe/Paginas/URL-WEBSERVICES.aspx`,
`github.com/nfewizard-org/nfewizard-io`,
`github.com/edusouza/nfse-emissor-go`, `gov.br/nfse` portal,
SEFIN/ADN Swaggers.

## Pending items

- Content of Package 010h v1.03 (XSD schemas in .zip): the browser
  confirmed existence and link, but the content was not inspected.
  Download `https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo=`
  and validate the XSDs before issuing in production with a new layout.
- Event codes 110300 (NT 2026.006) and 412140 (NT 2026.005): as per the
  requirement received; confirm in the official text of each NT.
- CLI commands of `nfse-emissor-go`: to be confirmed in the repository.

## Secrets boundary — v1.4.0 (see docs/VAULT-E-SEGREDOS.md)

The AI / MCP **NEVER** read `vault/`, `.pfx`, password, CSC token or signed
XML. Only the scripts in `scripts/local/` read the vault, on your machine.

```bash
python3 scripts/local/vault_setup.py            # creates vault/ 700 + vault.yaml
python3 scripts/local/sign_nfe.py --entrada exemplo-nfe-001.json
python3 scripts/local/send_nfe.py --xml 1-assinado.xml --entrada exemplo-nfe-001.json --dry-run
python3 scripts/local/gestor.py --json
python3 scripts/local/auditar.py --json
```

MCP v1.5.4 (spec 2025-11-25): 12 tools (read-only + local issuing) + 7 new
— `editor_listar_layouts`, `editor_carregar_layout`,
`editor_salvar_layout`, `editor_gerar_xml`, `editor_validar_xml`,
`adaptador_homologacao_status`, `adaptador_homologacao_emitir` + 6 new
— `validar_xml_xsd`, `evento_gerar_xml`, `evento_cancelar_nfe`,
`evento_cce_nfe`, `evento_inutilizar_nfe`, `evento_codigo_exemplo`.
An argument with a password/token/pfx is refused, without logging the value.
Without a complete vault, the issuing tools return `vault incompleto`.
Production is blocked by design in the homologation adapter; in the
event tools and the send scripts it requires explicit confirmation
(`FISCAL_ALLOW_TRANSMISSION=1` + `ambiente=producao` +
`--producao-confirmada`).
