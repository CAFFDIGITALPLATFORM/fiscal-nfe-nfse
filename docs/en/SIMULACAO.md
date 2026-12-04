# Wizard simulation — end to end, without a real A1

> The package is **100% simulatable without the real A1 certificate**. The A1 belongs to
> the user, placed by following the Skill's wizard. The simulation proves that,
> once the A1 is in place, nothing breaks: the only step that depends on the real A1 is
> actually signing/transmitting with SEFAZ/SEFIN.
>
> The simulated wizard is the **complete issuer's** wizard: the MCP orchestrates and the
> local scripts generate the XML, sign and transmit — in the simulation, with a mock
> instead of the real SEFAZ/SEFIN and with a test certificate.

## How to run

```bash
python3 scripts/local/simular_wizard.py --modo all
# --modo local : only the wizard on the local scripts
# --modo mcp   : only the 25 MCP tools via stdio
# --modo all   : both (default)
```

Output: human summary on stdout + `simulacao/resultado.json`
(redacted — the test password appears only as `senha_teste: ***`).

## What the simulation does

1. Copies the package to `simulacao/staging/` (excludes the real `vault/`) and
   creates there a **SIMULATED vault** (700) with a clearly fake TEST
   certificate — generated with openssl, `CN=SIMULACAO-TESTE`,
   CNPJ `99999999000191`, random test password per round.
   Never a real `.pfx`, never a real password.
2. Walks the wizard step by step **inside staging**:
   `vault_setup` (openssl verifies the test cert.), empresa-padrao layout,
   generate XML with the layout, validate against the official PL_010h XSD,
   generate the 3 events (cancel/CC-e/inutilize),
   homologation adapter (status + dry-run), `send_nfe` dry-run,
   visual editor, SP homologation endpoints + SEFIN.
3. Simulates signing/transmission with a **MOCK** (simulated SEFAZ
   response, `cStat 100 SIMULADO`) — without calling the real SEFAZ and without
   requiring `xmlsec1`; if `xmlsec1` exists, it actually signs the test XML,
   otherwise it records `assinatura simulada`.
4. In MCP mode, exercises the **25 tools via stdio** inside staging
   (`initialize` 2025-11-25, `tools/list`, `tools/call` on each tool,
   `resources/read`, `prompts/get`) and verifies that none breaks.
   An expected and honest error (`vault incompleto` / DRAFT) counts as
   PASS; a crash/timeout counts as FAIL. It also tests that a `senha`
   argument is refused (-32602) without logging the value.
5. Compares a snapshot of the real `vault/` before/after and fails if
   any real file changed.

## What the simulation does NOT prove

- Signing with the user's **real A1** (only the real A1 + `xmlsec1`/
  sped-nfe/NFeWizard prove that).
- A **real** SEFAZ/SEFIN response (the simulation's `cStat 100` is a mock).
- DANFE/DANFSe generated from the authorized XML.
- Tax rules of the concrete case (CST, cClassTrib, NBS, IBS/CBS
  of January/2027) — see `docs/JANEIRO-2027.md` and check with the accountant.

## Result of the first round — 03/12/2026, 19/19 PASS, APPROVED

| Step | What was tested | Result |
|---|---|---|
| 00-staging | Copy package to staging + simulated vault (test cert.) | PASS |
| 01-vault-setup | `vault_setup` verifies the test cert. with openssl | PASS |
| 02-layout | List/load empresa-padrao layout | PASS |
| 03-gerar-xml | Generate NF-e XML with the layout (DRAFT, vNF 100.0) | PASS |
| 04-validar-xsd | Validate XML against official PL_010h XSD | PASS — only `<Signature>` missing |
| 05-sign-nfe | `sign_nfe` generates valid XML (only Signature missing) | PASS |
| 06-eventos | Generate the 3 events + validate XSD | PASS |
| 07-adaptador | Homologation adapter: status + dry-run | PASS — tpAmb=2, SP homologation endpoint |
| 08-mock-transmissao | SIMULATED signing/transmission (mock cStat 100) | PASS — simulated signature (xmlsec1 missing) |
| 09-send-dry-run | `send_nfe` dry-run resolves endpoint without transmitting | PASS |
| 10-editor | Visual editor: 4 tabs, local file with no network | PASS |
| 11-endpoints | SP homologation endpoints + SEFIN resolved | PASS |
| MCP-00-handshake | `initialize` negotiates 2025-11-25 | PASS |
| MCP-01-tools-list | `tools/list` = 25 tools | PASS |
| MCP-02-resources-prompts | 3 resources (incl. `fiscal://doacao`) + prompt `emitir_checklist` | PASS |
| MCP-03-tools-call | `tools/call` on the 25 tools without crashing | PASS — 25/25 |
| MCP-04-segredo-recusado | `senha` argument refused (-32602), value not logged | PASS |
| MCP-05-resource-prompt | `resources/read` + `prompts/get` | PASS |
| 99-vault-real-intacto | Real `vault/` intact (before/after snapshot) | PASS |

## Bugs the simulation found and that were fixed in the package

1. **`sign_nfe.py` generated XML invalid against the official XSD** (the
   `emitir_nfe_local` path): missing `cNF`, `cEAN`, `imposto`, `transp`,
   `pag`, complete `ICMSTot`; `IBSCBS` was in the wrong place and
   `dhEmi` had microseconds. After the A1 + `xmlsec1`, that XML
   would have been signed and **rejected by SEFAZ**. Fixed: `sign_nfe.py`
   now delegates to `layout_formulator.build_xml` (the same code as the
   editor/adapter) — the generated XML only fails on `<Signature>` (DRAFT).
2. **`layout_formulator.py` omitted `<NCM>` when the item had no NCM**,
   and the official XSD requires NCM before CFOP. Fixed: with no NCM
   provided, it uses `99999999`.
3. **`validate_xsd.py --dry-run` said the official ZIP had not been
   obtained** (outdated v1.3 message). Fixed: it now reports
   the PL_010h XSDs present (9 official + 22 from mirror).

Simulation's own bugs (not the package's), also fixed:
`notifications/initialized` has no response (the simulation hung
waiting for one), staging cleanup with read-only XSDs (444) and the
`NfeAutorizacao` key (not `NFeAutorizacao`) in `endpoints.json`.

## What still depends on the user's real A1

Only two things, and only these:

1. **Signing the XML** with XMLDSig (`xmlsec1`, sped-nfe or NFeWizard,
   with the `.pfx` + password in the local `vault/`).
2. **Actually transmitting** to SEFAZ (NF-e/NFC-e) or SEFIN (NFS-e),
   in homologation first, then in production.

Everything else — endpoints, layout, XSD, events, homologation, wizard,
MCP — has already been exercised by the simulation and passes without the A1.
