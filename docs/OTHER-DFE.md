# Outros Documentos Fiscais Eletrônicos (DF-e)

Além de NF-e (55), NFC-e (65) e NFS-e Nacional, o cronograma IBS/CBS
(Ato Conjunto RFB/CGIBS 1/2025 e 4/2026) alcança outros 14 documentos.
Este arquivo e a tool MCP `list_other_dfe` (dados em
`data/other_dfe.json`) mapeiam cada um — **sem inventar URL**:
o que não foi verificado está marcado como tal.

## Tabela

| Documento | Modelo | Portal oficial | Base de autorização (verificada) | Status |
|---|---|---|---|---|
| CT-e | 57 | https://www.cte.fazenda.gov.br | SVRS + MG/MS/MT/PR/SP-SVSP — ex. prod.: `https://cte.svrs.rs.gov.br/ws/CTeRecepcaoSincV4/CTeRecepcaoSincV4.asmx` | **completo** |
| CT-e OS | 67 | https://www.cte.fazenda.gov.br | Idem CT-e — `CTeRecepcaoOSV4` | **completo** |
| GTV-e | 64 | https://www.cte.fazenda.gov.br | Idem CT-e — `CTeRecepcaoGTVeV4` | **completo** |
| MDF-e | 58 | https://dfe-portal.svrs.rs.gov.br/Mdfe | SVRS (autorizador nacional único) — `https://mdfe.svrs.rs.gov.br/ws/MDFeRecepcaoSinc/MDFeRecepcaoSinc.asmx` | **completo** |
| BP-e (+ TM/TA) | 63 | https://dfe-portal.svrs.rs.gov.br/Bpe | SVRS + MG/MS/MT/PR/SP — `https://bpe.svrs.rs.gov.br/ws/bpeRecepcao/bpeRecepcao.asmx` | **completo** |
| NF3e | 66 | https://dfe-portal.svrs.rs.gov.br/Nf3e | SVRS + MG/MS/MT/PR — `https://nf3e.svrs.rs.gov.br/ws/nf3eRecepcaoSinc/nf3eRecepcaoSinc.asmx` | **completo** |
| NFCom | 62 | https://dfe-portal.svrs.rs.gov.br/Nfcom | SVRS + MG/MS/MT — `https://nfcom.svrs.rs.gov.br/WS/NFComRecepcao/NFComRecepcao.asmx` | **completo** |
| DC-e | 99 | https://dfe-portal.svrs.rs.gov.br/Dce | Não verificada | **parcial** |
| NFAg | 75 | https://dfe-portal.svrs.rs.gov.br/Nfag | Não verificada | **parcial** |
| NFGas | 76 | https://dfe-portal.svrs.rs.gov.br/Nfgas | Não verificada | **parcial** |
| NF-e ABI | 77 | https://dfe-portal.svrs.rs.gov.br/Nfabi | Não verificada | **parcial** |
| NFS-e Via | — | https://www.gov.br/nfse | Não verificada | **não verificado** |
| DeRE | — | https://www.cgibs.gov.br | Não é webservice SEFAZ (declaração) | **não verificado** |
| DIR / Duimp | — | https://www.gov.br/receitafederal | Portal Único Siscomex (importação) | **não verificado** |

**Contagem: 14 documentos — 7 completos, 4 parciais, 3 não verificados.**

## Fontes monitoradas por hash (P1/P2, desde 03/12/2026)

As 4 famílias parciais/completas abaixo têm suas páginas SVRS
monitoradas por `scripts/local/monitorar.py` (SHA-256 do conteúdo,
`snapshots.json` + `changes.json`): **Serviços, Documentos e Avisos**
de cada uma — 12 fontes no total, vindas do `sources.json` interno do
pacote externo (comparação §2/P2). Nenhuma URL quebrada foi encontrada
nelas (checagem: sem espaços, todas sob `dfe-portal.svrs.rs.gov.br`).

| Família | Servicos | Documentos | Avisos |
|---|---|---|---|
| NFCom 62 | https://dfe-portal.svrs.rs.gov.br/Nfcom/Servicos | https://dfe-portal.svrs.rs.gov.br/Nfcom/Documentos | https://dfe-portal.svrs.rs.gov.br/Nfcom/Avisos |
| NF3e 66 | https://dfe-portal.svrs.rs.gov.br/Nf3e/Servicos | https://dfe-portal.svrs.rs.gov.br/Nf3e/Documentos | https://dfe-portal.svrs.rs.gov.br/Nf3e/Avisos |
| NFAg 75 | https://dfe-portal.svrs.rs.gov.br/Nfag/Servicos | https://dfe-portal.svrs.rs.gov.br/Nfag/Documentos | https://dfe-portal.svrs.rs.gov.br/Nfag/Avisos |
| NFGas 76 | https://dfe-portal.svrs.rs.gov.br/Nfgas/Servicos | https://dfe-portal.svrs.rs.gov.br/Nfgas/Documentos | https://dfe-portal.svrs.rs.gov.br/Nfgas/Avisos |

