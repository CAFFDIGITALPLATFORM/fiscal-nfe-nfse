# Official XSD validation — PL 010h v1.03

> **Updated on 03/12/2026.** The official PL 010h v1.03 XSDs were
> sent by Leonardo (`workspace/user/files/PL_010h_v1.03.zip`,
> sha256 `bcbf6b277f79a6983d69016dfe0430f09b8a191997a4706a24938acddc18dc81`,
> 52,038 bytes, 12 entries: 9 XSDs + 3 directories). A copy is preserved in
> `data/schemas/PL_010h_v1.03/PL_010h_v1.03.zip` and the original tree in
> `data/schemas/PL_010h_v1.03/oficial/`.

## What is in `data/schemas/PL_010h_v1.03/`

**31 XSD files** — 9 official from the ZIP + 22 from a verified mirror.
The origin of each file is in `MANIFEST.json` (the `origem` field per
file, with sha256) and validation returns `xsd_origem` in every response.

### Official from the ZIP (`oficial_zip_PL_010h`)

| File | What it is |
|---|---|
| `leiauteNFe_v4.00.xsd` | NF-e 4.00 layout **with the PL 010h delta**: `tpRegimeIBSCBS`, `vUnComLiq`, `vProdLiq`, `gTribSN` (via `DFeTiposBasicos`) |
| `nfe_v4.00.xsd` | Root `<NFe>` (includes the layout) |
| `DFeTiposBasicos_v1.00.xsd` | IBS/CBS types (`TTribNFe`, `TCIBS_NFe`, `TIBSCBSMonoTot`, `gTribSN`) |
| `tiposBasico_v4.00.xsd` | Basic types v4.00 |
| `tiposBasico_v1.03.xsd` | Basic types of the v1.03 events |
| `xmldsig-core-schema_v1.01.xsd` | XMLDSig signature |
| `e110001_v1.00.xsd` | detEvento of event **110001** |
| `e110300_v1.00.xsd` | detEvento of event **110300** (Split Payment, NT 2026.006: `gPgto`, `tpMeioPgto`, `CNPJReceb`, `CNPJBasePSP`) |
| `e412140_v1.00.xsd` | detEvento of event **412140** (Simples Nacional IBS/CBS, NT 2026.005: `gTribItemSN`, `gTotalSN`, `vRBSN`, `vIBSSN`, `vCBSSN`) |

### Verified mirror (the official ZIP does NOT include these)

| Origin | Files |
|---|---|
| `espelho_nfelib` (akretion/nfelib, HTTP 200) | `enviNFe`, `retEnviNFe`, `consSitNFe`, `retConsSitNFe`, `consReciNFe`, `retConsReciNFe`, `consStatServ`, `retConsStatServ`, `inutNFe`, `retInutNFe`, `leiauteInutNFe`, `leiauteConsSitNFe`, `leiauteConsStatServ`, `procNFe`, `procInutNFe` (v4.00) |
| `espelho_guaracai` (public SEFAZ schema transparency, HTTP 200) | `envEvento`, `leiauteEvento`, `leiauteEventoCancNFe`, `retEnvEvento`, `procEventoNFe`, `CCe`, `leiauteCCe` (v1.00) |

**sped-nfe mirror attempted and failed:** `raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/schemas/` returned **404** for every XSD tested (two attempts, 03/12/2026). It was not used.

**Not obtained:** `tiposEvento_v1.00.xsd` (404 on the mirror). `leiauteCCe_v1.00.xsd` exists on the mirror but **does not load standalone in lxml** (duplicated simpleType `TCOrgaoIBGE`) — CC-e validation uses `envEvento`/`leiauteEvento`.

## How to validate

```bash
# XML in vault/saida/ or vault/entrada/ (name only, no path)
python3 scripts/local/validate_xsd.py --xml 1-layout.xml --json
python3 scripts/local/validate_xsd.py --xml 1-layout.xml --tipo evento --json
python3 scripts/local/validate_xsd.py --xml 1-layout.xml --dry-run   # only shows which XSD would be used
```

Or via MCP (tool `validar_xml_xsd`, v1.4.0):

```
validar_xml_xsd(arquivo="1-layout.xml")
validar_xml_xsd(arquivo="cancelar-0001.xml", tipo="evento")
```

Or in the visual editor (`editor/editor.html`, tab **4 · XSD Validation**): structural validation in the browser + instructions for the full validation.

## Output (redacted JSON)

```json
{
  "status": "ok",
  "arquivo": "1-layout.xml",
  "valido": false,
  "xsd_usado": "nfe_v4.00.xsd",
  "xsd_status": "ok",
  "xsd_origem": "oficial_zip_PL_010h",
  "modo": "xsd+lxml+estrutural",
  "erros": [{ "linha": 2, "mensagem": "Element ... Missing child element(s). Expected is ( ... Signature )." }],
  "avisos": ["XML nao assinado (DRAFT) — assine ... antes de transmitir."],
  "estrutural": { "raiz": "NFe", "versao": "4.00", "tpAmb": "2", "chave_mascarada": "***0104", "soma_vProd": 100.0, "vNF": 100.0, "itens_com_ibscbs": 1, "assinado": false }
}
```

