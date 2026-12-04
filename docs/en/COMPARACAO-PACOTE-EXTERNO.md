# Comparison — our fiscal package × the package sent by Leonardo

**Date:** 2026-12-03. **Method:** full reading of both sides, counts via grep/Python, without changing anything, without transmitting anything, without reading the real `vault/`.

## 0. Prior structural finding — "his package" is TWO inconsistent snapshots

The ZIP sent contains two different versions of the same project, and the loose files at the root are a third mixture:

| Layer | Version | Date (verification) | MCP tools | Sources | Scraped rows |
|---|---|---|---|---|---|
| **External** (loose files in `/tmp/compare_zip/`) | newer code, older data | 2026-12-03 18:10–18:11Z | **22** | 16 | 339 |
| **Internal** (`inner/receita-fiscal-mcp/`, inside `brasil-fiscal-apis.zip`) | older code, newer data | 2026-12-03 18:20–18:21Z | **16** | 28 | 496 |

Evidence: external `inventory.json` `checked_at` 18:10:52Z→18:11:19Z, internal 18:20:00Z→18:21:15Z; the `previous_sha256` of the 2 changes in the internal `changes.json` are exactly the `sha256` of the external inventory — the external one is the previous run. The docs (`Brasil Fiscal APIs…md` and `AUDIT.md`) are identical in both and were written against the **internal** one — so they **do not faithfully describe the external one** (e.g.: `AUDIT.md:72` says there is no cancellation/inutilization, false for the external one; `Brasil…md:7` says "complete" for 9 families, false for the external one, which has 6).

Consequence: every comparison below must say **external or internal**. Where I say "his" without qualifying, it applies to both.

**Most serious packaging defect:** the root `SKILL.md` (`/tmp/compare_zip/SKILL.md`, 206 lines) **is not the fiscal skill** — it is the `workflow-composer` skill (subagent orchestration, `name: workflow-composer`, line 2; zero occurrences of `fiscal|NF-e|NFS-e|receita|sefaz|tribut`). The correct fiscal skill only exists inside the zip (`inner/skills/brasil-fiscal-apis/SKILL.md`, 47 lines, `name: brasil-fiscal-apis`). Anyone who installs the root as a skill will get wrong behavior.

## 1. Side-by-side inventory

### 1.1 Files

**Ours** (`~/workspace/fiscal-nfe-nfse/` + `~/workspace/custom-skills/nfe-nfse-emissao/SKILL.md`):

| File | Lines | Role |
|---|---|---|
| `mcp/server.py` | 1,160 | MCP v1.4.0, 25 tools, spec 2025-11-25 |
| `custom-skills/nfe-nfse-emissao/SKILL.md` | 535 | Complete fiscal skill (inline endpoints, PHP/TS/Go examples, Jan/2027) |
| `data/endpoints.json` | — (141 KB) | Curated NF-e/NFC-e/NFS-e catalog |
| `data/other_dfe.json` | — (10 KB) | 14 other DF-e (7 complete, 4 partial, 3 unverified) |
| `data/schemas/PL_010h_v1.03/` | 31 XSDs + MANIFEST.json + ZIP | 9 official XSDs from the ZIP + 22 from a verified mirror |
| `data/last_check.json`, `docs/UPDATES.md` | — | Monitoring state |
| `docs/` (12 docs) | 2,224 lines in total | ENDPOINTS, JANEIRO-2027, AUDIT, VALIDACAO-XSD, EVENTOS-NFE, ADAPTADOR-HOMOLOGACAO, EDITOR-XML, IMPLEMENTAR-EMISSOR, OTHER-DFE, VAULT-E-SEGREDOS, SIMULACAO, UPDATES |
| `scripts/local/` (13 scripts) | ~3,700 lines | vault_setup, sign, send_nfe/nfse, gestor, auditar, editor_layout, layout_formulator, adapter_homologacao, eventos_nfe, validate_xsd, simular_wizard |
| `scripts/collect_endpoints.py` | — | Collector/offline + check_updates |
| `editor/editor.html` | 345 | Visual editor, 4 tabs |
| `vault/` (700) | — | Real private folder, empty (no vault.yaml, no .pfx) |
| `simulacao/resultado.json` | — | Simulation 19/19 PASS |
| `README.md` | 341 | Package README |

**His** (external / internal):

| File | Lines | Role |
|---|---|---|
| `server.py` / `mcp/server.py` | 167 | MCP v2.0.0, 22 tools external / 16 internal, protocol 2024-11-05 |
| `secure_broker.py` | 205 | Least-privilege local broker (sole reader of the private folder) |
| `nfe_homologacao.py` | 191 | NF-e homologation adapter (create/sign/send/events/XSD — only the external one has the last 3) |
| `catalog.py` | 87 | Collector/monitor (GET + SHA-256 + table/link scraping) |
| `render_docs.py` | 24 | Regenerates `docs/endpoints.md` from the inventory |
| `SKILL.md` internal | 47 | Fiscal skill (query/monitoring guide) |
| `SKILL.md` external | 206 | **Wrong file: `workflow-composer`, nothing fiscal** |
| `brasil-fiscal-apis.skill` | ZIP 2,627 B | Only the internal SKILL.md + 3 empty directories |
| `sources.json` | 16 ext. / 28 int. sources | Monitored sources + known_contracts (17 ext. / 27 int.) |
| `inventory.json` | 16 / 28 entries | HTTP check per source (NOT an endpoint inventory) |
| `snapshots.json` | internal only | Previous hashes per source |
| `changes.json` | `[]` ext. / 2 entries int. | Detected changes |
| `endpoints.md` | 1,842 ext. / 2,708 int. lines | Render of the scraped inventory (raw page text) |
| `nfe-layout-editor.html` | 19 | Layout/invoice JSON generator (1 item, no validation) |
| `README.txt` | 10 | Private folder warning (not the package README) |
| `README.md` internal | 80 | Real package README |
| `.gitignore` | 2 lines (`*` + exceptions) | Private folder |
| **Missing** | — | No `.xsd`, no `.wsdl`, no downloaded PL, no `requirements.txt`, no tests/simulation, no NFS-e send script |

