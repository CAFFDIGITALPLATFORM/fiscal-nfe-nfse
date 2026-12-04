# NF-e / NFC-e / National NFS-e Endpoints

Generated on: 2026-12-03 | fiscal-nfe-nfse package v1.0.0 | NF-e version 4.00

> Read-only/information only. No endpoint here transmits a fiscal note.
> Always test in homologation (tpAmb=2) before production (tpAmb=1).

## Verification status

NF-e/NFC-e data extracted from the sped-nfe files wsnfe_4.00_mod55.xml and wsnfe_4.00_mod65.xml (raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/) on 03/12/2026 and checked against dfe-portal.svrs.rs.gov.br/Nfe/Servicos and portal.fazenda.sp.gov.br. Browser corrections (Chrome, 03/12/2026, read-only) incorporated. Library versions (sped-nfe 5.2.11, NFeWizard 2.0.0) are those in the reports received and were NOT re-verified in this session: live checking diverged (VERSION.txt = 5.0.x-dev; package.json on main = 0.1.2; npm.io indicates 1.1.5/2.10.0). CLI commands for nfse-emissor-go to be confirmed in the repository (README on the main branch returned 404 in this session).

## Browser corrections (03/12/2026, Chrome, read-only)

- listaSubMenu.aspx?Id=VOYEgBgD3iU= is NOT a webservices list: it is the 'Outros DF-e' submenu (NF3e, NF-e ABI, NFAg, NFCom, NFGas).
- listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE= is the 'Manuais' list (11 manuals); main one: Manual de Orientação do Contribuinte, 26/06/2025.
- XML Schemas (tipoConteudo=BMPFMBoln3w=): 134 packages. Current version confirmed: Pacote de Liberação Nº 010h v1.03, 13/11/2026, download https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo= . Previous: 010g v1.02 (10/10/2026), 010f v1.01 (04/09/2026). In testing: 011a to 011k v1.00 (10/11/2026). PL_010h v1.03 is NO longer 'to be confirmed'.
- webservices.aspx (Relação de Serviços Web): production only, 15 authorizers, 96 rows, all 4.00 except AN DistribuicaoDFe 1.00. 7 standard services; exceptions: SVAN and SVC-AN with 6 (without ConsultaCadastro), SVC-RS with 5 (without Inutilizacao and without ConsultaCadastro), AN with 2 (DistribuicaoDFe https://www1.nfe.fazenda.gov.br/NFeDistribuicaoDFe/NFeDistribuicaoDFe.asmx and RecepcaoEvento https://www.nfe.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx).
- dfe-portal.svrs.rs.gov.br/Nfe/Servicos: production + homologation, 12 authorizers x 2 environments, 160 rows. WSDL = URL + ?wsdl. ConsultaCadastro missing for AM, MG and SVAN in both environments, and missing for RS/SVRS in homologation (present in production at https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx).

## XML Schemas (PL)

- **Current (confirmed): Pacote de Liberação Nº 010h v1.03, 13/11/2026** — download: https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo=
- Previous: 010g v1.02, 10/10/2026
- Previous: 010f v1.01, 04/09/2026
- In testing: 011a to 011k v1.00, 10/11/2026 — in testing, do not use in production
- Total packages listed on the portal: 134
- Main manual: Manual de Orientação do Contribuinte, 26/06/2025

## Alerts

- **[high] SVC-AN-descontinuada**: SVC-AN (SVCAN) in production discontinued on 11/02/2025; use SVAN as contingency. SVC-AN URLs are kept in this package only for homologation/historical reference — DO NOT use in production.
- **[high] DANFSe-suspenso**: DANFSe API suspended on 03/08/2026 (NT 008/2026). Generate the DANFSe locally.
- **[medium] NT-2023-002-fim-servicos**: NT 2023.002 announces the end of NFeRetAutorizacao and NFeInutilizacao (migration to synchronous authorization and new flows). Follow the NT timeline before removing use of these services.
- **[info] PL-010h-confirmado**: Pacote de Liberação Nº 010h v1.03 (13/11/2026) is the current schemas version, confirmed via browser on 03/12/2026. The previous alert ('PL_010h to be confirmed') is RESOLVED.
- **[high] homologacao-primeiro**: Always test in homologation (tpAmb=2) before production (tpAmb=1). A note in homologation has no fiscal value.
- **[medium] consulta-cadastro-ausente**: NFeConsultaCadastro does not exist for AM, MG and SVAN (both environments) nor for RS/SVRS in homologation. Do not call this service in those cases.
- **[info] simples-nacional-nfse**: Since 01/11/2026, Simples Nacional ME and EPP issue NFS-e via the National Issuer (Res. CGSN 191/2026).

## NF-e model 55 — services (7)

| Service | SOAP Method | Operation | Version | Description |
|---|---|---|---|---|
| NFeAutorizacao | nfeAutorizacaoLote | NFeAutorizacao4 | 4.00 | Authorization of an NF-e/NFC-e batch (synchronous or asynchronous sending, indSinc). |
| NFeRetAutorizacao | nfeRetAutorizacaoLote | NFeRetAutorizacao4 | 4.00 | Batch authorization return (query by receipt). |
| NFeConsultaProtocolo | nfeConsultaNF | NFeConsultaProtocolo4 | 4.00 | NF-e/NFC-e query by access key (protocol). |
| NFeInutilizacao | nfeInutilizacaoNF | NFeInutilizacao4 | 4.00 | Inutilização of NF-e/NFC-e numbering. |
| NFeStatusServico | nfeStatusServicoNF | NFeStatusServico4 | 4.00 | Query of the authorizing SEFAZ service status. |
| NFeConsultaCadastro | consultaCadastro | CadConsultaCadastro4 | 2.00 | Taxpayer registration query (CNPJ/CPF/IE). Not all authorizers offer it. |
| NFeRecepcaoEvento | nfeRecepcaoEvento | NFeRecepcaoEvento4 | 1.00 | Event reception (cancellation, CC-e, manifestation, EPEC). |

Extra services of the National Environment (AN): DistribuicaoDFe (1.01 in wsnfe / 1.00 on the portal — divergence noted), ConsultaDest, DownloadNF, RecepcaoEPEC (EPEC, event 110140).

Service count per authorizer (portal webservices.aspx): standard 7; SVAN and SVC-AN 6 (without ConsultaCadastro); SVC-RS 5 (without Inutilizacao and without ConsultaCadastro); AN 2 in the portal list (DistribuicaoDFe and RecepcaoEvento).

ConsultaCadastro missing for AM, MG and SVAN (both environments) and for RS/SVRS in homologation (present in production at https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx). In wsnfe those entries exist with an empty URL (null in this package).

## NF-e model 55 — URLs by authorizer

WSDL = URL + `?wsdl`. `null` = service not offered by that authorizer/environment.

### AM

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.am.gov.br/services2/services/NfeAutorizacao4 |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.am.gov.br/services2/services/NfeConsulta4 |
| NfeInutilizacao (4.00) | https://nfe.sefaz.am.gov.br/services2/services/NfeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.am.gov.br/services2/services/NfeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefaz.am.gov.br/services2/services/NfeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefaz.am.gov.br/services2/services/RecepcaoEvento4 |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://homnfe.sefaz.am.gov.br/services2/services/NfeAutorizacao4 |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://homnfe.sefaz.am.gov.br/services2/services/NfeConsulta4 |
| NfeInutilizacao (4.00) | https://homnfe.sefaz.am.gov.br/services2/services/NfeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://homnfe.sefaz.am.gov.br/services2/services/NfeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://homnfe.sefaz.am.gov.br/services2/services/NfeStatusServico4 |
| RecepcaoEvento (1.00) | https://homnfe.sefaz.am.gov.br/services2/services/RecepcaoEvento4 |

### AN

**production**

| Service | URL |
|---|---|
| NfeConsultaDest (1.01) | https://www.nfe.fazenda.gov.br/NFeConsultaDest/NFeConsultaDest.asmx |
| NfeDistribuicaoDFe (1.01) | https://www1.nfe.fazenda.gov.br/NFeDistribuicaoDFe/NFeDistribuicaoDFe.asmx |
| NfeDownloadNF (4.00) | https://www.nfe.fazenda.gov.br/NfeDownloadNF/NfeDownloadNF.asmx |
| RecepcaoEPEC (4.00) | https://www.nfe.fazenda.gov.br/RecepcaoEvento/RecepcaoEvento.asmx |
| RecepcaoEvento (1.00) | https://www.nfe.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

**homologation**

| Service | URL |
|---|---|
| NfeConsultaDest (1.01) | https://hom.nfe.fazenda.gov.br/NFeConsultaDest/NFeConsultaDest.asmx |
| NfeDistribuicaoDFe (1.01) | https://hom1.nfe.fazenda.gov.br/NFeDistribuicaoDFe/NFeDistribuicaoDFe.asmx |
| NfeDownloadNF (4.00) | https://hom.nfe.fazenda.gov.br/NfeDownloadNF/NfeDownloadNF.asmx |
| RecepcaoEPEC (4.00) | https://hom.nfe.fazenda.gov.br/RecepcaoEvento/RecepcaoEvento.asmx |
| RecepcaoEvento (1.00) | https://hom1.nfe.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

### BA

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://nfe.sefaz.ba.gov.br/webservices/CadConsultaCadastro4/CadConsultaCadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://hnfe.sefaz.ba.gov.br/webservices/CadConsultaCadastro4/CadConsultaCadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

### GO

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.sefaz.go.gov.br/nfe/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4 |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://homolog.sefaz.go.gov.br/nfe/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4 |

### MG

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeRecepcaoEvento4 |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeRecepcaoEvento4 |

### MS

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.ms.gov.br/ws/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.sefaz.ms.gov.br/ws/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfe.sefaz.ms.gov.br/ws/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.ms.gov.br/ws/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefaz.ms.gov.br/ws/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4 |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://hom.nfe.sefaz.ms.gov.br/ws/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4 |

### MT

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeConsulta4 |
| NfeInutilizacao (4.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/RecepcaoEvento4 |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeConsulta4 |
| NfeInutilizacao (4.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeStatusServico4 |
| RecepcaoEvento (1.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/RecepcaoEvento4 |

### PE

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeRecepcaoEvento4 |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeRecepcaoEvento4 |

### PR

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefa.pr.gov.br/nfe/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.sefa.pr.gov.br/nfe/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.sefa.pr.gov.br/nfe/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfe.sefa.pr.gov.br/nfe/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefa.pr.gov.br/nfe/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefa.pr.gov.br/nfe/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefa.pr.gov.br/nfe/NFeRecepcaoEvento4 |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeRecepcaoEvento4 |

### RS

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

### SP

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.fazenda.sp.gov.br/ws/nfeautorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://nfe.fazenda.sp.gov.br/ws/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.fazenda.sp.gov.br/ws/nfeconsultaprotocolo4.asmx |
| NfeInutilizacao (4.00) | https://nfe.fazenda.sp.gov.br/ws/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.fazenda.sp.gov.br/ws/nferetautorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.fazenda.sp.gov.br/ws/nfestatusservico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.fazenda.sp.gov.br/ws/nferecepcaoevento4.asmx |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeautorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeconsultaprotocolo4.asmx |
| NfeInutilizacao (4.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nferetautorizacao4.asmx |
| NfeStatusServico (4.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nfestatusservico4.asmx |
| RecepcaoEvento (1.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nferecepcaoevento4.asmx |

### SVAN

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

### SVC-AN

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

### SVC-RS

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

### SVCAN

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

### SVCRS

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

### SVRS

**production**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

**homologation**

| Service | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad-homologacao.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

## NFC-e model 65 — URLs by authorizer

Same 7 services as NF-e. Total URLs (mod65): 170. Some authorizers also include NfeConsultaQR and CscNFCe (see data/endpoints.json).

### AC

**production**: NfeConsultaQR=http://www.sefaznet.ac.gov.br/nfce/qrcode

**homologation**: NfeConsultaQR=http://www.hml.sefaznet.ac.gov.br/nfce/qrcode

### AL

**production**: NfeConsultaQR=http://nfce.sefaz.al.gov.br/QRCode/consultarNFCe.jsp

**homologation**: NfeConsultaQR=http://nfce.sefaz.al.gov.br/QRCode/consultarNFCe.jsp

### AM

**production**: CscNFCe=https://nfce.sefaz.am.gov.br/nfce-services/services/CscNFCe; NfeAutorizacao=https://nfce.sefaz.am.gov.br/nfce-services/services/NfeAutorizacao4; NfeConsultaProtocolo=https://nfce.sefaz.am.gov.br/nfce-services/services/NfeConsulta4; NfeConsultaQR=https://sistemas.sefaz.am.gov.br/nfceweb/consultarNFCe.jsp; NfeInutilizacao=https://nfce.sefaz.am.gov.br/nfce-services/services/NfeInutilizacao4; NfeRetAutorizacao=https://nfce.sefaz.am.gov.br/nfce-services/services/NfeRetAutorizacao4; NfeStatusServico=https://nfce.sefaz.am.gov.br/nfce-services/services/NfeStatusServico4; RecepcaoEvento=https://nfce.sefaz.am.gov.br/nfce-services/services/RecepcaoEvento4

**homologation**: CscNFCe=https://homnfce.sefaz.am.gov.br/nfce-services/services/CscNFCe; NfeAutorizacao=https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeAutorizacao4; NfeConsultaProtocolo=https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeConsulta4; NfeConsultaQR=https://sistemas.sefaz.am.gov.br/nfceweb-hom/consultarNFCe.jsp; NfeInutilizacao=https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeInutilizacao4; NfeRetAutorizacao=https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeRetAutorizacao4; NfeStatusServico=https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeStatusServico4; RecepcaoEvento=https://homnfce.sefaz.am.gov.br/nfce-services/services/RecepcaoEvento4

### AP

**production**: NfeConsultaQR=https://www.sefaz.ap.gov.br/nfce/nfcep.php

**homologation**: NfeConsultaQR=https://www.sefaz.ap.gov.br/nfcehml/nfce.php

### BA

**production**: NfeConsultaQR=http://nfe.sefaz.ba.gov.br/servicos/nfce/qrcode.aspx

**homologation**: NfeConsultaQR=http://hnfe.sefaz.ba.gov.br/servicos/nfce/qrcode.aspx

### CE

**production**: NfeConsultaQR=http://nfce.sefaz.ce.gov.br/pages/ShowNFCe.html

**homologation**: NfeConsultaQR=http://nfceh.sefaz.ce.gov.br/pages/ShowNFCe.html

### DF

**production**: NfeConsultaQR=http://www.fazenda.df.gov.br/nfce/qrcode

**homologation**: NfeConsultaQR=http://dec.fazenda.df.gov.br/ConsultarNFCe.aspx

### ES

**production**: NfeConsultaQR=http://app.sefaz.es.gov.br/ConsultaNFCe/qrcode.aspx

**homologation**: NfeConsultaQR=http://homologacao.sefaz.es.gov.br/ConsultaNFCe/qrcode.aspx

### GO

**production**: CscNFCe=https://nfe.sefaz.go.gov.br/nfe/services/v2/CscNFCe; NfeAutorizacao=https://nfe.sefaz.go.gov.br/nfe/services/NFeAutorizacao4; NfeConsultaProtocolo=https://nfe.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4; NfeConsultaQR=https://nfeweb.sefaz.go.gov.br/nfeweb/sites/nfce/danfeNFCe; NfeInutilizacao=https://nfe.sefaz.go.gov.br/nfe/services/NFeInutilizacao4; NfeRetAutorizacao=https://nfe.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4; NfeStatusServico=https://nfe.sefaz.go.gov.br/nfe/services/NFeStatusServico4; RecepcaoEvento=https://nfe.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4

**homologation**: CscNFCe=https://homolog.sefaz.go.gov.br/nfe/services/v2/CscNFCe; NfeAutorizacao=https://homolog.sefaz.go.gov.br/nfe/services/NFeAutorizacao4; NfeConsultaProtocolo=https://homolog.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4; NfeConsultaQR=https://nfewebhomolog.sefaz.go.gov.br/nfeweb/sites/nfce/danfeNFCe; NfeInutilizacao=https://homolog.sefaz.go.gov.br/nfe/services/NFeInutilizacao4; NfeRetAutorizacao=https://homolog.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4; NfeStatusServico=https://homolog.sefaz.go.gov.br/nfe/services/NFeStatusServico4; RecepcaoEvento=https://homolog.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4

### MA

**production**: NfeConsultaQR=http://www.nfce.sefaz.ma.gov.br/portal/consultarNFCe.jsp

**homologation**: NfeConsultaQR=http://www.hom.nfce.sefaz.ma.gov.br/portal/consultarNFCe.jsp

### MG

**production**: NfeAutorizacao=https://nfce.fazenda.mg.gov.br/nfce/services/NFeAutorizacao4; NfeConsultaProtocolo=https://nfce.fazenda.mg.gov.br/nfce/services/NFeConsultaProtocolo4; NfeConsultaQR=https://portalsped.fazenda.mg.gov.br/portalnfce/sistema/qrcode.xhtml; NfeInutilizacao=https://nfce.fazenda.mg.gov.br/nfce/services/NFeInutilizacao4; NfeRetAutorizacao=https://nfce.fazenda.mg.gov.br/nfce/services/NFeRetAutorizacao4; NfeStatusServico=https://nfce.fazenda.mg.gov.br/nfce/services/NFeStatusServico4; RecepcaoEvento=https://nfce.fazenda.mg.gov.br/nfce/services/NFeRecepcaoEvento4

**homologation**: NfeAutorizacao=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeAutorizacao4; NfeConsultaProtocolo=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeConsultaProtocolo4; NfeConsultaQR=https://portalsped.fazenda.mg.gov.br/portalnfce/sistema/qrcode.xhtml; NfeInutilizacao=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeInutilizacao4; NfeRetAutorizacao=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeRetAutorizacao4; NfeStatusServico=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeStatusServico4; RecepcaoEvento=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeRecepcaoEvento4

### MS

**production**: NfeAutorizacao=https://nfce.sefaz.ms.gov.br/ws/NFeAutorizacao4; NfeConsultaProtocolo=https://nfce.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4; NfeConsultaQR=http://www.dfe.ms.gov.br/nfce/qrcode; NfeInutilizacao=https://nfce.sefaz.ms.gov.br/ws/NFeInutilizacao4; NfeRetAutorizacao=https://nfce.sefaz.ms.gov.br/ws/NFeRetAutorizacao4; NfeStatusServico=https://nfce.sefaz.ms.gov.br/ws/NFeStatusServico4; RecepcaoEvento=https://nfce.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4

**homologation**: NfeAutorizacao=https://hom.nfce.sefaz.ms.gov.br/ws/NFeAutorizacao4; NfeConsultaProtocolo=https://hom.nfce.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4; NfeConsultaQR=http://www.dfe.ms.gov.br/nfce/qrcode; NfeInutilizacao=https://hom.nfce.sefaz.ms.gov.br/ws/NFeInutilizacao4; NfeRetAutorizacao=https://hom.nfce.sefaz.ms.gov.br/ws/NFeRetAutorizacao4; NfeStatusServico=https://hom.nfce.sefaz.ms.gov.br/ws/NFeStatusServico4; RecepcaoEvento=https://hom.nfce.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4

### MT

**production**: NfeAutorizacao=https://nfce.sefaz.mt.gov.br/nfcews/services/NfeAutorizacao4; NfeConsultaProtocolo=https://nfce.sefaz.mt.gov.br/nfcews/services/NfeConsulta4; NfeConsultaQR=http://www.sefaz.mt.gov.br/nfce/consultanfce; NfeInutilizacao=https://nfce.sefaz.mt.gov.br/nfcews/services/NfeInutilizacao4; NfeRetAutorizacao=https://nfce.sefaz.mt.gov.br/nfcews/services/NfeRetAutorizacao4; NfeStatusServico=https://nfce.sefaz.mt.gov.br/nfcews/services/NfeStatusServico4; RecepcaoEvento=https://nfce.sefaz.mt.gov.br/nfcews/services/RecepcaoEvento4

**homologation**: NfeAutorizacao=https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeAutorizacao4; NfeConsultaProtocolo=https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeConsulta4; NfeConsultaQR=http://homologacao.sefaz.mt.gov.br/nfce/consultanfce; NfeInutilizacao=https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeInutilizacao4; NfeRetAutorizacao=https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeRetAutorizacao4; NfeStatusServico=https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeStatusServico4; RecepcaoEvento=https://homologacao.sefaz.mt.gov.br/nfcews/services/RecepcaoEvento4

### PA

**production**: NfeConsultaQR=https://appnfc.sefa.pa.gov.br/portal/view/consultas/nfce/nfceForm.seam

**homologation**: NfeConsultaQR=https://appnfc.sefa.pa.gov.br/portal-homologacao/view/consultas/nfce/nfceForm.seam

### PB

**production**: NfeConsultaQR=http://www.sefaz.pb.gov.br/nfce

**homologation**: NfeConsultaQR=http://www.sefaz.pb.gov.br/nfcehom

### PE

**production**: NfeConsultaQR=http://nfce.sefaz.pe.gov.br/nfce/consulta

**homologation**: NfeConsultaQR=http://nfcehomolog.sefaz.pe.gov.br/nfce/consulta

### PI

**production**: NfeConsultaQR=http://www.sefaz.pi.gov.br/nfce/qrcode

**homologation**: NfeConsultaQR=http://www.sefaz.pi.gov.br/nfce/qrcode

### PR

**production**: NfeAutorizacao=https://nfce.sefa.pr.gov.br/nfce/NFeAutorizacao4; NfeConsultaProtocolo=https://nfce.sefa.pr.gov.br/nfce/NFeConsultaProtocolo4; NfeConsultaQR=http://www.fazenda.pr.gov.br/nfce/qrcode; NfeInutilizacao=https://nfce.sefa.pr.gov.br/nfce/NFeInutilizacao4; NfeRetAutorizacao=https://nfce.sefa.pr.gov.br/nfce/NFeRetAutorizacao4; NfeStatusServico=https://nfce.sefa.pr.gov.br/nfce/NFeStatusServico4; RecepcaoEvento=https://nfce.sefa.pr.gov.br/nfce/NFeRecepcaoEvento4

**homologation**: NfeAutorizacao=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeAutorizacao4; NfeConsultaProtocolo=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeConsultaProtocolo4; NfeConsultaQR=http://www.fazenda.pr.gov.br/nfce/qrcode; NfeInutilizacao=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeInutilizacao4; NfeRetAutorizacao=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeRetAutorizacao4; NfeStatusServico=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeStatusServico4; RecepcaoEvento=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeRecepcaoEvento4

### RJ

**production**: NfeConsultaQR=https://consultadfe.fazenda.rj.gov.br/consultaNFCe/QRCode

**homologation**: NfeConsultaQR=http://www4.fazenda.rj.gov.br/consultaNFCe/QRCode

### RN

**production**: NfeConsultaQR=http://nfce.set.rn.gov.br/consultarNFCe.aspx

**homologation**: NfeConsultaQR=http://hom.nfce.set.rn.gov.br/consultarNFCe.aspx

### RO

**production**: NfeConsultaQR=http://www.nfce.sefin.ro.gov.br/consultanfce/consulta.jsp

**homologation**: NfeConsultaQR=http://www.nfce.sefin.ro.gov.br/consultanfce/consulta.jsp

### RR

**production**: NfeConsultaQR=https://www.sefaz.rr.gov.br/servlet/qrcode

**homologation**: NfeConsultaQR=http://200.174.88.103:8080/nfce/servlet/qrcode

### RS

**production**: NfeAutorizacao=https://nfce.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://nfce.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx; NfeConsultaQR=https://www.sefaz.rs.gov.br/NFCE/NFCE-COM.aspx; NfeInutilizacao=https://nfce.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx; NfeRetAutorizacao=https://nfce.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx; NfeStatusServico=https://nfce.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx; RecepcaoEvento=https://nfce.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx

**homologation**: NfeAutorizacao=https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx; NfeConsultaQR=https://www.sefaz.rs.gov.br/NFCE/NFCE-COM.aspx; NfeInutilizacao=https://nfce-homologacao.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx; NfeRetAutorizacao=https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx; NfeStatusServico=https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx; RecepcaoEvento=https://nfce-homologacao.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx

### SC

**production**: NfeConsultaQR=https://sat.sef.sc.gov.br/nfce/consulta

**homologation**: NfeConsultaQR=https://hom.sat.sef.sc.gov.br/nfce/consulta

### SE

**production**: NfeConsultaQR=http://www.nfce.se.gov.br/nfce/qrcode

**homologation**: NfeConsultaQR=http://www.hom.nfe.se.gov.br/nfce/qrcode

### SP

**production**: EPECStatusServico=https://nfce.epec.fazenda.sp.gov.br/EPECws/EPECStatusServico.asmx; NfeAutorizacao=https://nfce.fazenda.sp.gov.br/ws/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://nfce.fazenda.sp.gov.br/ws/NFeConsultaProtocolo4.asmx; NfeConsultaQR=https://www.nfce.fazenda.sp.gov.br/qrcode; NfeInutilizacao=https://nfce.fazenda.sp.gov.br/ws/NFeInutilizacao4.asmx; NfeRetAutorizacao=https://nfce.fazenda.sp.gov.br/ws/NFeRetAutorizacao4.asmx; NfeStatusServico=https://nfce.fazenda.sp.gov.br/ws/NFeStatusServico4.asmx; RecepcaoEPEC=https://nfce.epec.fazenda.sp.gov.br/EPECws/RecepcaoEPEC.asmx; RecepcaoEvento=https://nfce.fazenda.sp.gov.br/ws/NFeRecepcaoEvento4.asmx

**homologation**: EPECStatusServico=https://homologacao.nfce.epec.fazenda.sp.gov.br/EPECws/EPECStatusServico.asmx; NfeAutorizacao=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeConsultaProtocolo4.asmx; NfeConsultaQR=https://www.homologacao.nfce.fazenda.sp.gov.br/qrcode; NfeInutilizacao=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeInutilizacao4.asmx; NfeRetAutorizacao=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeRetAutorizacao4.asmx; NfeStatusServico=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeStatusServico4.asmx; RecepcaoEPEC=https://homologacao.nfce.epec.fazenda.sp.gov.br/EPECws/RecepcaoEPEC.asmx; RecepcaoEvento=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeRecepcaoEvento4.asmx

### SVRS

**production**: NfeAutorizacao=https://nfce.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://nfce.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx; NfeInutilizacao=https://nfce.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx; NfeRetAutorizacao=https://nfce.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx; NfeStatusServico=https://nfce.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx; RecepcaoEvento=https://nfce.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx

**homologation**: NfeAutorizacao=https://nfce-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://nfce-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx; NfeInutilizacao=https://nfce-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx; NfeRetAutorizacao=https://nfce-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx; NfeStatusServico=https://nfce-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx; RecepcaoEvento=https://nfce-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx

### TO

**production**: NfeConsultaQR=http://www.sefaz.to.gov.br/nfce/qrcode

**homologation**: NfeConsultaQR=http://homologacao.sefaz.to.gov.br/nfce/qrcode

## NF-e events

- **110110** Carta de Correção Eletrônica (CC-e): Corrects NF-e data without changing fiscal values.
- **110111** NF-e Cancellation: Cancels an authorized NF-e (legal deadline).
- **210200** Recipient Manifestation - Ciência da Emissão: Recipient declares awareness of the issuance.
- **210210** Recipient Manifestation - Confirmação da Operação: Recipient confirms the operation.
- **210220** Recipient Manifestation - Desconhecimento da Operação: Recipient does not recognize the operation.
- **210240** Recipient Manifestation - Operação não Realizada: Recipient declares the operation was not carried out.
- **110140** EPEC - Evento Prévio de Emissão em Contingência: Prior event in contingency (via AN/RecepcaoEPEC).

## National NFS-e — REST API

- SEFIN production: https://sefin.nfse.gov.br/SefinNacional
- SEFIN restricted production (tests): https://sefin.producaorestrita.nfse.gov.br/SefinNacional
- ADN production: https://adn.nfse.gov.br
- ADN restricted production: https://adn.producaorestrita.nfse.gov.br
- ADN taxpayers production: https://adn.nfse.gov.br/contribuintes

| Method | Path | Base | Description |
|---|---|---|---|
| POST | `/nfse` | sefin | Synchronous NFS-e generation from the DPS (receives DPS, validates business rules, returns NFS-e or rejection). |
| GET | `/nfse/{chaveAcesso}` | sefin | NFS-e query by access key (50 positions). |
| GET | `/dps/{id}` | sefin | Retrieves the NFS-e access key from the DPS identifier (IBGE municipality 7 + registration type 1 + registration 14 + series 5 + number 15). Only valid for DPS issued by the National System. |
| HEAD | `/dps/{id}` | sefin | Reports whether a note has already been generated for that DPS (without returning the key). |
| POST | `/nfse/{chaveAcesso}/eventos` | sefin | Records an event linked to an NFS-e (cancellation, fiscal analysis, etc.). |
| GET | `/nfse/{chaveAcesso}/eventos` | sefin | Lists events linked to an NFS-e by access key. |
| GET | `/nfse/{chaveAcesso}/eventos/{tipoEvento}` | sefin | Lists events of one type linked to an NFS-e. |
| GET | `/nfse/{chaveAcesso}/eventos/{tipoEvento}/{numSeqEvento}` | sefin | Queries a specific event by type and sequence. |
| GET | `/parametros_municipais/{codigoMunicipio}/convenio` | sefin/adn | Queries a municipality's agreement parameters. (Municipal parameters migrated from SEFIN to ADN: adn.nfse.gov.br/parametrizacao — check in the Swagger.) |
| GET | `/parametros_municipais/{codigoMunicipio}/{codigoServico}` | sefin/adn | Parameters/rate of a municipality by service code. |
| GET | `/parametros_municipais/{codigoMunicipio}/{cpfCnpj}` | sefin/adn | Parameters/benefits of a municipality by taxpayer (CPF/CNPJ). |
| GET | `/contribuintes/DFe/{NSU}` | adn_contribuintes | DF-e distribution by NSU (issuer, recipient or intermediary). ADN APIs Guide v1.0, 12/02/2026. Equivalent form in the Swagger: GET /DFe/{NSU} under the /contribuintes base. |
| GET | `/contribuintes/NFSe/{chaveAcesso}/Eventos` | adn_contribuintes | Events linked to an NFS-e by access key (ADN). |

NFS-e events: 101101 cancellation; 101103 fiscal analysis. Others (105102 onwards) to be confirmed in the SEFIN Swagger.

DANFSe: the DANFSe generation API was suspended on 03/08/2026 (NT 008/2026 v1.02, 14/07/2026). The DANFSe is now generated locally by the issuing system, in the national layout of NT 008.

## Authentication

- NF-e/NFC-e: SOAP 1.2 + mTLS — ICP-Brasil A1 digital certificate (.pfx/.p12 file with password). A3 (token/card) is not supported directly by the libs (sped-nfe, NFeWizard) — it requires the token vendor's middleware. OAuth: none. API key: none.
- National NFS-e: REST + mTLS — ICP-Brasil A1 or A3 certificate, with the holder's CNPJ or CPF. OAuth: none. API key: none.

## Divergences (do not invent: check at the source before using)

- Library versions: sped-nfe 5.2.11 and NFeWizard 2.0.0 (reports received) vs. live check on 03/12/2026 (VERSION.txt 5.0.x-dev; package.json on main 0.1.2; npm.io 1.1.5 / metrics 2.10.0). Use the version installed via composer/npm and check the changelog; do not pin a version without verifying.
- NFeDistribuicaoDFe: version 1.00 in the portal's webservices.aspx list vs. 1.01 in sped-nfe's wsnfe. Check the WSDL.
- AN in the portal list: 2 services; in sped-nfe's wsnfe: 5 entries. The portal list (webservices.aspx) is production only and may omit AN services.
- ADN taxpayers: GET /contribuintes/DFe/{NSU} (mission form) vs. GET /DFe/{NSU} under the /contribuintes base (ADN Guide form). They are the same route; check in the Swagger.
- CLI commands for nfse-emissor-go (issue/query/cancel): in the report received, but the README on the main branch returned 404 in this session — to be confirmed in the repository.
- ConsultaCadastro in SVRS-homologation: sped-nfe's wsnfe brings a URL (https://cad-homologacao.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx), but the SVRS portal (browser, 03/12/2026) indicates the service as missing in homologation. The MCP resolve_endpoint returns the wsnfe URL WITH a divergence warning — check the SVRS portal before using.
- PL_010h v1.03 schemas: pending item RESOLVED by the browser on 03/12/2026 (confirmed). Only reading the schemas themselves (the package's .zip file) remains pending, which requires downloading via browser — the script downloads only the indexes/lists, not the package content.

## Pending items (browser)

- Download and read the content of Release Package 010h v1.03 (XSD schemas) — the browser confirmed existence and the link, but the .zip content was not inspected in this session. To complete: download https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo= and re-run scripts/collect_endpoints.py with the XSDs.

## Sources (verbatim URLs)

- **National NF-e Portal - Web Services List (webservices.aspx)** — https://www.nfe.fazenda.gov.br/portal/webservices.aspx — Production only, 15 authorizers, 96 rows, all 4.00 except AN DistribuicaoDFe 1.00 (browser correction, 03/12/2026).
- **National NF-e Portal - Outros DF-e submenu** — https://www.nfe.fazenda.gov.br/portal/listaSubMenu.aspx?Id=VOYEgBgD3iU= — CORRECTION: NOT a webservices list. It is the 'Outros DF-e' submenu (NF3e, NF-e ABI, NFAg, NFCom, NFGas).
- **National NF-e Portal - Manuals** — https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE= — CORRECTION: 'Manuais' list, 11 manuals. Main: Manual de Orientação do Contribuinte, 26/06/2025.
- **National NF-e Portal - XML Schemas** — https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w= — 134 schema packages. Pacote de Liberação Nº 010h v1.03, 13/11/2026 (current version confirmed). Download: https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo= . Previous: 010g v1.02 10/10/2026, 010f v1.01 04/09/2026. In testing: 011a to 011k v1.00, 10/11/2026.
- **sped-nfe - wsnfe_4.00_mod55.xml** — https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/wsnfe_4.00_mod55.xml — Primary source of NF-e model 55 URLs.
- **sped-nfe - wsnfe_4.00_mod65.xml** — https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/wsnfe_4.00_mod65.xml — Primary source of NFC-e model 65 URLs.
- **sped-nfe - autorizadores.json** — https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/autorizadores.json — UF -> authorizer map by model.
- **sped-nfe - repository** — https://github.com/nfephp-org/sped-nfe — PHP library. Version 5.2.11 per report received (not re-verified).
- **SVRS Portal - Services** — https://dfe-portal.svrs.rs.gov.br/Nfe/Servicos — Production + homologation, 12 authorizers x 2 environments, 160 rows. WSDL = URL + ?wsdl.
- **SEFAZ SP - Web Services URLs** — https://portal.fazenda.sp.gov.br/servicos/nfe/Paginas/URL-WEBSERVICES.aspx — SP production and homologation URLs, 4.00.
- **NFeWizard - repository** — https://github.com/nfewizard-org/nfewizard-io — Node.js/TypeScript library. Version 2.0.0 per report received (not re-verified; package.json on main indicated 0.1.2 in this session). Docs: https://nfewizard-org.github.io/
- **nfse-emissor-go - repository** — https://github.com/edusouza/nfse-emissor-go — NFS-e issuer in Go. Confirmed via pkg.go.dev/github.com/edusouza/nfse-emissor-go/internal/domain. README on main returned 404 in this session; CLI commands to be confirmed.
- **gov.br NFS-e Portal - Technical documentation** — https://www.gov.br/nfse/pt-br — Current Documentation (Production), Technical Documentation (Homologation/tests) and APIs - Restricted Prod. and Production. Public Issuer Manual (API) v1.2, Oct/2025; ADN APIs Guide v1.0, 12/02/2026.
- **SEFIN Nacional - Production Swagger** — https://sefin.nfse.gov.br/SefinNacional/docs/index — Issuing API Swagger (SEFIN Nacional).
- **SEFIN Nacional - Restricted production Swagger** — https://sefin.producaorestrita.nfse.gov.br/API/SefinNacional/docs/index — Issuing API Swagger in the test environment.
- **ADN Contribuintes - Production Swagger** — https://adn.nfse.gov.br/contribuintes/docs/index.html — Taxpayer Distribution API Swagger.
- **ADN Contribuintes - Restricted production Swagger** — https://adn.producaorestrita.nfse.gov.br/contribuintes/docs/index.html — Taxpayer Distribution API Swagger in tests.
