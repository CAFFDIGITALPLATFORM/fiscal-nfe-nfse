# Updates — latest check (hash monitoring)

> **Language:** the monitoring-generated summary (`resumo`, `sinais`, `recomendacao` in `data/last_check.json` and `data/changes.json`) is always recorded in Portuguese, whatever language is selected — it is the historical check record. The `monitorar.py` and MCP messages themselves follow the selected language (`FISCAL_LANG`).

Check date: 2026-12-03
Status: **UNKNOWN**
Local PL: 010h v1.03 (13/11/2026)
PL seen on the portal: not detected
Sources: 29 monitored, 19 OK, 10 failed

## Latest recorded changes (data/changes.json)
- 2026-12-03T20:22:04Z — **svrs-nfe-servicos** (recovered): Source responding again after a previous failure.
- 2026-12-03T20:22:04Z — **nf3e-services** (recovered): Source responding again after a previous failure.
- 2026-12-03T20:22:04Z — **nf3e-docs** (recovered): Source responding again after a previous failure.
- 2026-12-03T20:22:04Z — **nf3e-avisos** (recovered): Source responding again after a previous failure.
- 2026-12-03T20:22:04Z — **nfag-services** (recovered): Source responding again after a previous failure.
- 2026-12-03T20:22:04Z — **nfag-docs** (recovered): Source responding again after a previous failure.
- 2026-12-03T20:22:04Z — **nfag-avisos** (recovered): Source responding again after a previous failure.
- 2026-12-03T20:22:04Z — **nfgas-services** (recovered): Source responding again after a previous failure.
- 2026-12-03T20:22:04Z — **nfgas-docs** (recovered): Source responding again after a previous failure.
- 2026-12-03T20:22:04Z — **nfgas-avisos** (recovered): Source responding again after a previous failure.

## Signals
- Source nfe-schemas unreachable (https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w=): Remote end closed connection without response — check incomplete for it.
- Source nfe-webservices unreachable (https://www.nfe.fazenda.gov.br/portal/webservices.aspx): Remote end closed connection without response — check incomplete for it.
- Source nfe-homologacao-portal unreachable (https://hom.nfe.fazenda.gov.br/portal/webServices.aspx?tipoConteudo=OUC/YVNWZfo=): Remote end closed connection without response — check incomplete for it.
- Source nfe-docs unreachable (https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE=): Remote end closed connection without response — check incomplete for it.
- Source nfe-notes unreachable (https://www.nfe.fazenda.gov.br/portal/informe.aspx?ehCTG=false&page=0&pagesize=30): Remote end closed connection without response — check incomplete for it.
- Source sefin-docs unreachable (https://sefin.nfse.gov.br/SefinNacional/docs/index): Remote end closed connection without response — check incomplete for it.
- Source sefin-docs-restrita unreachable (https://sefin.producaorestrita.nfse.gov.br/API/SefinNacional/docs/index): Remote end closed connection without response — check incomplete for it.
- Source adn-docs unreachable (https://adn.nfse.gov.br/docs/index.html): Remote end closed connection without response — check incomplete for it.
- Source adn-docs-restrita unreachable (https://adn.producaorestrita.nfse.gov.br/docs/index.html): Remote end closed connection without response — check incomplete for it.
- Source cte-notes unreachable (https://www.cte.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=Y0nErnoZpsg=): Remote end closed connection without response — check incomplete for it.

## How it works

Each source is downloaded (public GET), normalized (whitespace) and the SHA-256 of its content is compared with `data/snapshots.json`. A content change becomes an entry in `data/changes.json` (up to 1000, with previous/new hash and date). A source that fails does not generate a false change and does not erase the last valid snapshot.
Run weekly:

    python3 scripts/local/monitorar.py

or, in the MCP, the `check_updates` tool (live=true runs the monitor; live=false reads the last recorded check).