### 1.2 MCP tools (count verified by grep)

**Ours — 25 tools** (`mcp/server.py`, verified by `tools/list`): `list_endpoints`, `resolve_endpoint`, `nfe_servicos`, `nfse_endpoints`, `check_updates`, `emitir_checklist`, `list_other_dfe`, `emitir_nfe_local`, `emitir_nfse_local`, `consultar_nota_local`, `gestor_resumo`, `auditar_local`, `editor_listar_layouts`, `editor_carregar_layout`, `editor_salvar_layout`, `editor_gerar_xml`, `editor_validar_xml`, `adaptador_homologacao_status`, `adaptador_homologacao_emitir`, `validar_xml_xsd`, `evento_gerar_xml`, `evento_cancelar_nfe`, `evento_cce_nfe`, `evento_inutilizar_nfe`, `evento_codigo_exemplo`. Protocol **2025-11-25** with negotiation, resources (`fiscal://endpoints.json`, `fiscal://other-dfe.json`), prompt `emitir_checklist`, `outputSchema`/`structuredContent`, standard NDJSON stdio transport.

**His external — 22 tools** (`server.py:88-109`): 5 catalog (`refresh_catalog`, `monitor_updates`, `search_catalog`, `check_updates`, `endpoint_status`), 6 `secure_*` (`secure_init_workspace`, `secure_status`, `secure_inspect_certificate`, `secure_validate_xml`, `secure_sign_xml`, `secure_submit`), 5 `nfe_*` for issuance (`nfe_layout_schema`, `nfe_create_draft`, `nfe_sign_homologation`, `nfe_submit_homologation`, `nfe_visual_editor`) and 6 new ★ (`nfe_validate_xsd`, `nfe_create_event`, `nfe_create_inutilization`, `nfe_sign_event`, `nfe_sign_inutilization`, `nfe_submit_event_homologation`).

**His internal — 16 tools**: the same 22 minus the 6 ★.

**His protocol (both):** `protocolVersion: '2024-11-05'` fixed, no negotiation (`server.py:119` external / `:113` internal), `serverInfo.version 2.0.0`, no resources, no prompts, no `outputSchema` (only `inputSchema`), result always JSON text. **Non-standard transport:** `Content-Length` framing over binary stdin/stdout (`readmsg`, `server.py:26-39`) — not the standard MCP-stdio NDJSON; a standard MCP client may fail/hang. No Streamable HTTP.

### 1.3 Endpoints (verified counts)

| | Ours | His external | His internal |
|---|---|---|---|
| NF-e mod. 55 URLs | **224** (15 authorizers, prod+homolog, 96 lines in the production portal) | **0 in `endpoints.md`** — the 4 NF-e sources failed (SSL `CERTIFICATE_VERIFY_FAILED`); `nfe.fazenda.gov.br` appears 8× only as source/link | **0** (same) |
| NFC-e mod. 65 URLs | **170** | 0 (aggregated into NF-e, no own source) | 0 |
| Total NF-e/NFC-e | **394 URLs, 323 unique** | 0 verified | 0 verified |
| NFS-e Nacional | **13 REST endpoints** (8 SEFIN + 2 ADN + 3 parametrization) + events 101101/101103 | Only OpenAPI/docs indexes (SEFIN/ADN/CNC/parametrization/DANFSE as links, `endpoints.md:804-812`); operation paths only in `known_contracts` (5) | same |
| CT-e 57 / CT-e OS 67 / GTV-e 64 | Endpoints verified on SVRS (in `other_dfe.json`, 39 URLs in the whole file) | **Scraped rows: CT-e SVRS 92 unique URLs, national 49**; services `CTeRecepcaoSincV4` ×12, `CTeConsultaV4` ×11, `CTeRecepcaoEventoV4` ×12, `CTeStatusServicoV4` ×13, `CTeRecepcaoOSV4` ×12, `CTeRecepcaoGTVeV4` ×12, `CTeRecepcaoSimpV4` ×12 | same, more volume |
| MDF-e 58 | Verified SVRS | 13 unique URLs; 6 services ×2 | same |
| BP-e 63 | Verified SVRS | **60 unique URLs**; 4 services ×12 | same |
| NFCom 62 / NF3e 66 | Verified SVRS | 0 (no source) | NFCom 37, NF3e 46 unique URLs in scraped rows |
| NFAg 75 / NFGas 76 | Partial (portal known, endpoint unverified) | 0 | NFAg 9, NFGas 9 unique URLs |
| Other DF-e (total) | 14 docs (7 complete, 4 partial, 3 unverified) | CT-e/MDF-e/BP-e as scraped rows; no structured UF/authorizer field | + NFCom/NF3e/NFAg/NFGas as scraped rows |
| Total scraped rows (`rows`) | — (curated catalog, not scraping) | 339 | 496 |
| Discovered links | — | 1,345 (860 unique) | 1,906 (969 unique) |
| HTTP 200 / 403 / SSL-failure sources | — | 8 / 2 / 6 | 20 / 2 / 6 |

