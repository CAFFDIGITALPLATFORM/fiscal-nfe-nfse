# Atualizacoes — ultimo check (monitoramento por hash)

Data do check: 2026-12-14
Status: **UNKNOWN**
PL local: 010h v1.03 (13/11/2026)
PL visto no portal: nao detectado
Fontes: 29 monitoradas, 19 OK, 10 com falha

## Mudancas detectadas nesta rodada
- **nfse-docs** (content_changed, 2026-12-14T12:00:13Z): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- **nfse-api-matrix** (content_changed, 2026-12-14T12:00:13Z): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.

### Identificacao do conteudo (verificado 14/12/2026 ~09:03 -03)
As 2 paginas do Portal NFS-e (gov.br/nfse) mudaram por causa da **NT 009 da NFS-e Nacional**: a pagina de Documentacao Atual (atualizada 10/12/2026 14h43) agora mostra **dois endpoints de Producao em paralelo** — v1.01 (NT004+NT007) e **v1.02 (NT009)**, com XSD/Anexo I/Anexo II proprios de cada versao. Releases 1, 2 e 3 da NT 009 entraram em **Producao em 08/12/2026 ~20h** (Release 3 em Producao Restrita em 07/12), com **novos endpoints v2**: Sefin Nacional https://sefin.nfse.gov.br/v2/docs/index e ADN https://adn.nfse.gov.br/v2/docs/index.html, que aceitam **exclusivamente o layout 1.02**. Os endpoints atuais (SefinNacional / adn docs) seguem na transicao com o layout 1.01; descontinuacao ainda sem data (NT especifica futura). O portal recomenda adequacao dos sistemas **ate 01/01/2027**. O catalogo deste pacote ainda NAO traz NT009/v2 — nenhuma alteracao de endpoints feita nesta rodada (mudanca de catalogo so apos verificacao dos schemas/APIs v2). Fonte oficial: https://www.gov.br/nfse/pt-br/noticias/releases-1-2-e-3-em-producao

## Ultimas mudancas registradas (data/changes.json)
- 2026-12-03T20:22:04Z — **nfag-avisos** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfgas-services** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfgas-docs** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfgas-avisos** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-07T11:59:57Z — **nfcom-avisos** (content_changed): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- 2026-12-07T11:59:57Z — **nf3e-avisos** (content_changed): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- 2026-12-07T11:59:57Z — **nfag-avisos** (content_changed): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- 2026-12-07T11:59:57Z — **nfgas-avisos** (content_changed): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- 2026-12-14T12:00:13Z — **nfse-docs** (content_changed): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- 2026-12-14T12:00:13Z — **nfse-api-matrix** (content_changed): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.

## Sinais
- Fonte nfe-schemas inacessivel (https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w=): Remote end closed connection without response — check incompleto para ela.
- Fonte nfe-webservices inacessivel (https://www.nfe.fazenda.gov.br/portal/webservices.aspx): Remote end closed connection without response — check incompleto para ela.
- Fonte nfe-homologacao-portal inacessivel (https://hom.nfe.fazenda.gov.br/portal/webServices.aspx?tipoConteudo=OUC/YVNWZfo=): Remote end closed connection without response — check incompleto para ela.
- Fonte nfe-docs inacessivel (https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE=): Remote end closed connection without response — check incompleto para ela.
- Fonte nfe-notes inacessivel (https://www.nfe.fazenda.gov.br/portal/informe.aspx?ehCTG=false&page=0&pagesize=30): Remote end closed connection without response — check incompleto para ela.
- MUDANCA detectada em nfse-docs: conteudo diferente do snapshot anterior.
- MUDANCA detectada em nfse-api-matrix: conteudo diferente do snapshot anterior.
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