**Monitorar ≠ verificar endpoint:** a mudança de conteúdo dessas
páginas só AVISA (entra em `data/changes.json`). Os endpoints de
autorização de NFAg, NFGas e NF-e ABI continuam **não verificados**
— não inventar URL; conferir a página de Serviços no navegador antes
de integrar. NFCom e NF3e já têm endpoints verificados (tabela acima);
o monitoramento cobre os avisos/documentos que podem mudar NTs e
cronograma (ex.: adiamento das NTs RTC para 14/12/2026, avisos SVRS).

## Serviços verificados (SVRS, páginas de Relação de Serviços Web lidas em 03/12/2026)

- **CT-e 4.00:** `CTeRecepcaoSincV4`, `CTeRecepcaoOSV4`, `CTeRecepcaoGTVeV4`,
  `CTeRecepcaoSimpV4`, `CTeConsultaV4`, `CTeStatusServicoV4`,
  `CTeRecepcaoEventoV4`. Autorizadores: MG, MS, MT, PR, SP/SVSP, SVRS.
  Demais UFs autorizam via SVRS ou SVSP. MOC:
  `https://moc.sped.fazenda.pr.gov.br/CTe/`.
- **MDF-e 3.00:** `MDFeRecepcaoSinc` (síncrono — o lote assíncrono foi
  desativado em 30/06/2024, NT 2024.001), `MDFeConsulta`,
  `MDFeStatusServico`, `MDFeConsNaoEnc`, `MDFeDistribuicaoDFe` (1.00),
  `MDFeRecepcaoEvento`. MOC 3.00b.
- **BP-e 1.00:** `BPeRecepcao`, `BPeConsulta`, `BPeStatusServico`,
  `BPeRecepcaoEvento`, `BPeRecepcaoTM`, `BPeRecepcaoTA` (aéreo, SVRS,
  liberado em produção para todas as UFs).
- **NF3e 1.00:** `NF3eRecepcaoSinc`, `NF3eConsulta`, `NF3eStatusServico`,
  `NF3eRecepcaoEvento`. Só para distribuidoras de energia elétrica.
- **NFCom 1.00:** `NFComRecepcao`, `NFComConsulta`, `NFComStatusServico`,
  `NFComRecepcaoEvento`. Só para telecom/comunicação.

WSDL = URL do serviço + `?wsdl` (regra do portal SVRS). Todas as
autorizações usam SOAP + mTLS com certificado ICP-Brasil, como na NF-e.

## O que falta para integrar cada grupo

- **CT-e / MDF-e / BP-e / NF3e / NFCom:** usar a biblioteca do
  documento (ex.: família `sped-cte` / `sped-mdfe` do nfephp-org, ou
  `@nfewizard/cte`), com leiaute e DANFE/DACTE/DAMDFE próprios.
  Endpoints já resolvidos pela tool `list_other_dfe`.
- **DC-e, NFAg, NFGas, NF-e ABI:** abrir a página de serviços do
  portal SVRS no navegador
  (`https://dfe-portal.svrs.rs.gov.br/<Dce|Nfag|Nfgas|Nfabi>/Servicos`)
  e mapear os webservices antes de integrar. NFAg/NFGas e NF-e ABI
  têm NTs com produção em 14/12/2026.
- **NFS-e Via, DeRE, DIR/Duimp:** não tratar como webservice SEFAZ.
  DeRE é declaração (CGIBS); DIR/Duimp são do Portal Único de
  Comércio Exterior.

## Cronograma IBS/CBS (Ato 4/2026, com as alterações do Ato 7/2026)

- 03/08/2026: CT-e, CT-e OS, MDF-e, GTV-e, NF3e, DC-e, NFS-e Via, BP-e
  (exceto aéreo e semiurbano/metropolitano).
- 01/10/2026: NFCom, DIR, DeRE (eventos de tabela).
- 15/11/2026: DeRE (eventos periódicos mensais).
- 01/01/2027: NFAg, NFGas, Duimp, DeRE (demais eventos).
- 01/03/2027: NF-e ABI, BP-e (semiurbano/metropolitano e aéreo),
  NFS-e de plataformas digitais/software/streaming/transporte coletivo.

Fontes: Ato Conjunto RFB/CGIBS 1/2025
(`https://normas.receita.fazenda.gov.br/sijut2consulta/link.action?idAto=148477`),
Ato Conjunto 4/2026, MOC Online
(`https://moc.sped.fazenda.pr.gov.br/`), portal SVRS
(`https://dfe-portal.svrs.rs.gov.br/`).