**Reading:** his package **has no NF-e/NFC-e endpoint catalog** — the biggest gap. Its strongest data asset is the CT-e/BP-e/MDF-e/NFCom/NF3e scraping (rows from SVRS portal tables), but without normalization by UF/authorizer and with scraping defects reproduced without sanitization (e.g.: BP-e MG homologation with `BPeStatusServico` pointing to a `BPeConsulta` URL; broken URL `https:// www.sefaz.mt.gov.br/...`; `NFGasSatusServico` [sic]; CT-e rows with `4.00 ×64` misaligned; 28–52 repeated headers).

### 1.4 Schemas / XSD / PL

| | Ours | His |
|---|---|---|
| Current PL | **010h v1.03 (13/11/2026)**, confirmed on the portal and with ZIP downloaded | "PL 010h v1.03" appears **1× in the whole package**, only in the external one, as a fixed string in `nfe_homologacao.py:143` (`'official_package':'PL 010h v1.03'`) — no date, no file, no download. In the internal one, `grep -rn 010h` returns empty. |
| XSDs in the package | **31** (9 official from the ZIP + 22 verified mirror), `MANIFEST.json` with SHA-256 and origin per file; original tree preserved in `oficial/` | **None.** `grep XSD catalog.py/render_docs.py = 0`. The user must install the XSD manually in the private folder; any file there is accepted as "official". |
| Real XSD validation | Yes (`validate_xsd.py`, lxml, + PL 010h structural check; tool `validar_xml_xsd`; sample XML validated: only `<Signature>` missing) | Only in the external one (`validate_xsd()`, lxml, up to 20 errors), as a separate manual step — `create()` never calls `validate_xsd()`. In the internal one, only well-formedness via ElementTree (`secure_validate_xml`). Its own doc admits: "still requires official validation against the current XSDs" (`Brasil…md:41`). |
| WSDL | URL + `?wsdl` documented; 7 services + AN extras | Marked as derived (`?wsdl`) in the skill; no WSDL downloaded. |

### 1.5 January/2027

| | Ours | His |
|---|---|---|
| Dedicated doc | `docs/JANEIRO-2027.md` (71 lines) + section in `endpoints.json` (14 milestones, NTs 2026.005–008, bases LC 214/2025, Atos 4 and 7/2026, Res. CGSN 190/191) | No dedicated doc. Rule 8 of the internal skill (`:19`) + "January 2027" section in the doc (`Brasil…md:63-65`): **monitoring only** — monitors NF-e bulletins, CT-e NTs and the Receita/CGIBS schedule; "the collector does not turn a news item into a mandatory rule automatically". |
| Content | 01/01/2027 CBS, end of PIS/Cofins, IBS 0.1%; 01/03/2027 Simples NF-e/NFC-e; 02/02/2027 IS; 2027 CBS `a_confirmar` (Senate by 15/12/2026) | Scraped schedule (`endpoints.md:1367-1376`): Simples 01/01/2027, Duimp 01/01/2027, NF-e importation 01/01/2027, DeRE 3rd phase 01/01/2027, single-phase 01/01/2027; 01/12/2026: NF-e IBS/CBS taxpayer, NFAg, NFGas, platform NFS-e. Internal only: SVRS notices 12/11/2026 postponing RTC NTs from 16-Nov to **14-Dec** (NF-e 2026.005/006/008; CT-e/BP-e/NF3e/NFAg/NFCom/NFGas NT 2026.004) and mention of IBS/CBS/`vProd`/2027 rates in homologation. |
| Implementation | Fields `tpRegimeIBSCBS`, `gTribSN`, `gIBSCBS`, `vUnComLiq` etc. in the layout/official XSD | None — implements no RTC rule, downloads no RTC schemas, has no RTC endpoint. |

### 1.6 NF-e events

| | Ours | His external | His internal |
|---|---|---|---|
| Cancellation 110111 | Tool `evento_cancelar_nfe` + `eventos_nfe.py` (xJust 15–255, nProt, 24h) | `nfe_create_event('cancelamento')` requires 14-digit CNPJ, 44-digit key, nProt, xJust ≥15 (`nfe_homologacao.py:152-158`) | Does not exist |
| CC-e 110110 | Tool `evento_cce_nfe` (xCorrecao 15–1000, max. 20) | `nfe_create_event('cce')`, xCorrecao ≥15, fixed `xCondUso` (`:159-161`) | Does not exist |
| Inutilization | Tool `evento_inutilizar_nfe` via its own service | `nfe_create_inutilization` (`:165-171`, 41-digit Id, 2-digit year, xJust ≥15) | Does not exist |
| Event signing | xmlsec1 (or honest DRAFT, without transmitting) | **RSA-SHA1 via openssl** (`sign_target`, `:173-178`) — see §4 | — |
| Event sending | Homologation, validates XSD before transmitting | **Broken via MCP** (see §4) | — |
| Code example | `evento_codigo_exemplo` (PHP/TS) | None | None |

