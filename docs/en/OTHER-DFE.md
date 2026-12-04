# Other Electronic Fiscal Documents (DF-e)

In addition to NF-e (55), NFC-e (65) and National NFS-e, the IBS/CBS
timeline (Joint Act RFB/CGIBS 1/2025 and 4/2026) reaches 14 other documents.
This file and the MCP tool `list_other_dfe` (data in
`data/other_dfe.json`) map each one — **without inventing URLs**:
anything not verified is marked as such.

## Table

| Document | Model | Official portal | Authorization base (verified) | Status |
|---|---|---|---|---|
| CT-e | 57 | https://www.cte.fazenda.gov.br | SVRS + MG/MS/MT/PR/SP-SVSP — e.g. prod.: `https://cte.svrs.rs.gov.br/ws/CTeRecepcaoSincV4/CTeRecepcaoSincV4.asmx` | **complete** |
| CT-e OS | 67 | https://www.cte.fazenda.gov.br | Same as CT-e — `CTeRecepcaoOSV4` | **complete** |
| GTV-e | 64 | https://www.cte.fazenda.gov.br | Same as CT-e — `CTeRecepcaoGTVeV4` | **complete** |
| MDF-e | 58 | https://dfe-portal.svrs.rs.gov.br/Mdfe | SVRS (single national authorizer) — `https://mdfe.svrs.rs.gov.br/ws/MDFeRecepcaoSinc/MDFeRecepcaoSinc.asmx` | **complete** |
| BP-e (+ TM/TA) | 63 | https://dfe-portal.svrs.rs.gov.br/Bpe | SVRS + MG/MS/MT/PR/SP — `https://bpe.svrs.rs.gov.br/ws/bpeRecepcao/bpeRecepcao.asmx` | **complete** |
| NF3e | 66 | https://dfe-portal.svrs.rs.gov.br/Nf3e | SVRS + MG/MS/MT/PR — `https://nf3e.svrs.rs.gov.br/ws/nf3eRecepcaoSinc/nf3eRecepcaoSinc.asmx` | **complete** |
| NFCom | 62 | https://dfe-portal.svrs.rs.gov.br/Nfcom | SVRS + MG/MS/MT — `https://nfcom.svrs.rs.gov.br/WS/NFComRecepcao/NFComRecepcao.asmx` | **complete** |
| DC-e | 99 | https://dfe-portal.svrs.rs.gov.br/Dce | Not verified | **partial** |
| NFAg | 75 | https://dfe-portal.svrs.rs.gov.br/Nfag | Not verified | **partial** |
| NFGas | 76 | https://dfe-portal.svrs.rs.gov.br/Nfgas | Not verified | **partial** |
| NF-e ABI | 77 | https://dfe-portal.svrs.rs.gov.br/Nfabi | Not verified | **partial** |
| NFS-e Via | — | https://www.gov.br/nfse | Not verified | **not verified** |
| DeRE | — | https://www.cgibs.gov.br | Not a SEFAZ webservice (declaration) | **not verified** |
| DIR / Duimp | — | https://www.gov.br/receitafederal | Portal Único Siscomex (import) | **not verified** |

**Count: 14 documents — 7 complete, 4 partial, 3 not verified.**

## Sources monitored by hash (P1/P2, since 03/12/2026)

The 4 partial/complete families below have their SVRS pages
monitored by `scripts/local/monitorar.py` (SHA-256 of content,
`snapshots.json` + `changes.json`): **Services, Documents and Notices**
for each — 12 sources in total, from the external package's internal
`sources.json` (comparison §2/P2). No broken URL was found
in them (check: no spaces, all under `dfe-portal.svrs.rs.gov.br`).

| Family | Services | Documents | Notices |
|---|---|---|---|
| NFCom 62 | https://dfe-portal.svrs.rs.gov.br/Nfcom/Servicos | https://dfe-portal.svrs.rs.gov.br/Nfcom/Documentos | https://dfe-portal.svrs.rs.gov.br/Nfcom/Avisos |
| NF3e 66 | https://dfe-portal.svrs.rs.gov.br/Nf3e/Servicos | https://dfe-portal.svrs.rs.gov.br/Nf3e/Documentos | https://dfe-portal.svrs.rs.gov.br/Nf3e/Avisos |
| NFAg 75 | https://dfe-portal.svrs.rs.gov.br/Nfag/Servicos | https://dfe-portal.svrs.rs.gov.br/Nfag/Documentos | https://dfe-portal.svrs.rs.gov.br/Nfag/Avisos |
| NFGas 76 | https://dfe-portal.svrs.rs.gov.br/Nfgas/Servicos | https://dfe-portal.svrs.rs.gov.br/Nfgas/Documentos | https://dfe-portal.svrs.rs.gov.br/Nfgas/Avisos |

