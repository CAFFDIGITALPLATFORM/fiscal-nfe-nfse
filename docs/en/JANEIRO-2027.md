# January/2027 — Tax Reform (IBS/CBS) in NF-e / NFC-e / NFS-e

> Timeline of the Consumption Tax Reform (LC 214/2025). Dates and obligations change by joint act and technical note: re-run --check-updates weekly. Nothing here replaces reading the applicable act/technical note.

## Legal basis

- Complementary Law 214/2025 (consumption tax reform; art. 60 requires DF-e with IBS/CBS; art. 112 of the regulations)
- Joint Act RFB/CGIBS 4/2026, of 30/07/2026 (original mandatory timeline)
- Joint Act RFB/CGIBS 7/2026, of 11/11/2026, published in the DOU on 13/11/2026 (amends Act 4/2026)
- CGSN Resolution 190/2026 and CGSN Resolution 191/2026 (Simples Nacional in the National Issuer)
- Joint Technical Act RFB/CGIBS 10/2026 (NTs 2026.005 to 2026.008, PL_010h package)
- NT 2023.002 (end of asynchronous NF-e/NFC-e and end of inutilização)

## Rates

- 2026 test: IBS 0.1% + CBS 0.9% — Test rates in 2026 (LC 214/2025, arts. 343 and 346). In 2026 there is no actual collection for those who meet the ancillary obligations (art. 348, paragraph 1).
- IBS 2027-2028: 0.1%
- **CBS 2027: a_confirmar** — THE CBS RATE FOR 2027 IS TO BE SET BY THE SENATE BY 15/12/2026. DO NOT HARD-CODE ANY VALUE IN THIS PACKAGE: field 'cbs_2027' = 'a_confirmar'. Re-run --check-updates after the decision and update this field.

## Milestones

| Date | Milestone | Detail |
|---|---|---|
| 03/08/2026 | NF-e/NFC-e with IBS/CBS (standard regime / Lucro Presumido and Real) | IBS/CBS highlighting mandatory on NF-e and NFC-e since 03/08/2026 (Act 4/2026). |
| 01/09/2023 | MEI only via the National Issuer (NFS-e) | MEI issues NFS-e only via the National Issuer since 01/09/2023. |
| 01/10/2026 | General NFS-e with IBS/CBS | NFS-e for services in general (LC 116/2003 list) with IBS/CBS since 01/10/2026. |
| 01/11/2026 | Simples ME/EPP only via the National Issuer (NFS-e) | Simples Nacional ME and EPP issue NFS-e only via the National Issuer (Res. CGSN 191/2026). The competence period is the key to the NFS-e, not the typing date. |
| 16/11/2026 | Production: NT 2025.002-RTC (v1.50/v1.52/v1.53) and NT 2026.007 | SVRS notice of 12/11/2026 kept 16/11/2026 for NT 2025.002-RTC and for NT 2026.007 (NF-e model 55 without IE, via SVRS). |
| 01/12/2026 | Remaining documents with IBS/CBS (standard regime) | Other DF-e with IBS/CBS since 01/12/2026, except cases postponed by Act 7/2026 to 01/01/2027 and 01/03/2027. |
| 14/12/2026 | Production: NTs 2026.002 v1.11, 2026.005, 2026.006 and 2026.008 (PL_010h) | SVRS notice of 12/11/2026 postponed from 16/11 to 14/12/2026 the production of NTs 2026.005, 2026.006 v1.01 and 2026.008 v1.00/v1.01. On the same date, NT 2026.002 v1.11 activates three validation rules (I08-180, BA02-35, VC02-40; rejections 375/679) barring outbound NF-e from referencing NFC-e, CF-e-SAT or DANFE Simplificado Tipo 2, except complementary/return notes. |
| 01/01/2027 | CBS starts being actually charged; PIS/Cofins end (Lucro Presumido/Real and Standard Regime) | From 01/01/2027 CBS is effectively charged and PIS/Cofins end for Lucro Presumido/Real and Standard Regime. IBS stays at 0.1% in 2027-2028. |
| 01/01/2027 | Simples NFS-e with IBS/CBS | Simples Nacional NFS-e with IBS/CBS since 01/01/2027 (cases in items 'd' to 'h' of item III of Act 7/2026). |
| 01/01/2027 | NFS-e: intangible goods, condominiums and leases | NFS-e for intangible goods, condominium charges and leases/lending/leasing of movable and immovable property since 01/01/2027. Also: individual IBS/CBS taxpayers, NFAg and NFGas. |
| 01/01/2027 | NFS-e: adequacy to layout 1.02 (NT009) on the v2 endpoints | NT 009 of the National NFS-e (layout v1.02) in production since 08/12/2026 on the new Sefin and ADN v2 endpoints, which accept only layout 1.02. Current endpoints remain in transition with layout 1.01 (NT004+NT007), discontinuation with no date yet; the portal recommends system adequacy by 01/01/2027. |
| 02/02/2027 | Selective Tax begins (only some products) | Start of the Selective Tax on 02/02/2027, restricted to some products. Exact scope to be confirmed in the IS regulation. |
| 01/03/2027 | Simples NF-e and NFC-e on sales of goods with IBS/CBS | Postponed from 01/01/2027 to 01/03/2027 by Act 7/2026. Includes other documents and Simples cases in items 'a' to 'c'. |
| 01/03/2027 | NFS-e from digital platforms, software, streaming and municipal collective transport | Digital platforms (art. 22, paragraph 1, LC 214/2025), services under subitems 1.03 (processing/hosting), 1.05 (software licensing) and 1.09 (internet content/streaming) of LC 116/2003, and municipal collective transport (subitem 16.01). |
| 01/03/2027 | NF-e ABI and BP-e (metro/air) | NF-e for Alienação de Bens Imóveis (model 77) and BP-e for semi-urban/metropolitan and air transport since 01/03/2027. |