### 1.7 Homologation / issuance

| | Ours | His |
|---|---|---|
| Adapter | `adapter_homologacao.py` — forces tpAmb=2, production blocked; signs with xmlsec1 or stops at DRAFT; writes redacted output | `nfe_homologacao.py` — `build()` tpAmb='2' by default, but **`defaults.update(ide_data)` (`:75`) lets `invoice.json` override tpAmb to `'1'`**; homologation gate only on the send endpoint, not on the XML |
| Generated XML | `layout_formulator.py` validated against the official XSD (only `<Signature>` missing); NCM mandatory (default `99999999`); complete totals/IBS-CBS | Minimal and fragile: ICMS always `ICMS00` regardless of CST; all totals zeroed except `vProd`/`vNF`; no PIS/COFINS/IPI/ICMS-ST; no NCM/CFOP/IE validation; `cNF='12345678'` fixed; current `dhEmi` |
| Signing | xmlsec1 attempt with honest fallback to DRAFT (no embedded signature template, in practice falls back to DRAFT; real signing delegated to sped-nfe/NFeWizard) | **RSA-SHA1** (`openssl dgst -sha1`, `SignatureMethod rsa-sha1`, `nfe_homologacao.py:110-112,177-178`) — deprecated algorithm; high risk of SEFAZ rejection (NF-e MOC 4.00 requires RSA-SHA256). No `.pfx`/`.p12` or password support; encrypted PEM key does not work (no `-passin`); no certificate↔key check |
| Transmission | Homologation via local scripts; production blocked in the MCP by design (local terminal only + `--producao-confirmada`) | Actually transmits (real SOAP POST, optional mTLS via `load_cert_chain`): triple gate `confirm=true` + `FISCAL_ALLOW_TRANSMISSION=1` + allowlist `approved_endpoints.json` (NF-e homologation HTTPS). **But:** the generic broker `submit()` (`secure_broker.py:132-153`) **does not verify document or environment** and POSTs raw XML without a SOAP envelope — any approved HTTPS endpoint may receive the XML. And `ok` = only HTTP 200–299; an HTTP 200 with a SOAP rejection (`cStat`) would be reported as `ok=True`. Response is not saved in `responses/`, no protocol/receipt persisted. |
| NFS-e issuance | `send_nfse.py` (DPS, without minimal transmission — honest limit documented) | No NFS-e sending; only catalog/docs |

### 1.8 Visual editor

| | Ours (`editor/editor.html`, 345 lines) | His (`nfe-layout-editor.html`, 19 lines, identical in both) |
|---|---|---|
| Tabs | 4 (Form / XML Tree / Code / XSD Validation) | None — simple form, 21 inputs, a single item |
| Generates | XML + JSON input; validates mandatory PL 010h fields | Only `layout.json` + `invoice.json` (download via Blob); **does not generate XML, validates nothing, no external network** |
| Bugs | — (validated with `node --check` in v1.4) | `cUF: v('uf')==='SP'?'35':'35'` — **any UF becomes SP (35)**; recipient uses the issuer's `cMun`; hardcodes `CRT:'1'`, `xLgr:'Não informado'`, `CEP:'00000000'`, `pICMS:'0'`; no `dhEmi`, totals, `tpNF`, `idDest`; numbers as strings; empty fields pass without error; fixed `field_order` (the promise to "control order and labels" does not exist) |

### 1.9 Vault / secrets

Both have the same well-designed boundary architecture — and his is, in some points, more explicit:

| | Ours | His |
|---|---|---|
| Private folder | `vault/` 700, `.gitignore` ignores everything; only `scripts/local/` reads | `private-data/` 700, subfolders `certs/payloads/signed/responses/config/audit`, `.gitignore` `*`; only `secure_broker.py` reads; MCP never opens |
| Path confinement | `_vault_common.py` (not verified here in detail) | `safe_rel()`/`relpath()`: rejects absolute, `..`, `\x00`, first component outside `ALLOWED_SUBDIRS`, resolves symlinks (`secure_broker.py:26-35`) |
| What the MCP receives | UF, environment, model, number, public key; password/token argument refused without logging the value (-32602) | Only relative paths + `endpoint_id` + `confirm`; **no password parameter anywhere**; certificate/key by relative path |
| What it returns | Redacted JSON, masked key/CNPJ | Only hash/metadata/status (`sha256`, `size`, `id=sha256[:24]`, HTTP status, `response_sha256`); `secrets_returned: False` |
| Differences | Explicit refusal of a password argument | Private key path circulates in the MCP context and in subprocess `argv` (visible in `ps`/logs); absolute path of the private folder is returned in `secure_status`/`init_workspace`; `secure_sign_xml` **deliberately refuses** to sign (`SIGNING_ADAPTER_REQUIRED`) — only the NF-e adapter signs |
| Certificate | A1 `.pfx` + password in `vault.yaml` (local, outside the AI) | Only PEM (certificate + key separately); **no `.pfx`/`.p12`, no password** — the standard Brazilian A1 format is not supported |

### 1.10 Simulation / tests

