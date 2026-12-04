# Atualizacoes — ultimo check (monitoramento por hash)

> **Idioma:** o resumo gerado pelo monitoramento (`resumo`, `sinais`, `recomendacao` em `data/last_check.json` e `data/changes.json`) é registrado sempre em português, qualquer que seja o idioma escolhido — é o registro histórico do check. As mensagens do próprio `monitorar.py` e do MCP seguem o idioma escolhido (`FISCAL_LANG`).

Data do check: 2026-12-03
Status: **UNKNOWN**
PL local: 010h v1.03 (13/11/2026)
PL visto no portal: nao detectado
Fontes: 29 monitoradas, 19 OK, 10 com falha

## Ultimas mudancas registradas (data/changes.json)
- 2026-12-03T20:22:04Z — **svrs-nfe-servicos** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nf3e-services** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nf3e-docs** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nf3e-avisos** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfag-services** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfag-docs** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfag-avisos** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfgas-services** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfgas-docs** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfgas-avisos** (recovered): Fonte voltou a responder apos falha anterior.

## Sinais
- Fonte nfe-schemas inacessivel (https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w=): Remote end closed connection without response — check incompleto para ela.
- Fonte nfe-webservices inacessivel (https://www.nfe.fazenda.gov.br/portal/webservices.aspx): Remote end closed connection without response — check incompleto para ela.
- Fonte nfe-homologacao-portal inacessivel (https://hom.nfe.fazenda.gov.br/portal/webServices.aspx?tipoConteudo=OUC/YVNWZfo=): Remote end closed connection without response — check incompleto para ela.
- Fonte nfe-docs inacessivel (https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE=): Remote end closed connection without response — check incompleto para ela.
- Fonte nfe-notes inacessivel (https://www.nfe.fazenda.gov.br/portal/informe.aspx?ehCTG=false&page=0&pagesize=30): Remote end closed connection without response — check incompleto para ela.
- Fonte sefin-docs inacessivel (https://sefin.nfse.gov.br/SefinNacional/docs/index): Remote end closed connection without response — check incompleto para ela.
- Fonte sefin-docs-restrita inacessivel (https://sefin.producaorestrita.nfse.gov.br/API/SefinNacional/docs/index): Remote end closed connection without response — check incompleto para ela.
- Fonte adn-docs inacessivel (https://adn.nfse.gov.br/docs/index.html): Remote end closed connection without response — check incompleto para ela.
- Fonte adn-docs-restrita inacessivel (https://adn.producaorestrita.nfse.gov.br/docs/index.html): Remote end closed connection without response — check incompleto para ela.
- Fonte cte-notes inacessivel (https://www.cte.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=Y0nErnoZpsg=): Remote end closed connection without response — check incompleto para ela.

## Como funciona

Cada fonte e baixada (GET publico), normalizada (espacos) e o SHA-256 do conteudo e comparado com `data/snapshots.json`. Mudanca de conteudo vira entrada em `data/changes.json` (ate 1000, com hash anterior/novo e data). Fonte que falha nao gera mudanca falsa e nao apaga o ultimo snapshot valido.
Rode semanalmente:

    python3 scripts/local/monitorar.py

ou, no MCP, a tool `check_updates` (live=true roda o monitor; live=false le o ultimo check gravado).