- `valido` is only `true` when the XSD **and** the structural check pass.
- `xsd_origem` says whether the XSD is **official from the ZIP** or a **mirror**.
- `modo: "estrutural_apenas"` appears when the XSD is missing, with the warning `"XSD ausente, validação estrutural apenas"`. **An XSD is never invented.**
- Events 110001/110300/412140: besides the envelope (`envEvento`, mirror), the `detEvento` is validated against the corresponding official XSD (`e110001/e110300/e412140`), returned in `det_evento`.
- **Never** prints CNPJ/password — the key appears only masked (`***0104`).

## Structural check (beyond the XSD)

When the XSD exists, the structural check runs **together with it**; when it is missing, it is the only validation:

- mandatory tags (`ide`, `emit`, `dest`, `det`, `total`, `transp`, `pag`);
- `infNFe/@versao = 4.00`, `tpAmb` 1 or 2;
- access key: 44 digits + **mod-11 check digit (DV)**;
- totals: `vNF = sum of vProd`;
- `IBSCBS` present (Jan/2027 warning);
- signature present (DRAFT warning if missing);
- events: `tpEvento` in the known list; inutilization: mandatory `infInut` fields.

## Result for the sample XML (03/12/2026)

`vault/saida/1-layout.xml` (generated by the formulator corrected for the official layout):

- **Before the formulator fix:** 11 errors against the XSD (order of `ide`/`dest`/`prod`, `IBSCBS` in the old flat format, incomplete `ICMSTot`, `obsCont` without `<xTexto>`, `infCpl` out of order).
- **After the fix:** **only 1 error** — missing `<Signature>`.
- The XML is a DRAFT (unsigned): **the official XSD requires `<Signature>`**, so `valido: false` until signed. That is the correct behavior, not a validator defect. Sign with `xmlsec1`, sped-nfe or NFeWizard and validate again.

## Pitfalls of the official layout (learned while validating)

| Common error | Correct (PL 010h) |
|---|---|
| `natOp` before `cNF` in `ide` | `cUF`, **`cNF` (8 digits, digits 36–43 of the key)**, `natOp`… |
| Recipient's `IE` before `enderDest` | `xNome`, `enderDest`, `indIEDest`, `IE` |
| `xProd` without `cEAN` | `cProd`, **`cEAN` ("SEM GTIN" without a barcode)**, `xProd`… and `cEANTrib`, `uTrib`, `qTrib`, `vUnTrib` after `vProd` |
| `PISOutr` with only `CST` | `CST`, `vBC`, `pPIS`, `vPIS` (same for `COFINSOutr`: `vBC`, `pCOFINS`, `vCOFINS`) |
| Flat `IBSCBS` (`vBC`, `pIBS`, `vIBS`, `pCBS`, `vCBS`) | `CST`, `cClassTrib`, `gIBSCBS` { `vBC`, `gIBSUF` { `pIBSUF`, `vIBSUF` }, `gIBSMun` { `pIBSMun`, `vIBSMun` }, **`vIBS`**, `gCBS` { `pCBS`, `vCBS` } } |
| `ICMSTot` with only `vBC`, `vICMS`, `vProd`, `vNF` | full sequence: `vBC`, `vICMS`, `vICMSDeson`, `vFCP`, `vBCST`, `vST`, `vFCPST`, `vFCPSTRet`, `vProd`, `vFrete`, `vSeg`, `vDesc`, `vII`, `vIPI`, `vIPIDevol`, `vPIS`, `vCOFINS`, `vOutro`, `vNF` — and `vIBS`/`vCBS` do **not** go here, they go in `IBSCBSTot` |
| `IBSCBSTot` without `vCredPres` | `gIBS` { `gIBSUF` { `vDif`, `vDevTrib`, `vIBSUF` }, `gIBSMun` { `vDif`, `vDevTrib`, `vIBSMun` }, `vIBS`, `vCredPres`, `vCredPresCondSus` }, `gCBS` { `vDif`, `vDevTrib`, `vCBS`, `vCredPres`, `vCredPresCondSus` } |
| `obsCont` with loose text | `obsCont` (with `xCampo`) > `<xTexto>` |
| `infCpl` after `obsCont` in `infAdic` | order: `infAdFisco`, **`infCpl`**, `obsCont`, `obsFisco`, `procRef` |
| `dhEmi` with microseconds (`…T18:31:26.331504+00:00`) | `TDateTimeUTC`: `YYYY-MM-DDTHH:MM:SS-03:00`, no fractional seconds |
| `verProc` with more than 20 characters | 20 maximum |
| `infCpl` with an em dash `—` | `TString` only accepts up to U+00FF: use `-` |
| `ano` of the inutilization with 4 digits | `ano` has 2 digits (`26`) and the `Id` has 41 digits |

## Honest limits

- The 22 mirror XSDs are **base v4.00 without the PL 010h delta** — new fields from NTs 2026.005–008 may not be recognized by them. Only `leiauteNFe`/`nfe`/`DFeTiposBasicos` and events 110001/110300/412140 are official from the ZIP.
- Validation does not replace testing in SEFAZ homologation: an XML valid against the XSD can still be rejected by a business rule (e.g.: CST incompatible with the regime).
- `xmlsec1` is not installed in this environment: signing (and therefore transmission) depends on installing it or using sped-nfe/NFeWizard.