| | Ours | His |
|---|---|---|
| End-to-end simulation | **Yes** — `scripts/local/simular_wizard.py --modo all`, **19/19 PASS** (independently verified by the main agent on 03/12/2026, with a fake test certificate in separate staging, real vault intact). Found and fixed a real bug in `sign_nfe.py` | **None.** No tests, no simulation script, no `requirements.txt`. |
| MCP tests | `tools/list` = 25 verified; tools/call on all 25 without crashing (in the simulation) | No evidence of a `tools/list`/`tools/call` test — and 5 of the 6 new tools are dead via MCP (see §4), which a test would have caught |

### 1.11 Monitoring / updates

| | Ours | His |
|---|---|---|
| Mechanism | `check_updates` compares the local PL (010h v1.03) with the schema portal and SVRS; writes `data/last_check.json` + `docs/UPDATES.md`. **Known limit:** the portal blocks direct (non-browser) HTTP → `UNKNOWN` result for the schema page; definitive confirmation requires a browser | **Superior machinery:** `catalog.py` does GET (UA `brasil-fiscal-apis/1.0`, 30s timeout), normalizes, computes **SHA-256 of the content**, extracts links/rows, compares with `snapshots.json`, appends to `changes.json` (last 1000) and `render_docs.py` regenerates `endpoints.md`. MCP: `refresh_catalog`/`monitor_updates`/`check_updates` (last 20). **Real evidence:** internal `changes.json` has 2 `content_changed` entries on 2026-12-03T18:20:14Z/16Z (`nfse-docs`, `nfse-api-matrix`) |
| Frequency | Weekly scheduling example in the README; no cron installed | None defined — "schedule the command outside the MCP server" (`Brasil…md:19`); pull-based, no SMS/e-mail/webhook/push (`AUDIT.md:65`) |
| What it monitors | NF-e PL + SVRS | 16–28 sources (NF-e, CT-e, MDF-e, BP-e, NFCom, NF3e, NFAg, NFGas, NFS-e, RTC) |
| Known failure | NF-e portal blocks direct HTTP | NF-e sources fail on SSL (`CERTIFICATE_VERIFY_FAILED`, 6 zero-status entries); SEFIN docs 403 (mTLS); ADN SSL handshake. And: zero-status entries have `sha256 = e3b0c44298fc…` — **SHA-256 of an empty string**, not of the content |

## 2. What his package HAS and ours does NOT have

1. **Hash monitoring with snapshots** (`catalog.py` + `snapshots.json` + `changes.json`, 2 real changes detected) — our `check_updates` only compares the PL version and fails with `UNKNOWN` on the portal. **Evidence:** `/tmp/compare_zip/inner/receita-fiscal-mcp/data/changes.json` (2 entries, 18:20:14Z/16Z); identical `catalog.py` in both.
2. **Scraped CT-e/BP-e/MDF-e/NFCom/NF3e coverage by UF/authorizer in table rows** — 496 rows / 299 unique URLs in published rows (internal), including CT-e OS/GTV-e/Simp as services and BP-e MG/MT. Ours covers these documents with endpoints verified on SVRS, but without the per-UF granularity the scraping brings. **Evidence:** internal `inventory.json`, `rows` 496.
3. **NFCom/NF3e/NFAg/NFGas sources on SVRS** (12 sources, 3 per family: services/docs/notices) — ours marks NFAg/NFGas as partial and NFCom/NF3e as verified, but does not monitor the SVRS notices for these families. **Evidence:** internal `sources.json`, 28 sources.
4. **Broker with explicit path confinement** (`safe_rel`, `ALLOWED_SUBDIRS`, anti-symlink) and **endpoint allowlist + `FISCAL_ALLOW_TRANSMISSION` env var** as transmission gate — ours has the boundary, but no operational endpoint allowlist or env-var gate. **Evidence:** `secure_broker.py:26-35,115-137`.
5. **Real transmission in homologation with PEM mTLS** (`nfe_homologacao.py:submit`, `load_cert_chain`) — our adapter transmits in homologation via xmlsec1, but without configurable mTLS in the adapter (delegates to the libs). Note: his transmission uses SHA-1 signing (see §4), so the gain is theoretical until fixed.
6. **SVRS notices postponing the RTC NTs (12/11/2026, 16-Nov → 14-Dec)** scraped in the internal `endpoints.md` — ours already records this divergence (docs/JANEIRO-2027.md), but his has the scraped source text.
7. **Packaged `.skill`** (installable ZIP with the correct skill) — ours only exists as a directory in `custom-skills/`.

## 3. What ours HAS and his does NOT have