## PL 010h v1.03 NTs

- **NT 2026.002 v1.11** — Barred referencing — production 14/12/2026 — rules: I08-180 (rejection 375: NF-e with CFOP 5.929/6.929 referencing an NFC-e in refNFe), BA02-35 (rejection 679: outbound NF-e, except complementary/return, referencing NFC-e 65, CF-e-SAT 59 or NF-e with DANFE Simplificado Tipo 2 tpImp=6) and VC02-40 (rejection 679: same bar in DFeReferenciado, except complementary, return and debit notes 03/04). No layout/schema change (PL_010h v1.03 already covers refNFe/DFeReferenciado). Practical guidance: if an NFC-e was issued and the customer asks for an NF-e, cancel the NFC-e within the deadline and issue the NF-e with no reference. Basis: Ajuste SINIEF 32/2025, deadline per Ajuste SINIEF 29/2026.
- **NT 2026.005** — Simples Nacional in the Tax Reform — production 14/12/2026 — fields: tpRegimeIBSCBS, cAtivSN, gTribSN — event: 412140 — Event 412140 as per the requirement received; confirm the code in the NT text before implementing.
- **NT 2026.006** — Split Payment - DF-e/payment linkage — production 14/12/2026 — fields: YC group — event: 110300 Vinculação Pagamento (as per the requirement received; confirm the code in the NT text) — Schema in production on 14/12/2026, optional use; Split Payment effectively in force in 2027. There is no withholding/operational requirement in 2026.
- **NT 2026.007** — NF-e model 55 without IE (taxpayer exclusively under IBS/CBS) — production 16/11/2026 — fields: LCC-RFB and CCC validation — Issuance exclusively via SVRS. Does not apply to NFC-e. DIVERGENCE: the requirement received said 'production 14/12/2026 (except 006 on 16/11/2026)'; the SVRS notice of 12/11/2026 (confirmed by research) kept 16/11/2026 for NT 2026.007 and postponed 005/006/008 to 14/12/2026. The SVRS notice date stands.
- **NT 2026.008** — Net product value — production 14/12/2026 — fields: vUnComLiq, vProdLiq, vProdLiqTot — Changes the composition of vProd vs vItem. NT 2026.004 v1.01 brings the net value to CT-e, BP-e, NF3e, NFAg, NFCom and NFGas (production 14/12/2026).

## National NFS-e — rules

- MEI only issues via the National Issuer since 01/09/2023.
- Simples Nacional ME/EPP only issue via the National Issuer since 01/11/2026 (Res. CGSN 191/2026).
- The competence period of the NFS-e is the key, not the typing date.
- Simples NFS-e with IBS/CBS since 01/01/2027; other Simples cases since 01/03/2027.

## Previous timeline (summary)

- NF-e/NFC-e with IBS/CBS since 03/08/2026 (standard regime)
- General NFS-e with IBS/CBS since 01/10/2026
- Remaining DF-e since 01/12/2026
- Test rate in 2026: IBS 0.1% + CBS 0.9%

## January/2027 divergences (check at the source)

- NT 2026.006 vs 2026.007: the requirement received assigned 16/11/2026 to '006'; the SVRS notice of 12/11/2026 (research of 03/12/2026) indicates 16/11/2026 for NT 2026.007 and 14/12/2026 for 005/006/008. This package follows the SVRS notice and marks the divergence.
- Event 110300 (NT 2026.006) and event 412140 (NT 2026.005): codes as per the requirement received; confirm in the official text of each NT before implementing.
- Selective Tax on 02/02/2027 ('only some products'): date and scope as per the requirement received; not independently verified in this session.
- CBS rate in 2027: a_confirmar (Senate by 15/12/2026). Any value circulating before that is speculation.

## Verification sources

- https://cgibs.gov.br/upload/arquivos/202611/13061456-ato-conjunto-7-rfb-cgibs-alteracao-ato-4.pdf
- https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w=
- https://dfe-portal.svrs.rs.gov.br/Nfe/Servicos