**Monitoring ≠ verifying an endpoint:** a content change on these
pages only WARNS (it goes into `data/changes.json`). The authorization
endpoints for NFAg, NFGas and NF-e ABI remain **not verified**
— do not invent a URL; check the Services page in the browser before
integrating. NFCom and NF3e already have verified endpoints (table above);
monitoring covers the notices/documents that may change NTs and
the timeline (e.g.: postponement of the RTC NTs to 14/12/2026, SVRS notices).

## Verified services (SVRS, Web Services List pages read on 03/12/2026)

- **CT-e 4.00:** `CTeRecepcaoSincV4`, `CTeRecepcaoOSV4`, `CTeRecepcaoGTVeV4`,
  `CTeRecepcaoSimpV4`, `CTeConsultaV4`, `CTeStatusServicoV4`,
  `CTeRecepcaoEventoV4`. Authorizers: MG, MS, MT, PR, SP/SVSP, SVRS.
  Other UFs authorize via SVRS or SVSP. MOC:
  `https://moc.sped.fazenda.pr.gov.br/CTe/`.
- **MDF-e 3.00:** `MDFeRecepcaoSinc` (synchronous — the asynchronous batch was
  deactivated on 30/06/2024, NT 2024.001), `MDFeConsulta`,
  `MDFeStatusServico`, `MDFeConsNaoEnc`, `MDFeDistribuicaoDFe` (1.00),
  `MDFeRecepcaoEvento`. MOC 3.00b.
- **BP-e 1.00:** `BPeRecepcao`, `BPeConsulta`, `BPeStatusServico`,
  `BPeRecepcaoEvento`, `BPeRecepcaoTM`, `BPeRecepcaoTA` (air, SVRS,
  released in production for all UFs).
- **NF3e 1.00:** `NF3eRecepcaoSinc`, `NF3eConsulta`, `NF3eStatusServico`,
  `NF3eRecepcaoEvento`. Only for electricity distributors.
- **NFCom 1.00:** `NFComRecepcao`, `NFComConsulta`, `NFComStatusServico`,
  `NFComRecepcaoEvento`. Only for telecom/communication.

WSDL = service URL + `?wsdl` (SVRS portal rule). All
authorizations use SOAP + mTLS with an ICP-Brasil certificate, as with NF-e.

## What is still needed to integrate each group

- **CT-e / MDF-e / BP-e / NF3e / NFCom:** use the library for the
  document (e.g.: `sped-cte` / `sped-mdfe` family from nfephp-org, or
  `@nfewizard/cte`), with its own layout and DACTE/DAMDFE.
  Endpoints already resolved by the `list_other_dfe` tool.
- **DC-e, NFAg, NFGas, NF-e ABI:** open the SVRS portal services page in the browser
  (`https://dfe-portal.svrs.rs.gov.br/<Dce|Nfag|Nfgas|Nfabi>/Servicos`)
  and map the webservices before integrating. NFAg/NFGas and NF-e ABI
  have NTs with production on 14/12/2026.
- **NFS-e Via, DeRE, DIR/Duimp:** do not treat as a SEFAZ webservice.
  DeRE is a declaration (CGIBS); DIR/Duimp are from the Portal Único de
  Comércio Exterior (Single Foreign Trade Portal).

## IBS/CBS timeline (Act 4/2026, as amended by Act 7/2026)

- 03/08/2026: CT-e, CT-e OS, MDF-e, GTV-e, NF3e, DC-e, NFS-e Via, BP-e
  (except air and semi-urban/metropolitan).
- 01/10/2026: NFCom, DIR, DeRE (table events).
- 15/11/2026: DeRE (monthly periodic events).
- 01/01/2027: NFAg, NFGas, Duimp, DeRE (other events).
- 01/03/2027: NF-e ABI, BP-e (semi-urban/metropolitan and air),
  NFS-e from digital platforms/software/streaming/collective transport.

Sources: Joint Act RFB/CGIBS 1/2025
(`https://normas.receita.fazenda.gov.br/sijut2consulta/link.action?idAto=148477`),
Joint Act 4/2026, MOC Online
(`https://moc.sped.fazenda.pr.gov.br/`), SVRS portal
(`https://dfe-portal.svrs.rs.gov.br/`).