1. **A real national NF-e/NFC-e catalog: 394 URLs (224 + 170), 323 unique, 15 authorizers, 96 portal lines** — his has **zero** verified NF-e endpoints. **Evidence:** `data/endpoints.json` (`nfe.total_urls_modelo_55: 224`, `nfce.total_urls_modelo_65: 170`); his: `endpoints.md` with 0 NF-e rows.
2. **Official PL 010h v1.03 XSDs in the package (31, with MANIFEST + SHA-256)** and real XSD validation of the generated XML — his has zero XSDs and calls a fixed string in the code "official".
3. **A usable 535-line skill** with inline endpoints, PHP/TS/Go examples, entrepreneur flow, tables per service/event — his skill has 47 lines and **lists no endpoint** (delegates everything to the inventory).
4. **MCP spec 2025-11-25** with negotiation, resources, prompt and `outputSchema` (25 tools) — his is on fixed 2024-11-05, without resources/prompts, with non-standard stdio framing.
5. **Simulation 19/19** end to end (full wizard, test certificate, real vault intact) — his has no tests at all.
6. **Working NF-e events via MCP** (cancel/CC-e/inutilize, with XSD validation before transmitting and code example) — in his, 5 of the 6 new tools are dead via MCP and event sending goes to the wrong endpoint (see §4).
7. **Company layout + formulator validated against the XSD** (custom fields only in `infAdic`, rejection of fiscal tag overwrite) — his editor generates incomplete JSON with bugs.
8. **Visual editor of 345 lines, 4 tabs, with validation** — his has 19 lines without validation.
9. **January/2027 implemented** (IBS/CBS fields in the layout and XSD, 14 milestones, CBS `a_confirmar`) — his only monitors news.
10. **NFS-e Nacional with 13 operational REST endpoints** — his only has documentation indexes.
11. **Manager/audit/consult via MCP** (`gestor_resumo`, `auditar_local`, `consultar_nota_local`) and **issuer skeletons** (`IMPLEMENTAR-EMISSOR.md`, PHP/TS) — his has neither.
12. **A1 `.pfx` + password support** (via local vault) — his only accepts PEM without password.

## 4. Factual divergences — who is right

| # | Divergence | Verdict | Source |
|---|---|---|---|
| 1 | His MCP tool count: 22 (external) vs 16 (internal) vs 25 (ours) | **All three numbers are right, for different snapshots.** The external one gained 6 tools; the internal one does not have them. No package besides ours has 25 tools. | `server.py:88-109` (ext.), `:88-103` (int.), our `tools/list` |
| 2 | MCP protocol: 2024-11-05 (his) vs 2025-11-25 (ours); his `AUDIT.md` cites spec 2026-07-28 | **Ours is right and more current.** His always responds 2024-11-05, without negotiation. The 2026-07-28 spec cited in his AUDIT exists as an emerging stateless version, but the package does not implement it. | His `server.py:119`; our `server.py` |
| 3 | PL 010h v1.03: ours (ZIP downloaded, 13/11/2026) vs his (fixed string) | **Ours is right and proven** (ZIP + MANIFEST + SHA-256). His only asserts. | Our `data/schemas/PL_010h_v1.03/MANIFEST.json`; his `nfe_homologacao.py:143` |
| 4 | Signing: RSA-SHA1 (his) vs xmlsec1/libs (ours) | **His is wrong.** The NF-e MOC 4.00 requires RSA-SHA256; XML signed with SHA-1 tends to be rejected by SEFAZ. Ours does not sign with SHA-1; it tries xmlsec1 and, without it, stops at an honest DRAFT. | His `nfe_homologacao.py:110-112,177-178` |
| 5 | **5 of his 6 new tools are dead via MCP** | **Verified in the code.** `server.py:153-157` calls `run_broker('nfe-validate-xsd'/'nfe-event-create'/'nfe-inutil-create'/'nfe-event-sign'/'nfe-inutil-sign', a)`, but `run_broker()` (`:61-78`) has no branches for those commands — the broker receives only the name, without the required positional arguments, and `argparse` fails (exit 2, empty stdout → `BROKER_NO_RESULT`). Only the isolated broker/adapter work. | `server.py:61-78,153-158`; `secure_broker.py:163-166,191-195` |
| 6 | **His event sending goes to the wrong endpoint** | **Verified.** `nfe_submit_event_homologation` → `run_broker('nfe-submit')` → `nfe_homologacao.py:submit()`, which requires `document=='NF-e'` (`:122`) and always wraps in `<nfeDadosMsg>` (`:123`). Either it fails `ENDPOINT_NOT_APPROVED`, or an event XML is POSTed to the authorization service. There is no `RecepcaoEvento`/`Inutilizacao` in any file of his. | `server.py:158`; `nfe_homologacao.py:116-129` |
| 7 | His flat external layout executes? | **No, as it stands.** `ROOT = parents[1]` (`server.py:9`, `secure_broker.py:14`, `nfe_homologacao.py:15`) resolves to `/tmp` for the loose files — `DATA=/tmp/data`, `BROKER=/tmp/scripts/secure_broker.py` (nonexistent). It only works re-nested in the internal tree. | Verified by path inspection |
| 8 | His external `SKILL.md` | **Wrong file** (workflow-composer). The correct one is only the internal one. | `/tmp/compare_zip/SKILL.md:2-3` vs `inner/skills/brasil-fiscal-apis/SKILL.md:2-3` |
| 9 | "Complete for 9 families" (`Brasil…md:7`) | **False for the external one** (6 families, without NFCom/NF3e/NFAg/NFGas); true only for the internal one. | External `sources.json` (16 sources) vs internal (28) |
| 10 | `AUDIT.md:72` "does not implement cancellation/inutilization" | **False for the external one** (the tools exist), true only for the internal one. The AUDIT describes the internal one. | External `server.py:103-108` |
| 11 | NF-e homologation portal: `hom.nfe.fazenda.gov.br` (his, `sources.json`) | **Both are right about different things.** `hom.nfe.fazenda.gov.br` is the homologation portal (webservices page); the homologation services per UF/authorizer use their own hosts (e.g.: `homologacao.nfe.fazenda.sp.gov.br`, `nfe-homologacao.svrs.rs.gov.br`). Ours covers the services; his, the portal page. Not a contradiction — complementary coverage. | His `sources.json`; our `endpoints.json` |
| 12 | SVRS: "AC, AL, AM, BA, CE, DF, ES, GO, MA, PA, PB, PI, RJ, RN, RO, SC, SE, TO" (his scraped text, `endpoints.md:690`) | **Partially outdated.** Ours maps MA → SVAN in model 55 (not SVRS) and BA → its own SEFAZ in 55 / SVRS in 65. The scraped text is from the CT-e portal, not NF-e — do not use as an NF-e map. | Our `endpoints.json` (`uf_para_autorizador`); his `endpoints.md:690` |
| 13 | CT-e/BP-e endpoint count: his (scraped rows) vs ours (SVRS verified) | **Complementary, not contradictory.** His has more raw rows (e.g.: BP-e 60 unique URLs); ours has fewer URLs, but curated and verified per service. Neither proves HTTP 200 per individual endpoint. | His `inventory.json`; our `other_dfe.json` |
| 14 | Our `endpoints.json` still says (in `pendencias_navegador`) that the PL 010h ZIP "was not inspected" | **Outdated on our side.** The ZIP was inspected in v1.4.0; the SKILL.md was already corrected, but `endpoints.json` was not. Fix in the next revision. | Our `data/endpoints.json` (`pendencias_navegador`) |
| 15 | "MCP v1.4.0, 25 tools, spec 2025-11-25" (our memory) vs his package "v2.0.0, 16–22 tools, 2024-11-05" | **They are distinct codebases.** The memory describes our package; his is another project (name `brasil-fiscal-secure-catalog`, v2.0.0). Do not validate memory statements against his files. | His `server.py:119`; our `mcp/server.py` |

