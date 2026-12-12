# Atualizacoes — ultimo check (monitoramento por hash)

Data do check: 2026-12-07
Status: **UNKNOWN**
PL local: 010h v1.03 (13/11/2026)
PL visto no portal: nao detectado
Fontes: 29 monitoradas, 19 OK, 10 com falha

## Mudancas detectadas nesta rodada
- **nfcom-avisos** (content_changed, 2026-12-07T11:59:57Z): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- **nf3e-avisos** (content_changed, 2026-12-07T11:59:57Z): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- **nfag-avisos** (content_changed, 2026-12-07T11:59:57Z): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- **nfgas-avisos** (content_changed, 2026-12-07T11:59:57Z): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.

### Identificacao do conteudo (verificado 07/12/2026 ~09:05 -03)
As 4 paginas de Avisos da SVRS receberam o mesmo aviso novo, datado de **04/12/2026** (SEFAZ Virtual RS): os ambientes de **homologacao** da SVRS para CTe, BPe, NF3e, NFCom, NFAg e NFGas foram atualizados com as definicoes publicadas em 03/12 — **NT 2026.004 v1.02** e **NT 2026.005 v1.01 (Simples Nacional)**; o visualizador de schemas tambem foi atualizado em homologacao. **Producao mantida para 14/12/2026**, conforme a publicacao. As paginas de Documentos/Servicos desses 4 documentos NAO mudaram de hash nesta rodada — nenhum link novo de NT/schema detectado nelas; nenhuma alteracao de catalogo feita (aguarda verificacao dos PDFs/XSDs). As NTs de NF-e (2026.005/006/008) nao sao citadas neste aviso novo; a data de producao delas segue 14/12 conforme o aviso de 12/11/2026.

## Ultimas mudancas registradas (data/changes.json)
- 2026-12-03T20:22:04Z — **nfag-services** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfag-docs** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfag-avisos** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfgas-services** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfgas-docs** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-03T20:22:04Z — **nfgas-avisos** (recovered): Fonte voltou a responder apos falha anterior.
- 2026-12-07T11:59:57Z — **nfcom-avisos** (content_changed): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- 2026-12-07T11:59:57Z — **nf3e-avisos** (content_changed): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- 2026-12-07T11:59:57Z — **nfag-avisos** (content_changed): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.
- 2026-12-07T11:59:57Z — **nfgas-avisos** (content_changed): Conteudo da fonte mudou desde o ultimo check — revisar antes de emitir com leiaute novo.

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
- MUDANCA detectada em nfcom-avisos: conteudo diferente do snapshot anterior.
- MUDANCA detectada em nf3e-avisos: conteudo diferente do snapshot anterior.
- MUDANCA detectada em nfag-avisos: conteudo diferente do snapshot anterior.
- MUDANCA detectada em nfgas-avisos: conteudo diferente do snapshot anterior.

## Como funciona

Cada fonte e baixada (GET publico), normalizada (espacos) e o SHA-256 do conteudo e comparado com `data/snapshots.json`. Mudanca de conteudo vira entrada em `data/changes.json` (ate 1000, com hash anterior/novo e data). Fonte que falha nao gera mudanca falsa e nao apaga o ultimo snapshot valido.
Rode semanalmente:

    python3 scripts/local/monitorar.py

ou, no MCP, a tool `check_updates` (live=true roda o monitor; live=false le o ultimo check gravado).