## 5. Quality — verdict

| Criterion | Ours | His | Winner |
|---|---|---|---|
| NF-e/NFC-e catalog | 394 curated URLs, 15 authorizers | 0 verified endpoints | **Ours, by far** |
| CT-e/MDF-e/BP-e/NFCom/NF3e catalog | Verified on SVRS, no per-UF granularity | Scraping by UF/authorizer, 496 rows, but unsanitized | **His in volume, ours in curation** |
| NFS-e Nacional | 13 operational endpoints | Only doc indexes | **Ours** |
| Schemas/XSD | 31 XSDs, 9 official, MANIFEST | Zero XSDs | **Ours, by far** |
| MCP (protocol) | 2025-11-25, resources, prompt, outputSchema, NDJSON | Fixed 2024-11-05, no resources/prompts, non-standard Content-Length framing | **Ours** |
| MCP (tool count) | 25, all tested in the simulation | 22 ext. / 16 int., **5 dead via MCP** | **Ours** |
| Skill (usability) | 535 lines, inline endpoints, examples, flow | 47 lines, no inline endpoint, hardcoded absolute path `/home/ubuntu` | **Ours, by far** |
| Editor | 345 lines, 4 tabs, validation | 19 lines, 1 item, 2 serious bugs (`cUF`, `cMun`) | **Ours, by far** |
| Homologation/issuance | Layout validated vs XSD; honest DRAFT; production blocked | Actually transmits, but signs SHA-1 (rejectable) and allows tpAmb=1 in the XML | **Ours in correctness; his in ambition (broken)** |
| Events | Working via MCP | Generate XML, but 5 dead tools + wrong sending | **Ours** |
| Vault/secrets | Strong boundary, password refusal | Strong boundary + `safe_rel` + allowlist + env gate; but key path in argv and no `.pfx` | **Technical tie, slight edge to his on confinement** |
| Monitoring | Weak `check_updates` (UNKNOWN on the portal) | SHA-256 + snapshots + real changes detected | **His, by far** |
| January/2027 | Implemented (fields, NTs, milestones) | Only monitors news | **Ours** |
| Tests/simulation | 19/19 | None | **Ours, by far** |
| Packaging | One package, one version | Two snapshots + wrong SKILL.md at the root + unexecutable flat layout | **Ours** |

**Overall verdict:** our package is the most complete and correct as an **issuer/validator** (NF-e/NFC-e/NFS-e, XSD, events, editor, simulation). His is superior as a **source monitor** (hash/snapshots, scraped CT-e/BP-e/NFCom/NF3e coverage by UF) and has a well-thought-out broker architecture — but his issuance code has critical defects (SHA-1, dead tools, wrong event sending, minimal XML, editor with bugs) and the packaging mixes two versions and a wrong skill. **Neither issues an invoice in production reliably today** — ours by design (blocks production, requires the user's A1) and his by bug (would sign SHA-1 and possibly send an event to the wrong endpoint).

### Risks of each

**Ours:** (a) `endpoints.json` with an outdated pending item (§4.14); (b) `xmlsec1 --sign` without a signature template — in practice it falls back to DRAFT, so real signing depends on sped-nfe/NFeWizard (documented, but the xmlsec1 path is illusory); (c) weak `check_updates`; (d) no hash monitoring; (e) production depends on A1 + external libs (by design, not by bug).

**His:** (a) RSA-SHA1 signing — signed XML would be rejected by SEFAZ; (b) 5 dead MCP tools + event sending to the authorization endpoint; (c) `invoice.json` can override tpAmb to production; (d) generic `secure_submit` transmits raw XML to any approved HTTPS, without a SOAP envelope and without checking environment; (e) editor generates JSON with `cUF` always 35 and the recipient's municipality swapped; (f) wrong SKILL.md at the root; (g) unexecutable flat layout; (h) NF-e sources fail on SSL — no NF-e catalog; (i) only PEM, no `.pfx`/password (the standard Brazilian A1 is not supported); (j) `ok=True` on HTTP 200 even with a SOAP rejection.

## 6. Recommendation — what to incorporate from his into ours (prioritized)

| # | Incorporate | Why | Effort / risk |
|---|---|---|---|
| P1 | **SHA-256 monitoring with `snapshots.json` + `changes.json`** (the mechanism of his `catalog.py`, adapted) | It is the biggest real gap in our `check_updates` (which gives UNKNOWN on the portal). Detects actual content change, not just the declared version. Keep our semantics (PL 010h + SVRS) and add his sources. | Medium. Public read-only; no secret. Do not copy the raw scraping without sanitization. |
| P2 | **SVRS NFCom/NF3e/NFAg/NFGas sources (services/docs/notices) + SVRS notices** as monitored sources | Extends our monitoring to the 4 families that are partial today; the notices bring NT postponements (e.g.: 14-Dec). | Low. Just add to `sources`/collector. |
| P3 | **`safe_rel` confinement + endpoint allowlist + `FISCAL_ALLOW_TRANSMISSION` gate** in our broker/local scripts | Hardens our boundary (today without an operational allowlist or env-var gate). Adapt: allowlist with homologation only by default; production only with explicit local confirmation. | Medium. Do not copy his generic `submit` (raw XML, without checking environment). |
| P4 | **CT-e/BP-e/MDF-e scraping by UF/authorizer as a data source** (SVRS table rows), **with sanitization** (dedup, host validation, removal of repeated headers and broken URLs) | Gives our `other_dfe.json` the per-UF granularity it lacks today. Use only as a discovery source; an endpoint only enters the catalog after verification (as we already do). | Medium. Requires the sanitization his does not do. |
| P5 | **Packaged `.skill`** (installable ZIP of the skill) | Makes it easier to install our skill on another machine without copying the whole directory. | Low. |
| P6 | **`secure_inspect_certificate` (metadata + hash + validity, without returning content)** as a tool | Useful in the wizard: the user confirms the placed A1 is the right one without exposing anything. Our `vault_setup` already verifies, but does not expose it via MCP. | Low. Metadata only. |

## 7. What NOT to incorporate (and why)

| Do not incorporate | Why |
|---|---|
| RSA-SHA1 signing (`openssl dgst -sha1`) | Deprecated; SEFAZ requires SHA-256. Incorporating it would introduce a critical bug. |
| `run_broker` without branches for the new tools | It is the bug that kills 5 of his tools; our dispatch already covers all 25. |
| Event sending reusing `nfe-submit` (authorization endpoint) | Sends the event to the wrong endpoint. Our sending already separates `RecepcaoEvento`/`Inutilizacao`. |
| Generic `secure_submit` (raw XML, any approved HTTPS) | No SOAP envelope, no environment/document check. Our sending is per service, with a gate. |
| His minimal `build()` XML (ICMS00 always, zeroed totals, fixed `cNF`, overridable tpAmb) | Our layout is already validated against the official XSD. Regressing would be worse. |
| His editor (19 lines, `cUF` always 35, swapped `cMun`) | Our editor is superior in every way. At most, nothing to reuse. |
| His external `SKILL.md` (`workflow-composer`) | Wrong file, unrelated to fiscal. |
| `Content-Length` MCP framing | Outside the MCP-stdio standard; our NDJSON is already correct. |
| Fixed 2024-11-05 protocol, no resources/prompts | A regression from our 2025-11-25. |
| Raw scraping without sanitization (his `endpoints.md`) | Reproduces portal defects (broken URL, `NFGasSatusServico`, repeated headers). Only incorporate with sanitization (P4). |
| Missing `.pfx`/password (PEM only) | The standard Brazilian A1 is `.pfx` with password; ours already supports it. Do not regress. |
| `ok=True` on HTTP 200 without reading `cStat` | Hides SOAP rejections. Our response already distinguishes (and must keep distinguishing) HTTP status from `cStat`. |

## 8. Corrections our package needs (found in the comparison)

1. `data/endpoints.json` → `pendencias_navegador`: remove the "PL 010h ZIP not inspected" pending item (already inspected in v1.4.0; the SKILL.md was already corrected).
2. `scripts/local/sign_nfe.py` → `xmlsec1 --sign` without a signature template: document that, without a template, it falls back to DRAFT and real signing is via sped-nfe/NFeWizard (or add the correct template with `rsa-sha256`).
3. Consider P1–P6 above as next increments (v1.5.0).

---
*Report generated by direct reading of the files. Counts: our `tools/list` = 25; his external 22 / internal 16 (grep `'name':` in `server.py`); our endpoints 224+170=394 URLs; his external `inventory.json` 16 entries (8×200, 2×403, 6×0), internal 28 (20×200, 2×403, 6×0), `rows` 339/496; our XSDs 31 (9 official + 22 mirror); our simulation 19/19.*
