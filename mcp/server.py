#!/usr/bin/env python3

# -*- coding: utf-8 -*-
# Bilingual user-facing strings (PT default, EN via FISCAL_LANG=en).
# PT is the source language; EN translations live in _TR below.
# Machine values (JSON keys, status codes, SEFAZ field names, URLs,
# CLI flags) are intentionally NOT translated.
import os as _os
_LANG = _os.environ.get("FISCAL_LANG", "pt").strip().lower().replace("_", "-")
_LANG = "en" if _LANG.startswith("en") else "pt"
_TR = {'): rode a tool emitir_checklist com modelo=': '): run the emitir_checklist tool with modelo=', ', confira homologacao (tpAmb=2) primeiro, certificado A1 valido e schemas PL_010h v1.03. Este pacote E um emissor completo: o MCP orquestra a emissao e os scripts locais (layout_formulator, sign_nfe, send_nfe, send_nfse) geram, assinam e transmitem — em homologacao por padrao; producao exige terminal local com --producao-confirmada. O usuario interage pelo servidor emissor localhost (http://127.0.0.1:8765) ou por vault/entrada/.\n\nApoie o projeto: ': ', check homologation (tpAmb=2) first, a valid A1 certificate and PL_010h v1.03 schemas. This package IS a full issuer: the MCP orchestrates issuance and the local scripts (layout_formulator, sign_nfe, send_nfe, send_nfse) generate, sign and transmit — in homologation by default; production requires the local terminal with --producao-confirmada. The user interacts through the localhost issuer server (http://127.0.0.1:8765) or via vault/entrada/.\n\nSupport the project: ', "// Cancelamento NF-e (tpEvento 110111) — NFeWizard (TypeScript).\n// xJust 15-255, nProt obrigatorio, prazo 24h apos a autorizacao.\nimport NFeWizard from 'nfewizard-io';\nconst nfeWizard = new NFeWizard();\nawait nfeWizard.NFE_LoadEnvironment({ config: { /* certificado local, ambiente: 2 */ } });\nconst resp = await nfeWizard.NFE_RecepcaoEvento({\n  chNFe: 'CHAVE-DE-44-DIGITOS',\n  tpEvento: '110111',\n  nProt: 'PROTOCOLO-DE-AUTORIZACAO',\n  xJust: 'Cancelamento por erro de digitacao no valor',\n});\n// Confira cStat=135 (evento registrado) no retorno.\n": "// NF-e cancellation (tpEvento 110111) — NFeWizard (TypeScript).\n// xJust 15-255, nProt mandatory, 24h deadline after authorization.\nimport NFeWizard from 'nfewizard-io';\nconst nfeWizard = new NFeWizard();\nawait nfeWizard.NFE_LoadEnvironment({ config: { /* local certificate, environment: 2 */ } });\nconst resp = await nfeWizard.NFE_RecepcaoEvento({\n  chNFe: 'CHAVE-DE-44-DIGITOS',\n  tpEvento: '110111',\n  nProt: 'PROTOCOLO-DE-AUTORIZACAO',\n  xJust: 'Cancellation due to a typo in the amount',\n});\n// Check cStat=135 (event registered) in the return.\n", "// Carta de Correcao (tpEvento 110110) — NFeWizard (TypeScript).\n// xCorrecao 15-1000, max. 20 CC-e por NF-e. NAO corrige base/aliquota/\n// quantidade/valor/destinatario.\nimport NFeWizard from 'nfewizard-io';\nconst nfeWizard = new NFeWizard();\nawait nfeWizard.NFE_LoadEnvironment({ config: { /* certificado local, ambiente: 2 */ } });\nconst resp = await nfeWizard.NFE_RecepcaoEvento({\n  chNFe: 'CHAVE-DE-44-DIGITOS',\n  tpEvento: '110110',\n  xCorrecao: 'Correcao do endereco do destinatario, sem alterar valores fiscais.',\n});\n// Confira cStat=135 (evento registrado) no retorno.\n": "// Correction Letter (tpEvento 110110) — NFeWizard (TypeScript).\n// xCorrecao 15-1000, max. 20 CC-e per NF-e. Does NOT correct basis/rate/\n// quantity/value/recipient.\nimport NFeWizard from 'nfewizard-io';\nconst nfeWizard = new NFeWizard();\nawait nfeWizard.NFE_LoadEnvironment({ config: { /* local certificate, environment: 2 */ } });\nconst resp = await nfeWizard.NFE_RecepcaoEvento({\n  chNFe: 'CHAVE-DE-44-DIGITOS',\n  tpEvento: '110110',\n  xCorrecao: 'Correction of the recipient address, without changing fiscal values.',\n});\n// Check cStat=135 (event registered) in the return.\n", "// Inutilizacao de numeracao — servico proprio NFeInutilizacao (NAO e evento).\n// nSerie, nIni, nFin, xJust 15-255, ano. Homologacao primeiro (ambiente: 2).\nimport NFeWizard from 'nfewizard-io';\nconst nfeWizard = new NFeWizard();\nawait nfeWizard.NFE_LoadEnvironment({ config: { /* certificado local, ambiente: 2 */ } });\n// NFeWizard nao expoe inutilizacao diretamente (ate 2.0.0): use o servico\n// NFeInutilizacao via SOAP com o certificado local, ou sped-nfe (PHP).\n// Parametros: nSerie=1, nNFIni=10, nNFFin=12, ano=2026,\n// xJust='Numeracao nao utilizada em homologacao, sem valor fiscal'.\n// Confira cStat=102 (inutilizacao homologada) no retorno.\n": "// Numbering void — dedicated NFeInutilizacao service (NOT an event).\n// nSerie, nIni, nFin, xJust 15-255, year. Homologation first (environment: 2).\nimport NFeWizard from 'nfewizard-io';\nconst nfeWizard = new NFeWizard();\nawait nfeWizard.NFE_LoadEnvironment({ config: { /* local certificate, environment: 2 */ } });\n// NFeWizard does not expose voiding directly (up to 2.0.0): use the\n// NFeInutilizacao service via SOAP with the local certificate, or sped-nfe (PHP).\n// Parameters: nSerie=1, nNFIni=10, nNFFin=12, ano=2026,\n// xJust='Numbering not used in homologation, no fiscal value'.\n// Check cStat=102 (void approved) in the return.\n", '1. Homologacao primeiro (tpAmb=2): emita em homologacao e confira o retorno antes de qualquer nota em producao.': '1. Homologation first (tpAmb=2): issue in homologation and check the return before any production note.', '10. NFS-e: desde 01/11/2026, ME/EPP do Simples Nacional emitem pelo Emissor Nacional (Res. CGSN 191/2026).': '10. NFS-e: since 01/11/2026, Simples Nacional ME/EPP issue via the National Issuer (Res. CGSN 191/2026).', '2. Certificado digital ICP-Brasil A1 valido (NF-e/NFC-e/NFS-e). A3 nao e suportado diretamente pelas libs — exige middleware do token.': '2. Valid ICP-Brasil A1 digital certificate (NF-e/NFC-e/NFS-e). A3 is not directly supported by the libs — it requires the token middleware.', '3. Schemas no Pacote de Liberacao Nº 010h v1.03 (13/11/2026) — versao corrente confirmada.': '3. Schemas in Release Package No. 010h v1.03 (13/11/2026) — confirmed current version.', '4. Manual de Orientacao do Contribuinte (26/06/2025) e NTs aplicaveis ao seu caso.': '4. Taxpayer Guidance Manual (26/06/2025) and the NTs applicable to your case.', '5. Resolver o endpoint certo por UF + ambiente + modelo (tool resolve_endpoint) — nao fixar URL na mao.': '5. Resolve the right endpoint by UF + environment + model (tool resolve_endpoint) — do not hard-code the URL by hand.', '55 = NF-e, 65 = NFC-e. Omita para listar ambos.': '55 = NF-e, 65 = NFC-e. Omit to list both.', '6. Assinar o XML (XMLDSig) e guardar XML autorizado + protocolo.': '6. Sign the XML (XMLDSig) and keep the authorized XML + protocol.', '7. Alertas: SVC-AN em producao descontinuada em 11/02/2025 (usar SVAN); DANFSe via API suspenso em 03/08/2026 (gerar localmente); NT 2023.002 anuncia o fim de NFeRetAutorizacao e NFeInutilizacao.': '7. Alerts: SVC-AN in production discontinued on 11/02/2025 (use SVAN); DANFSe via API suspended on 03/08/2026 (generate locally); NT 2023.002 announces the end of NFeRetAutorizacao and NFeInutilizacao.', '8. NF-e: lote com indSinc conforme o fluxo; consultar recibo com NFeRetAutorizacao quando assincrono.': '8. NF-e: batch with indSinc per the flow; query the receipt with NFeRetAutorizacao when asynchronous.', '8. NFC-e: CSC/token cadastrado na SEFAZ; QR Code conforme leiaute.': '8. NFC-e: CSC/token registered with SEFAZ; QR Code per the layout.', '8. NFS-e: montar a DPS, assinar, compactar em GZip + Base64 e enviar com POST /nfse a SEFIN Nacional (producao restrita primeiro).': '8. NFS-e: build the DPS, sign it, compress in GZip + Base64 and send with POST /nfse to National SEFIN (restricted production first).', '9. NF-e: eventos (cancelamento 110111, CC-e 110110) via NFeRecepcaoEvento.': '9. NF-e: events (cancellation 110111, CC-e 110110) via NFeRecepcaoEvento.', '9. NFS-e: consultar com GET /nfse/{chaveAcesso}; eventos com POST /nfse/{chaveAcesso}/eventos (cancelamento 101101).': '9. NFS-e: query with GET /nfse/{chaveAcesso}; events with POST /nfse/{chaveAcesso}/eventos (cancellation 101101).', "<?php\n// Cancelamento NF-e (tpEvento 110111) — sped-nfe (PHP).\n// xJust 15-255, nProt obrigatorio, prazo 24h apos a autorizacao.\n// Homologacao primeiro (tpAmb=2). Certificado lido LOCALMENTE.\nrequire 'vendor/autoload.php';\nuse NFePHP\\NFe\\Tools;\n$tools = new Tools($configJson, $certificado); // $configJson com tpAmb=2\n$chNFe = 'CHAVE-DE-44-DIGITOS';\n$nProt = 'PROTOCOLO-DE-AUTORIZACAO';\n$xJust = 'Cancelamento por erro de digitacao no valor';\n$resp = $tools->sefazCancela($chNFe, $nProt, $xJust);\n// $resp: XML de retorno (retEnvEvento). Confira cStat=135 (evento registrado).\n": "<?php\n// NF-e cancellation (tpEvento 110111) — sped-nfe (PHP).\n// xJust 15-255, nProt mandatory, 24h deadline after authorization.\n// Homologation first (tpAmb=2). Certificate read LOCALLY.\nrequire 'vendor/autoload.php';\nuse NFePHP\\NFe\\Tools;\n$tools = new Tools($configJson, $certificado); // $configJson com tpAmb=2\n$chNFe = 'CHAVE-DE-44-DIGITOS';\n$nProt = 'PROTOCOLO-DE-AUTORIZACAO';\n$xJust = 'Cancellation due to a typo in the amount';\n$resp = $tools->sefazCancela($chNFe, $nProt, $xJust);\n// $resp: return XML (retEnvEvento). Check cStat=135 (event registered).\n", "<?php\n// Carta de Correcao (tpEvento 110110) — sped-nfe (PHP).\n// xCorrecao 15-1000, max. 20 CC-e por NF-e. NAO corrige base/aliquota/\n// quantidade/valor/destinatario. xCondUso e texto fixo do leiaute.\nrequire 'vendor/autoload.php';\nuse NFePHP\\NFe\\Tools;\n$tools = new Tools($configJson, $certificado); // tpAmb=2 em homologacao\n$chNFe = 'CHAVE-DE-44-DIGITOS';\n$xCorrecao = 'Correcao do endereco do destinatario, sem alterar valores fiscais.';\n$resp = $tools->sefazCCe($chNFe, $xCorrecao);\n// Confira cStat=135 (evento registrado).\n": "<?php\n// Correction Letter (tpEvento 110110) — sped-nfe (PHP).\n// xCorrecao 15-1000, max. 20 CC-e per NF-e. Does NOT correct basis/rate/\n// quantity/value/recipient. xCondUso is fixed layout text.\nrequire 'vendor/autoload.php';\nuse NFePHP\\NFe\\Tools;\n$tools = new Tools($configJson, $certificado); // tpAmb=2 in homologation\n$chNFe = 'CHAVE-DE-44-DIGITOS';\n$xCorrecao = 'Correction of the recipient address, without changing fiscal values.';\n$resp = $tools->sefazCCe($chNFe, $xCorrecao);\n// Check cStat=135 (event registered).\n", "<?php\n// Inutilizacao de numeracao — servico proprio NFeInutilizacao (NAO e evento).\n// nSerie, nIni, nFin, xJust 15-255, ano. Homologacao primeiro (tpAmb=2).\nrequire 'vendor/autoload.php';\nuse NFePHP\\NFe\\Tools;\n$tools = new Tools($configJson, $certificado);\n$resp = $tools->sefazInutiliza(\n  1,    // nSerie\n  10,   // nNFIni\n  12,   // nNFFin\n  'Numeracao nao utilizada em homologacao, sem valor fiscal', // xJust\n  2026  // ano\n);\n// Confira cStat=102 (inutilizacao homologada) no retorno.\n": "<?php\n// Numbering void — dedicated NFeInutilizacao service (NOT an event).\n// nSerie, nIni, nFin, xJust 15-255, year. Homologation first (tpAmb=2).\nrequire 'vendor/autoload.php';\nuse NFePHP\\NFe\\Tools;\n$tools = new Tools($configJson, $certificado);\n$resp = $tools->sefazInutiliza(\n  1,    // nSerie\n  10,   // nNFIni\n  12,   // nNFFin\n  'Numbering not used in homologation, no fiscal value', // xJust\n  2026  // year\n);\n// Check cStat=102 (void approved) in the return.\n", 'Ano da numeracao (inutilizar), ex.: 2026.': 'Numbering year (void), e.g.: 2026.', 'Ano da numeracao, ex.: 2026.': 'Numbering year, e.g.: 2026.', 'Antes de emitir (modelo ': 'Before issuing (model ', 'Apoie o projeto: projeto gratuito e de código aberto; chave Pix leo@venhapix.com (contribuição opcional). Somente leitura.': 'Support the project: free and open-source project; Pix key leo@venhapix.com (optional contribution). Read-only.', 'Auditoria local (scripts/local/auditar.py): assinatura, protocolo, PL 010h, IBS/CBS janeiro/2027. Gera relatório redigido em vault/saida/. Sem segredos.': 'Local audit (scripts/local/auditar.py): signature, protocol, PL 010h, IBS/CBS January/2027. Generates a redacted report in vault/saida/. No secrets.', 'Cancela NF-e (tpEvento 110111) via NFeRecepcaoEvento: gera, valida contra o XSD oficial, assina e transmite em HOMOLOGACAO por padrao. xJust 15-255, nProt obrigatorio, prazo 24h apos a autorizacao. Producao via MCP e BLOQUEADA (exige --producao-confirmada no terminal local). Sem vault completo ou sem xmlsec1, retorna erro honesto e NAO transmite.': 'Cancels NF-e (tpEvento 110111) via NFeRecepcaoEvento: generates, validates against the official XSD, signs and transmits in HOMOLOGATION by default. xJust 15-255, nProt mandatory, 24h deadline after authorization. Production via MCP is BLOCKED (requires --producao-confirmada on the local terminal). Without a complete vault or without xmlsec1, returns an honest error and does NOT transmit.', 'Carrega um layout da empresa (vault/layouts/<nome>.json) via script local, já validado (sem segredos). Só o nome do layout.': 'Loads a company layout (vault/layouts/<name>.json) via local script, already validated (no secrets). Only the layout name.', 'Carta de Correcao Eletronica (tpEvento 110110) via NFeRecepcaoEvento: gera, valida contra o XSD oficial, assina e transmite em HOMOLOGACAO por padrao. xCorrecao 15-1000 caracteres, max. 20 CC-e por NF-e; NAO corrige base de calculo, aliquota, quantidade, valor ou destinatario. Producao via MCP e BLOQUEADA.': 'Electronic Correction Letter (tpEvento 110110) via NFeRecepcaoEvento: generates, validates against the official XSD, signs and transmits in HOMOLOGATION by default. xCorrecao 15-1000 characters, max. 20 CC-e per NF-e; does NOT correct calculation basis, rate, quantity, value or recipient. Production via MCP is BLOCKED.', 'Chama script local por subprocesso, sem passar segredo em argv.\n    Devolve o JSON redigido do script (ou erro honesto).': "Calls a local script via subprocess, without passing any secret in argv.\n    Returns the script's redacted JSON (or an honest error).", 'Chave NF-e, 44 digitos (cancelar/cce).': 'NF-e key, 44 digits (cancel/cce).', 'Chave NF-e, 44 digitos.': 'NF-e key, 44 digits.', 'Chave de acesso: 44 dígitos NF-e ou 50 NFS-e, só dígitos.': 'Access key: 44 digits NF-e or 50 NFS-e, digits only.', 'Checklist de pre-emissao (homologacao primeiro, certificado A1, PL_010h v1.03) para o modelo pedido.': 'Pre-issuance checklist (homologation first, A1 certificate, PL_010h v1.03) for the requested model.', 'Checklist de pre-emissao para o modelo pedido.': 'Pre-issuance checklist for the requested model.', 'Checklist de pre-emissao: homologacao primeiro, certificado A1, schemas PL_010h v1.03, alertas (SVC-AN descontinuada, DANFSe suspenso, NT 2023.002). Devolve so o checklist (sem efeito fiscal).': 'Pre-issuance checklist: homologation first, A1 certificate, PL_010h v1.03 schemas, alerts (SVC-AN discontinued, DANFSe suspended, NT 2023.002). Returns only the checklist (no fiscal effect).', 'Como run_local_script, mas o JSON vai via stdin (nunca em argv/log).': 'Like run_local_script, but the JSON goes via stdin (never in argv/log).', 'Consolidado de endpoints NF-e/NFC-e/NFS-e Nacional (data/endpoints.json). Somente leitura.': 'Consolidated NF-e/NFC-e/NFS-e Nacional endpoints (data/endpoints.json). Read-only.', 'Consulta na SEFAZ exige certificado local (send/consulta via script local). Aqui só o acervo local.': 'Querying SEFAZ requires a local certificate (send/query via local script). Here only the local archive.', 'Consulta nota local via script LOCAL (gestor/auditoria). Só aceita chave de 44 dígitos (NF-e) ou 50 (NFS-e). Não recebe senha nem certificado.': 'Queries a local note via a LOCAL script (manager/audit). Only accepts a 44-digit key (NF-e) or 50 (NFS-e). Does not receive password or certificate.', "Emite NF-e SOMENTE em homologação (tpAmb=2) via adaptador local: gera o XML com o layout da empresa, assina e transmite. Produção é RECUSADA. Sem vault completo, retorna 'vault incompleto'. Só uf, arquivo de entrada e layout.": "Issues NF-e ONLY in homologation (tpAmb=2) via the local adapter: generates the XML with the company layout, signs and transmits it. Production is REFUSED. Without a complete vault, returns 'incomplete vault'. Only uf, input file and layout.", "Emite NF-e/NFC-e via script LOCAL (scripts/local/send_nfe.py), que lê o vault na máquina do usuário. O MCP NÃO recebe senha, certificado ou token — só uf/ambiente/modelo/nome do arquivo em vault/entrada/. Sem vault completo, retorna erro honesto 'vault incompleto'.": "Issues NF-e/NFC-e via a LOCAL script (scripts/local/send_nfe.py), which reads the vault on the user's machine. The MCP does NOT receive password, certificate or token — only uf/environment/model/input file name in vault/entrada/. Without a complete vault, returns an honest 'incomplete vault' error.", "Emite NFS-e Nacional via script LOCAL (scripts/local/send_nfse.py), que lê o vault na máquina do usuário. O MCP NÃO recebe senha, certificado ou token. Sem vault completo, retorna 'vault incompleto'.": "Issues NFS-e Nacional via a LOCAL script (scripts/local/send_nfse.py), which reads the vault on the user's machine. The MCP does NOT receive password, certificate or token. Without a complete vault, returns 'incomplete vault'.", 'Esqueleto de referencia — complete certificado/config localmente e teste em homologacao (tpAmb=2) antes de qualquer uso em producao.': 'Reference skeleton — complete certificate/config locally and test in homologation (tpAmb=2) before any production use.', 'Este é um projeto gratuito e de código aberto. Se ele te ajudou e você puder contribuir com melhorias, nossa chave Pix é: leo@venhapix.com — qualquer valor é bem-vindo e ajuda a manter o projeto atualizado. Contribuir é totalmente opcional.': 'This is a free and open-source project. If it helped you and you can contribute to improvements, our Pix key is: leo@venhapix.com — any amount is welcome and helps keep the project up to date. Contributing is entirely optional.', 'Filtra por ambiente. Omita para listar ambos.': 'Filter by environment. Omit to list both.', 'Filtra por base. Omita para listar todas.': 'Filter by base. Omit to list all.', 'Filtra por status de verificacao.': 'Filter by verification status.', 'Gera o XML NF-e (DRAFT) com o layout da empresa via script local (layout_formulator.py). Só layout + arquivo de entrada em vault/entrada/. Não assina nem transmite.': 'Generates the NF-e XML (DRAFT) with the company layout via local script (layout_formulator.py). Only layout + input file in vault/entrada/. Does not sign or transmit.', "Gera o XML de um evento NF-e (cancelar 110111, CC-e 110110 ou inutilizar) e valida contra o XSD oficial do PL_010h — SÓ gera e valida, NAO transmite (papel implementador). Sem vault completo, retorna 'vault incompleto'. Sem xmlsec1, o XML sai DRAFT (sem Signature) e nao transmite. Só identificadores nao-sensiveis.": "Generates the XML of an NF-e event (cancel 110111, CC-e 110110 or void) and validates it against the official PL_010h XSD — ONLY generates and validates, does NOT transmit (implementer role). Without a complete vault, returns 'incomplete vault'. Without xmlsec1, the XML comes out DRAFT (no Signature) and does not transmit. Only non-sensitive identifiers.", 'Inutiliza numeracao de NF-e/NFC-e via servico proprio NFeInutilizacao (NAO e evento): gera, valida contra inutNFe_v4.00.xsd, assina e transmite em HOMOLOGACAO por padrao. Exige serie, faixa nIni-nFim, ano e xJust 15-255. Producao via MCP e BLOQUEADA.': 'Voids NF-e/NFC-e numbering via the dedicated NFeInutilizacao service (NOT an event): generates, validates against inutNFe_v4.00.xsd, signs and transmits in HOMOLOGATION by default. Requires series, nIni-nFim range, year and xJust 15-255. Production via MCP is BLOCKED.', 'Lista os 7 servicos NF-e 4.00, os eventos (CC-e 110110, cancelamento 110111, manifestacao 210200/210210/210220/210240, EPEC 110140) e as excecoes de contagem por autorizador (SVAN/SVC-AN 6, SVC-RS 5, AN 2 no portal).': 'Lists the 7 NF-e 4.00 services, the events (CC-e 110110, cancellation 110111, manifestation 210200/210210/210220/210240, EPEC 110140) and the per-authorizer service-count exceptions (SVAN/SVC-AN 6, SVC-RS 5, AN 2 on the portal).', 'Lista os endpoints REST da NFS-e Nacional (SEFIN Nacional + ADN): POST /nfse, GET /nfse/{chave}, GET/HEAD /dps/{id}, eventos, parametros municipais e distribuicao por NSU, com bases de producao e producao restrita.': 'Lists the NFS-e Nacional REST endpoints (National SEFIN + ADN): POST /nfse, GET /nfse/{chave}, GET/HEAD /dps/{id}, events, municipal parameters and distribution by NSU, with production and restricted-production bases.', 'Lista os layouts da empresa em vault/layouts/ (só nome, empresa e nº de campos personalizados). Via script local; o MCP não lê a vault.': 'Lists the company layouts in vault/layouts/ (only name, company and number of custom fields). Via local script; the MCP does not read the vault.', 'Lista os servicos NF-e/NFC-e 4.00 e os endpoints REST da NFS-e Nacional. Somente informacao (consulta de catalogo, sem efeito fiscal).': 'Lists NF-e/NFC-e 4.00 services and the NFS-e Nacional REST endpoints. Information only (catalog lookup, no fiscal effect).', 'Lista outros Documentos Fiscais Eletronicos (CT-e 57, CT-e OS 67, GTV-e 64, MDF-e 58, BP-e 63, NF3e 66, NFCom 62, DC-e, NFAg 75, NFGas 76, NF-e ABI 77, NFS-e Via, DeRE): portal oficial, base de autorizacao SVRS/SEFAZ e status de verificacao. Somente informacao (consulta de catalogo, sem efeito fiscal). Documentos sem endpoint publico verificado sao marcados como NAO VERIFICADO.': 'Lists other Electronic Fiscal Documents (CT-e 57, CT-e OS 67, GTV-e 64, MDF-e 58, BP-e 63, NF3e 66, NFCom 62, DC-e, NFAg 75, NFGas 76, NF-e ABI 77, NFS-e Via, DeRE): official portal, SVRS/SEFAZ authorization base and verification status. Information only (catalog lookup, no fiscal effect). Documents without a verified public endpoint are marked NOT VERIFIED.', 'Monitoramento por hash (P1): roda scripts/local/monitorar.py — baixa 29 fontes oficiais (portal NF-e, SVRS NF-e/CT-e/MDF-e/BP-e/NFCom/NF3e/NFAg/NFGas, SEFIN/ADN, gov.br NFS-e, cronograma RTC), calcula SHA-256 do conteudo, compara com data/snapshots.json e registra mudancas em data/changes.json. Retorna OK/WARNING/UNKNOWN com a ultima mudanca detectada; live=false le apenas o ultimo check gravado. Somente leitura (sem efeito fiscal).': 'Hash monitoring (P1): runs scripts/local/monitorar.py — downloads 29 official sources (NF-e portal, SVRS NF-e/CT-e/MDF-e/BP-e/NFCom/NF3e/NFAg/NFGas, SEFIN/ADN, gov.br NFS-e, RTC schedule), computes the SHA-256 of the content, compares with data/snapshots.json and records changes in data/changes.json. Returns OK/WARNING/UNKNOWN with the last detected change; live=false reads only the last recorded check. Read-only (no fiscal effect).', 'Monta argv de eventos_nfe.py a partir dos args MCP (sem segredos,\n    sem --producao-confirmada: via MCP a producao e bloqueada).': 'Builds eventos_nfe.py argv from the MCP args (no secrets,\n    no --producao-confirmada: production is blocked via MCP).', 'Nome do layout, ex.: empresa-padrao.json.': 'Layout name, e.g.: empresa-padrao.json.', 'Nome do layout, ex.: empresa-padrao.json. Padrão: empresa-padrao.json.': 'Layout name, e.g.: empresa-padrao.json. Default: empresa-padrao.json.', 'O portal SVRS indica ConsultaCadastro AUSENTE em homologacao para RS/SVRS, mas o wsnfe do sped-nfe traz URL. Conferir no portal SVRS antes de usar.': "The SVRS portal indicates ConsultaCadastro ABSENT in homologation for RS/SVRS, but sped-nfe's wsnfe brings a URL. Check the SVRS portal before using.", 'Objeto do layout (empresa, campos_personalizados, observacao_padrao, regime_tributario, ibs_cbs). Sem segredos.': 'Layout object (empresa, campos_personalizados, observacao_padrao, regime_tributario, ibs_cbs). No secrets.', 'Opcional, YYYY-MM, ex.: 2026-12.': 'Optional, YYYY-MM, e.g.: 2026-12.', 'Opcional, YYYY-MM.': 'Optional, YYYY-MM.', 'Outros DF-e (CT-e, MDF-e, BP-e, NF3e, NFCom etc.) com status de verificacao (data/other_dfe.json). Somente leitura.': 'Other DF-e (CT-e, MDF-e, BP-e, NF3e, NFCom etc.) with verification status (data/other_dfe.json). Read-only.', 'Prontidão do adaptador de homologação (scripts/local/adapter_homologacao.py): vault, endpoint de homologação, xmlsec1, layouts. Só leitura; produção é bloqueada neste adaptador.': 'Readiness of the homologation adapter (scripts/local/adapter_homologacao.py): vault, homologation endpoint, xmlsec1, layouts. Read-only; production is blocked in this adapter.', 'Protocolo de autorizacao (cancelar).': 'Authorization protocol (cancel).', 'Protocolo de autorizacao.': 'Authorization protocol.', 'Recusa qualquer argumento sensível — sem logar o valor.': 'Refuses any sensitive argument — without logging the value.', 'Resolve UF -> autorizador (ex.: CE -> SVRS no modelo 55).': 'Resolves UF -> authorizer (e.g.: CE -> SVRS in model 55).', 'Resolve a URL (WSDL) de um servico NF-e/NFC-e por UF, ambiente, servico e modelo. Retorna null quando o autorizador nao oferece o servico (ex.: ConsultaCadastro em AM/MG/SVAN).': 'Resolves the URL (WSDL) of an NF-e/NFC-e service by UF, environment, service and model. Returns null when the authorizer does not offer the service (e.g.: ConsultaCadastro in AM/MG/SVAN).', 'Resumo de notas locais (scripts/local/gestor.py): só número, data, chave mascarada, valor e status. Nunca expõe CNPJ/tomador/XML/senha.': 'Summary of local notes (scripts/local/gestor.py): only number, date, masked key, value and status. Never exposes CNPJ/taker/XML/password.', 'Retorna esqueleto de codigo para implementar um evento NF-e (cancelar 110111, CC-e 110110, inutilizar) com sped-nfe (PHP) ou NFeWizard (TypeScript). Somente informacao; nao executa nada.': 'Returns a code skeleton to implement an NF-e event (cancel 110111, CC-e 110110, void) with sped-nfe (PHP) or NFeWizard (TypeScript). Information only; executes nothing.', 'Salva um layout da empresa em vault/layouts/ via script local. O JSON do layout NÃO pode conter senha, token CSC, .pfx, chave privada, nem CNPJ/CPF real (só placeholder 999... — o CNPJ real vai no editor local, fora do chat).': 'Saves a company layout in vault/layouts/ via local script. The layout JSON must NOT contain password, CSC token, .pfx, private key, or real CNPJ/CPF (only the 999... placeholder — the real CNPJ goes in the local editor, outside the chat).', 'Sem check anterior gravado e live=false. Rode com live=true ou scripts/local/monitorar.py.': 'No previous check recorded and live=false. Run with live=true or scripts/local/monitorar.py.', 'Serie (inutilizar).': 'Series (void).', 'Serie.': 'Series.', 'Servico nao oferecido por este autorizador/ambiente. Ex.: NFeConsultaCadastro nao existe em AM, MG, SVAN e em RS/SVRS-homologacao.': 'Service not offered by this authorizer/environment. E.g.: NFeConsultaCadastro does not exist in AM, MG, SVAN and in RS/SVRS-homologation.', 'Servidor MCP (Model Context Protocol) — NF-e / NFC-e / NFS-e Nacional.\n\nFRONTEIRA DE SEGREDOS (v1.4.0): a IA / o MCP NUNCA lê, recebe, registra\nem log nem devolve .pfx/.p12, senha, token CSC, CNPJ/CPF/IE completos\nem log, chave privada ou XML assinado. O MCP só recebe identificadores\nnão-sensíveis (UF, ambiente, modelo, número, chave já pública).\nEmissão/gestão/auditoria com segredos acontece SÓ nos scripts em\nscripts/local/, rodando na máquina do usuário — o MCP os chama por\nsubprocesso, sem passar segredo em argumento, e devolve só o JSON\nredigido do script. Argumento com senha/token/pfx é RECUSADO.\nValidação XSD oficial (PL_010h v1.03, ZIP enviado por Leonardo) e\neventos NF-e (110110/110111 + inutilização) chegam na v1.4.0.\n\nProtocolo: JSON-RPC 2.0 sobre stdio (padrao MCP), spec 2025-11-25\n(negociacao de protocolVersion; stdio e o transporte local valido.\nStreamable HTTP e o transporte remoto atual — nao implementado aqui,\nver README.md). Somente stdlib — sem dependencias externas.\n\nUso:\n    python3 mcp/server.py\n    # ou com um cliente MCP apontando para este script; o servidor le\n    # data/endpoints.json (gerado por scripts/collect_endpoints.py --offline).\n\nFerramentas (tools/list):\n    list_endpoints    lista servicos NF-e/NFC-e e endpoints REST da NFS-e Nacional\n    list_other_dfe    lista outros DF-e (CT-e, MDF-e, BP-e, NF3e, NFCom, GTV-e...)\n    resolve_endpoint  resolve a URL de um servico por UF, ambiente, servico e modelo\n    nfe_servicos      lista os 7 servicos NF-e 4.00 + eventos + excecoes por autorizador\n    nfse_endpoints    lista os endpoints REST da NFS-e Nacional (SEFIN + ADN)\n    emitir_checklist  checklist de pre-emissao (homologacao primeiro, certificado, schemas PL_010h v1.03)\n    validar_xml_xsd   valida XML contra o XSD oficial do PL_010h (diz a origem do XSD)\n    evento_gerar_xml  gera XML de evento (cancelar/cce/inutilizar) + valida XSD, sem transmitir\n    evento_cancelar_nfe / evento_cce_nfe / evento_inutilizar_nfe\n                      transmitem o evento em homologacao (producao bloqueada via MCP)\n    evento_codigo_exemplo  esqueleto sped-nfe/NFeWizard para implementar o evento\n\nExemplo rapido (stdio):\n    echo \'{"jsonrpc":"2.0","id":1,"method":"tools/list"}\' | python3 mcp/server.py\n': 'MCP (Model Context Protocol) Server — NF-e / NFC-e / NFS-e Nacional.\n\nSECRETS BOUNDARY (v1.4.0): the AI / MCP NEVER reads, receives, logs\nor returns .pfx/.p12, passwords, CSC tokens, full CNPJ/CPF/IE\nin logs, private keys or signed XML. The MCP only receives\nnon-sensitive identifiers (UF, environment, model, number,\nalready-public key). Issuance/management/audit involving secrets\nhappens ONLY in the scripts under scripts/local/, running on the\nuser\'s machine — the MCP calls them via subprocess, without passing\nany secret as an argument, and returns only the script\'s redacted\nJSON. An argument carrying a password/token/pfx is REJECTED.\nOfficial XSD validation (PL_010h v1.03, ZIP sent by Leonardo) and\nNF-e events (110110/110111 + voiding) arrive in v1.4.0.\n\nProtocol: JSON-RPC 2.0 over stdio (MCP standard), spec 2025-11-25\n(protocolVersion negotiation; stdio is the valid local transport.\nStreamable HTTP is the current remote transport — not implemented\nhere, see README.md). Stdlib only — no external dependencies.\n\nUsage:\n    python3 mcp/server.py\n    # or with an MCP client pointing at this script; the server reads\n    # data/endpoints.json (generated by scripts/collect_endpoints.py --offline).\n\nTools (tools/list):\n    list_endpoints    lists NF-e/NFC-e services and NFS-e Nacional REST endpoints\n    list_other_dfe    lists other DF-e (CT-e, MDF-e, BP-e, NF3e, NFCom, GTV-e...)\n    resolve_endpoint  resolves a service URL by UF, environment, service and model\n    nfe_servicos      lists the 7 NF-e 4.00 services + events + per-authorizer exceptions\n    nfse_endpoints    lists the NFS-e Nacional REST endpoints (SEFIN + ADN)\n    emitir_checklist  pre-issuance checklist (homologation first, certificate, PL_010h v1.03 schemas)\n    validar_xml_xsd   validates XML against the official PL_010h XSD (states the XSD origin)\n    evento_gerar_xml  generates event XML (cancel/cce/void) + validates XSD, without transmitting\n    evento_cancelar_nfe / evento_cce_nfe / evento_inutilizar_nfe\n                      transmit the event in homologation (production blocked via MCP)\n    evento_codigo_exemplo  sped-nfe/NFeWizard skeleton to implement the event\n\nQuick example (stdio):\n    echo \'{"jsonrpc":"2.0","id":1,"method":"tools/list"}\' | python3 mcp/server.py\n', 'Sigla do documento (ex.: CTe, MDFe, BPe, NF3e, NFCom, GTVe, DCe, NFAg, NFGas, NFABI). Omita para listar todos.': 'Document acronym (e.g.: CTe, MDFe, BPe, NF3e, NFCom, GTVe, DCe, NFAg, NFGas, NFABI). Omit to list all.', 'Só o nome .xml em vault/saida/ ou vault/entrada/, ex.: 1-layout.xml. Sem caminho, sem ..': 'Only the .xml name in vault/saida/ or vault/entrada/, e.g.: 1-layout.xml. No path, no ..', 'Só o nome .xml em vault/saida/, ex.: 1-layout.xml.': 'Only the .xml name in vault/saida/, e.g.: 1-layout.xml.', 'Só o nome do JSON em vault/entrada/, ex.: exemplo-nfe-001.json. Sem caminho, sem ..': 'Only the JSON file name in vault/entrada/, e.g.: exemplo-nfe-001.json. No path, no ..', 'Só o nome do JSON em vault/entrada/, ex.: exemplo-nfe-layout-001.json.': 'Only the JSON file name in vault/entrada/, e.g.: exemplo-nfe-layout-001.json.', 'Só o nome do JSON em vault/entrada/, ex.: exemplo-nfse-001.json.': 'Only the JSON file name in vault/entrada/, e.g.: exemplo-nfse-001.json.', 'Só o nome do JSON em vault/entrada/.': 'Only the JSON file name in vault/entrada/.', 'Só o nome, ex.: empresa-padrao.json. Sem caminho, sem ..': 'Only the name, e.g.: empresa-padrao.json. No path, no ..', 'Só o nome, ex.: minha-empresa.json.': 'Only the name, e.g.: minha-empresa.json.', 'UF do emitente (ex.: SP) ou autorizador (ex.: SVRS, SVAN, SVC-AN, SVC-RS, AN).': "Issuer's UF (e.g.: SP) or authorizer (e.g.: SVRS, SVAN, SVC-AN, SVC-RS, AN).", 'UF, ex.: SP': 'UF, e.g.: SP', 'Um dos 7 servicos: NFeAutorizacao, NFeRetAutorizacao, NFeConsultaProtocolo, NFeInutilizacao, NFeStatusServico, NFeConsultaCadastro, NFeRecepcaoEvento (ou NfeDistribuicaoDFe/NfeConsultaDest/NfeDownloadNF/RecepcaoEPEC para AN).': 'One of the 7 services: NFeAutorizacao, NFeRetAutorizacao, NFeConsultaProtocolo, NFeInutilizacao, NFeStatusServico, NFeConsultaCadastro, NFeRecepcaoEvento (or NfeDistribuicaoDFe/NfeConsultaDest/NfeDownloadNF/RecepcaoEPEC for AN).', 'Valida tags obrigatórias NF-e 4.00 (PL 010h) de um XML em vault/saida/ via script local. Só o nome do arquivo — o MCP não recebe o XML.': 'Validates mandatory NF-e 4.00 tags (PL 010h) of an XML in vault/saida/ via local script. Only the file name — the MCP does not receive the XML.', 'Valida um XML fiscal em vault/saida/ ou vault/entrada/ contra o XSD oficial do PL_010h v1.03 (lxml, script local validate_xsd.py). Diz a origem do XSD (oficial_zip_PL_010h ou espelho) e lista erros reais com linha e mensagem. Sem XSD, faz validacao estrutural apenas e diz isso. O MCP nao recebe o XML — só o nome do arquivo. Somente leitura.': 'Validates a fiscal XML in vault/saida/ or vault/entrada/ against the official PL_010h v1.03 XSD (lxml, local script validate_xsd.py). States the XSD origin (official_zip_PL_010h or mirror) and lists real errors with line and message. Without an XSD, does structural validation only and says so. The MCP does not receive the XML — only the file name. Read-only.', 'Versao MCP do check: roda scripts/local/monitorar.py (P1, hash SHA-256\n    das fontes oficiais, snapshots.json + changes.json) e devolve o check.\n    live=false le apenas o ultimo check gravado. Interface mantida:\n    {data, nivel, pl_local, pl_visto, paginas, sinais, recomendacao}.': 'MCP version of the check: runs scripts/local/monitorar.py (P1, SHA-256 hash\n    of the official sources, snapshots.json + changes.json) and returns the check.\n    live=false reads only the last recorded check. Interface kept:\n    {data, nivel, pl_local, pl_visto, paginas, sinais, recomendacao}.', 'XML assinado sem nome de arquivo.': 'Signed XML without a file name.', 'XML nao assinado (DRAFT); assine com sped-nfe/NFeWizard antes de transmitir.': 'XML not signed (DRAFT); sign with sped-nfe/NFeWizard before transmitting.', 'arquivo invalido: use só o nome .xml em vault/saida/ ou vault/entrada/, ex.: 1-layout.xml': 'invalid arquivo: use only the .xml name in vault/saida/ or vault/entrada/, e.g.: 1-layout.xml', 'arquivo invalido: use só o nome .xml em vault/saida/, ex.: 1-layout.xml': 'invalid arquivo: use only the .xml name in vault/saida/, e.g.: 1-layout.xml', 'arquivo_entrada invalido: use só o nome em vault/entrada/, ex.: exemplo-nfe-001.json': 'invalid arquivo_entrada: use only the name in vault/entrada/, e.g.: exemplo-nfe-001.json', 'chave invalida: use 44 digitos': 'invalid chave: use 44 digits', 'chave invalida: use 44 digitos (NF-e) ou 50 (NFS-e), só dígitos.': 'invalid chave: use 44 digits (NF-e) or 50 (NFS-e), digits only.', 'correcao (xCorrecao 15-1000) e obrigatoria para CC-e': 'correcao (xCorrecao 15-1000) is mandatory for CC-e', 'justificativa (xJust 15-255) e obrigatoria para cancelamento': 'justificativa (xJust 15-255) is mandatory for cancellation', 'layout invalido: use só o nome em vault/layouts/, ex.: empresa-padrao.json': 'invalid layout: use only the name in vault/layouts/, e.g.: empresa-padrao.json', 'layout_json deve ser um objeto JSON de layout': 'layout_json must be a layout JSON object', 'nNFFin (inutilizar).': 'nNFFin (void).', 'nNFIni (inutilizar).': 'nNFIni (void).', 'nProt e obrigatorio para cancelamento': 'nProt is mandatory for cancellation', 'nSeqEvento (cancelar/cce), padrao 1.': 'nSeqEvento (cancel/cce), default 1.', 'nSeqEvento, padrao 1.': 'nSeqEvento, default 1.', 'periodo invalido: use YYYY-MM': 'invalid periodo: use YYYY-MM', 'producao bloqueada neste adaptador: o adaptador de homologacao só emite com tpAmb=2': 'production blocked in this adapter: the homologation adapter only issues with tpAmb=2', 'script local devolveu saida nao-JSON; nada foi exposto': 'local script returned non-JSON output; nothing was exposed', 'script local excedeu o timeout': 'local script exceeded the timeout', 'tipo invalido (cancelar|cce|inutilizar) ou linguagem invalida (php|ts)': 'invalid tipo (cancelar|cce|inutilizar) or invalid linguagem (php|ts)', 'tipo invalido: use auto|nfe|enviNFe|evento|inutilizacao|consulta|status': 'invalid tipo: use auto|nfe|enviNFe|evento|inutilizacao|consulta|status', 'tipo invalido: use cancelar|cce|inutilizar': 'invalid tipo: use cancelar|cce|inutilizar', 'true = roda o monitor agora; false = usa apenas o ultimo check gravado em data/last_check.json.': 'true = run the monitor now; false = use only the last check recorded in data/last_check.json.', 'xCorrecao 15-1000 caracteres (cce).': 'xCorrecao 15-1000 characters (cce).', 'xCorrecao 15-1000 caracteres.': 'xCorrecao 15-1000 characters.', 'xJust 15-255 caracteres (cancelar/inutilizar).': 'xJust 15-255 characters (cancel/void).', 'xJust 15-255 caracteres.': 'xJust 15-255 characters.'}


def tr(s):
    """Return the user-facing string in the selected language."""
    return _TR.get(s, s) if _LANG == "en" else s


tr("""Servidor MCP (Model Context Protocol) — NF-e / NFC-e / NFS-e Nacional.

FRONTEIRA DE SEGREDOS (v1.4.0): a IA / o MCP NUNCA lê, recebe, registra
em log nem devolve .pfx/.p12, senha, token CSC, CNPJ/CPF/IE completos
em log, chave privada ou XML assinado. O MCP só recebe identificadores
não-sensíveis (UF, ambiente, modelo, número, chave já pública).
Emissão/gestão/auditoria com segredos acontece SÓ nos scripts em
scripts/local/, rodando na máquina do usuário — o MCP os chama por
subprocesso, sem passar segredo em argumento, e devolve só o JSON
redigido do script. Argumento com senha/token/pfx é RECUSADO.
Validação XSD oficial (PL_010h v1.03, ZIP enviado por Leonardo) e
eventos NF-e (110110/110111 + inutilização) chegam na v1.4.0.

Protocolo: JSON-RPC 2.0 sobre stdio (padrao MCP), spec 2025-11-25
(negociacao de protocolVersion; stdio e o transporte local valido.
Streamable HTTP e o transporte remoto atual — nao implementado aqui,
ver README.md). Somente stdlib — sem dependencias externas.

Uso:
    python3 mcp/server.py
    # ou com um cliente MCP apontando para este script; o servidor le
    # data/endpoints.json (gerado por scripts/collect_endpoints.py --offline).

Ferramentas (tools/list):
    list_endpoints    lista servicos NF-e/NFC-e e endpoints REST da NFS-e Nacional
    list_other_dfe    lista outros DF-e (CT-e, MDF-e, BP-e, NF3e, NFCom, GTV-e...)
    resolve_endpoint  resolve a URL de um servico por UF, ambiente, servico e modelo
    nfe_servicos      lista os 7 servicos NF-e 4.00 + eventos + excecoes por autorizador
    nfse_endpoints    lista os endpoints REST da NFS-e Nacional (SEFIN + ADN)
    emitir_checklist  checklist de pre-emissao (homologacao primeiro, certificado, schemas PL_010h v1.03)
    validar_xml_xsd   valida XML contra o XSD oficial do PL_010h (diz a origem do XSD)
    evento_gerar_xml  gera XML de evento (cancelar/cce/inutilizar) + valida XSD, sem transmitir
    evento_cancelar_nfe / evento_cce_nfe / evento_inutilizar_nfe
                      transmitem o evento em homologacao (producao bloqueada via MCP)
    evento_codigo_exemplo  esqueleto sped-nfe/NFeWizard para implementar o evento

Exemplo rapido (stdio):
    echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 mcp/server.py
""")

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _data_path(name):
    """Localized static catalog: data/en/<name> when FISCAL_LANG=en, else data/<name>.
    Live monitoring output (last_check.json, changes.json) is NOT localized:
    it is recorded in Portuguese as generated (see docs/UPDATES.md)."""
    if _LANG == "en":
        en = ROOT / "data" / "en" / name
        if en.exists():
            return en
    return ROOT / "data" / name


DATA_FILE = _data_path("endpoints.json")
OTHER_DFE_FILE = _data_path("other_dfe.json")

SERVER_VERSION = "1.5.3"

# Apoie o projeto (doação via Pix — opcional, sem exagero):
# "Este é um projeto gratuito e de código aberto. Se ele te ajudou e você
# puder contribuir com melhorias, nossa chave Pix é: leo@venhapix.com —
# qualquer valor é bem-vindo e ajuda a manter o projeto atualizado.
# Contribuir é totalmente opcional."
# A chave Pix é leo@venhapix.com — copiar exatamente, sem alterar.
DOACAO_TEXTO = tr(
    "Este é um projeto gratuito e de código aberto. Se ele te ajudou e você "
    "puder contribuir com melhorias, nossa chave Pix é: leo@venhapix.com — "
    "qualquer valor é bem-vindo e ajuda a manter o projeto atualizado. "
    "Contribuir é totalmente opcional."
)
DOACAO_CHAVE_PIX = "leo@venhapix.com"
# Criptografia ponta a ponta na custodia do certificado (regra obrigatoria).
# Se a chave privada/certificado A1 (ou a senha) for ficar no lado do
# servidor, o MCP exige criptografia ponta a ponta: cifrar no cliente,
# servidor guarda so o texto cifrado, descriptografar sempre no cliente.
# Ensina o usuario a evitar o roubo de certificados em invasoes a sistemas.
if _LANG == "en":
    SEGURANCA_DESC = ("End-to-end encryption for certificate custody (mandatory rule): "
                      "if the key stays server-side, encrypt on the client, the server "
                      "stores only ciphertext, decrypt always on the client. Read-only.")
    SEGURANCA_RESUMO = (
        "END-TO-END ENCRYPTION (mandatory): if the private key/A1 certificate "
        "(or its password) will stay on the server side, always require "
        "end-to-end encryption — encrypt on the client with a key only the "
        "client knows, the server stores only the ciphertext, and decryption "
        "is ALWAYS on the client side; the server never sees the key in "
        "clear. Never accept a certificate or password in clear in a "
        "database, nor encrypted with a key kept on the server itself. "
        "Teach the user why: a breached system with clear certificates means "
        "mass theft of clients' fiscal identity. See the "
        "fiscal://seguranca-criptografia resource and "
        "docs/en/SECURITY-ENCRYPTION.md.")
    INSTRUCTIONS = (
        "fiscal-nfe-nfse — complete issuer + implementer for NF-e/NFC-e/NFS-e "
        "Nacional, created by Leonardo Lima Borges (CAFF DIGITAL PLATFORM). "
        "Two modes: (1) ISSUER — this package issues for the user (the MCP "
        "orchestrates, local scripts sign with the A1 certificate and "
        "transmit via SEFAZ/SEFIN, homologation first); (2) IMPLEMENTER — "
        "the user builds their own issuer in whatever programming language "
        "they want (PHP, TypeScript, Go, Python, Java, C#...); guide the "
        "implementation without imposing Python. " + SEGURANCA_RESUMO)
    SEGURANCA_TEXTO = """END-TO-END ENCRYPTION — CERTIFICATE CUSTODY (MANDATORY RULE)

The A1 certificate (private key) and its password are the company's
fiscal identity: whoever steals the certificate issues, cancels and
signs in its name. A breached system holding clear certificates means
mass theft from its clients.

THE RULE
1. Preferred: the key never leaves the client. That is this package's
   design: local vault/, the AI and the MCP never read the certificate.
2. If the key will stay on the server side (e.g. multi-company SaaS),
   ALWAYS require end-to-end encryption:
   - Encrypt ON THE CLIENT, with a key only the client knows (derived
     from the user's password with a strong KDF — Argon2id, scrypt or
     PBKDF2 with a unique salt — or sealed to the client's public key).
   - The server stores ONLY the ciphertext. Never the private key in
     clear, never the certificate password in clear, never the
     decryption key.
   - Decrypt ALWAYS on the client side: the clear key exists only in
     the client's memory, for as long as signing takes. The server
     never decrypts and never signs with a key it can read.
3. If the server needs the signed document, the client decrypts and
   signs locally and sends only the signed XML.

NEVER DO
- Certificate or password in clear in a database, file or .env.
- Encrypt with a key kept on the server itself (vault and key in the
  same place: whoever breaks in takes both — that is not end-to-end
  encryption, it is obfuscation).
- Rely on TLS alone: TLS protects the path, not a breached server.
- Log keys/passwords; keep the clear key in memory longer than needed.

RECOMMENDED ALGORITHMS
- Authenticated encryption: AES-256-GCM or XChaCha20-Poly1305, unique
  nonce per record, unique salt per user.
- KDF: Argon2id (preferred), scrypt or PBKDF2-HMAC-SHA256 with high
  iteration count. Libraries: libsodium (sealed box / secretstream),
  WebCrypto in the browser, equivalents in the user's language.
- Regulated alternative: HSM/KMS with a strict use policy — but never
  a database with a server-readable certificate.

TEACH THE USER: when implementing, explain why — to prevent certificate
theft when a system is breached. Details and reference architecture:
docs/en/SECURITY-ENCRYPTION.md.
"""
else:
    SEGURANCA_DESC = ("Criptografia ponta a ponta na custodia do certificado (regra "
                      "obrigatoria): se a chave ficar no servidor, cifrar no cliente, "
                      "servidor guarda so o texto cifrado, descriptografar sempre no "
                      "cliente. Somente leitura.")
    SEGURANCA_RESUMO = (
        "CRIPTOGRAFIA PONTA A PONTA (obrigatorio): se a chave privada/"
        "certificado A1 (ou a senha) for ficar no lado do servidor, exija "
        "sempre criptografia ponta a ponta — criptografar no cliente com "
        "chave que so o cliente conhece, o servidor guarda so o texto "
        "cifrado, e a descriptografia e SEMPRE no lado do cliente; o "
        "servidor nunca ve a chave em claro. Nunca aceite certificado ou "
        "senha em claro em banco de dados, nem cifrados com chave guardada "
        "no proprio servidor. Ensine o usuario o porque: sistema invadido "
        "com certificados em claro = roubo em massa da identidade fiscal "
        "dos clientes. Ver o resource fiscal://seguranca-criptografia e "
        "docs/SEGURANCA-CRIPTOGRAFIA.md.")
    INSTRUCTIONS = (
        "fiscal-nfe-nfse — emissor completo + implementador de NF-e/NFC-e/"
        "NFS-e Nacional, criado por Leonardo Lima Borges (CAFF DIGITAL "
        "PLATFORM). Dois modos: (1) EMISSOR — este pacote emite pelo "
        "usuario (o MCP orquestra, os scripts locais assinam com o A1 e "
        "transmitem via SEFAZ/SEFIN, homologacao primeiro); "
        "(2) IMPLEMENTADOR — o usuario constroi o proprio emissor na "
        "linguagem de programacao que quiser (PHP, TypeScript, Go, Python, "
        "Java, C#...); guie a implementacao sem impor Python. "
        + SEGURANCA_RESUMO)
    SEGURANCA_TEXTO = """CRIPTOGRAFIA PONTA A PONTA — CUSTODIA DO CERTIFICADO (REGRA OBRIGATORIA)

O certificado A1 (chave privada) e a sua senha sao a identidade fiscal
da empresa: quem rouba o certificado emite, cancela e assina em nome
dela. Sistema invadido com certificados em claro = roubo em massa dos
clientes.

A REGRA
1. Preferencia: a chave nunca sai do cliente. E o desenho deste
   pacote: vault/ local, a IA e o MCP nunca leem o certificado.
2. Se a chave for ficar no lado do servidor (ex.: SaaS multi-empresa),
   exija SEMPRE criptografia ponta a ponta:
   - Criptografar NO CLIENTE, com chave que so o cliente conhece
     (derivada da senha do usuario com KDF forte — Argon2id, scrypt ou
     PBKDF2 com salt unico — ou selada para a chave publica do cliente).
   - O servidor guarda SOMENTE o texto cifrado. Nunca a chave privada
     em claro, nunca a senha do certificado em claro, nunca a chave de
     descriptografia.
   - Descriptografar SEMPRE no lado do cliente: a chave em claro so
     existe na memoria do cliente, pelo tempo da assinatura. O servidor
     nunca descriptografa e nunca assina com chave que ele consegue ler.
3. Se o servidor precisa do documento assinado, o cliente descriptografa
   e assina localmente e envia so o XML assinado.

O QUE NUNCA FAZER
- Certificado ou senha em claro em banco de dados, arquivo ou .env.
- Cifrar com chave guardada no proprio servidor (cofre e chave no
  mesmo lugar: quem invade leva os dois juntos — isso nao e
  criptografia ponta a ponta, e ofuscacao).
- Confiar so no TLS: TLS protege o caminho, nao o servidor invadido.
- Registrar chave/senha em log; manter a chave em claro em memoria
  alem do necessario.

ALGORITMOS RECOMENDADOS
- Cifra autenticada: AES-256-GCM ou XChaCha20-Poly1305, nonce unico
  por registro, salt unico por usuario.
- KDF: Argon2id (preferido), scrypt ou PBKDF2-HMAC-SHA256 com muitas
  iteracoes. Bibliotecas: libsodium (sealed box / secretstream),
  WebCrypto no navegador, equivalentes na linguagem do usuario.
- Alternativa regulada: HSM/KMS com politica estrita de uso — mas
  nunca banco de dados com certificado legivel pelo servidor.

ENSINE O USUARIO: ao implementar, explique o porque — evitar o roubo
de certificados quando um sistema e invadido. Detalhes e arquitetura
de referencia: docs/SEGURANCA-CRIPTOGRAFIA.md.
"""


# MCP spec 2025-11-25 e a versao negociada por padrao. Versoes aceites no
# handshake (ordem de preferencia): a pedida pelo cliente, se suportada.
SUPPORTED_PROTOCOL_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
DEFAULT_PROTOCOL_VERSION = "2025-11-25"
# 2026-07-28 (stateless, emergente) NAO e negociada aqui: sem teste contra
# clientes, documentada apenas no README/AUDIT. Nao inventar suporte.

TOOLS = [
    {
        "name": "list_endpoints",
        "description": tr("Lista os servicos NF-e/NFC-e 4.00 e os endpoints REST da NFS-e Nacional. Somente informacao (consulta de catalogo, sem efeito fiscal)."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "modelo": {"type": "string", "enum": ["55", "65"],
                           "description": tr("55 = NF-e, 65 = NFC-e. Omita para listar ambos.")},
                "ambiente": {"type": "string", "enum": ["producao", "homologacao"],
                             "description": tr("Filtra por ambiente. Omita para listar ambos.")},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"nfe_versao": {"type": "string"}}},
    },
    {
        "name": "resolve_endpoint",
        "description": tr("Resolve a URL (WSDL) de um servico NF-e/NFC-e por UF, ambiente, servico e modelo. Retorna null quando o autorizador nao oferece o servico (ex.: ConsultaCadastro em AM/MG/SVAN)."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "uf": {"type": "string", "description": tr("UF do emitente (ex.: SP) ou autorizador (ex.: SVRS, SVAN, SVC-AN, SVC-RS, AN).")},
                "ambiente": {"type": "string", "enum": ["producao", "homologacao"]},
                "servico": {"type": "string",
                            "description": tr("Um dos 7 servicos: NFeAutorizacao, NFeRetAutorizacao, NFeConsultaProtocolo, NFeInutilizacao, NFeStatusServico, NFeConsultaCadastro, NFeRecepcaoEvento (ou NfeDistribuicaoDFe/NfeConsultaDest/NfeDownloadNF/RecepcaoEPEC para AN).")},
                "modelo": {"type": "string", "enum": ["55", "65"], "default": "55"},
            },
            "required": ["uf", "ambiente", "servico"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"url": {"type": ["string", "null"]}}},
    },
    {
        "name": "nfe_servicos",
        "description": tr("Lista os 7 servicos NF-e 4.00, os eventos (CC-e 110110, cancelamento 110111, manifestacao 210200/210210/210220/210240, EPEC 110140) e as excecoes de contagem por autorizador (SVAN/SVC-AN 6, SVC-RS 5, AN 2 no portal)."),
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"versao": {"type": "string"}}},
    },
    {
        "name": "nfse_endpoints",
        "description": tr("Lista os endpoints REST da NFS-e Nacional (SEFIN Nacional + ADN): POST /nfse, GET /nfse/{chave}, GET/HEAD /dps/{id}, eventos, parametros municipais e distribuicao por NSU, com bases de producao e producao restrita."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "base": {"type": "string", "enum": ["sefin", "adn_contribuintes", "sefin/adn"],
                         "description": tr("Filtra por base. Omita para listar todas.")},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"endpoints": {"type": "array"}}},
    },
    {
        "name": "check_updates",
        "description": tr("Monitoramento por hash (P1): roda scripts/local/monitorar.py — baixa 29 fontes oficiais (portal NF-e, SVRS NF-e/CT-e/MDF-e/BP-e/NFCom/NF3e/NFAg/NFGas, SEFIN/ADN, gov.br NFS-e, cronograma RTC), calcula SHA-256 do conteudo, compara com data/snapshots.json e registra mudancas em data/changes.json. Retorna OK/WARNING/UNKNOWN com a ultima mudanca detectada; live=false le apenas o ultimo check gravado. Somente leitura (sem efeito fiscal)."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "live": {"type": "boolean", "default": True,
                         "description": tr("true = roda o monitor agora; false = usa apenas o ultimo check gravado em data/last_check.json.")}
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"nivel": {"type": "string", "enum": ["OK", "WARNING", "UNKNOWN"]}}},
    },
    {
        "name": "emitir_checklist",
        "description": tr("Checklist de pre-emissao: homologacao primeiro, certificado A1, schemas PL_010h v1.03, alertas (SVC-AN descontinuada, DANFSe suspenso, NT 2023.002). Devolve so o checklist (sem efeito fiscal)."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "modelo": {"type": "string", "enum": ["55", "65", "nfse"],
                           "description": "55 = NF-e, 65 = NFC-e, nfse = NFS-e Nacional."},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"checklist": {"type": "array", "items": {"type": "string"}}}},
    },
    {
        "name": "list_other_dfe",
        "description": tr("Lista outros Documentos Fiscais Eletronicos (CT-e 57, CT-e OS 67, GTV-e 64, MDF-e 58, BP-e 63, NF3e 66, NFCom 62, DC-e, NFAg 75, NFGas 76, NF-e ABI 77, NFS-e Via, DeRE): portal oficial, base de autorizacao SVRS/SEFAZ e status de verificacao. Somente informacao (consulta de catalogo, sem efeito fiscal). Documentos sem endpoint publico verificado sao marcados como NAO VERIFICADO."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "documento": {"type": "string",
                              "description": tr("Sigla do documento (ex.: CTe, MDFe, BPe, NF3e, NFCom, GTVe, DCe, NFAg, NFGas, NFABI). Omita para listar todos.")},
                "status": {"type": "string", "enum": ["completo", "parcial", "nao_verificado"],
                           "description": tr("Filtra por status de verificacao.")},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"documentos": {"type": "array"}}},
    },
    {
        "name": "emitir_nfe_local",
        "description": tr("Emite NF-e/NFC-e via script LOCAL (scripts/local/send_nfe.py), que lê o vault na máquina do usuário. O MCP NÃO recebe senha, certificado ou token — só uf/ambiente/modelo/nome do arquivo em vault/entrada/. Sem vault completo, retorna erro honesto 'vault incompleto'."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "uf": {"type": "string", "description": tr("UF, ex.: SP")},
                "ambiente": {"type": "string", "enum": ["producao", "homologacao"]},
                "modelo": {"type": "string", "enum": ["55", "65"], "default": "55"},
                "arquivo_entrada": {"type": "string", "description": tr("Só o nome do JSON em vault/entrada/, ex.: exemplo-nfe-001.json. Sem caminho, sem ..")},
            },
            "required": ["uf", "ambiente", "arquivo_entrada"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "emitir_nfse_local",
        "description": tr("Emite NFS-e Nacional via script LOCAL (scripts/local/send_nfse.py), que lê o vault na máquina do usuário. O MCP NÃO recebe senha, certificado ou token. Sem vault completo, retorna 'vault incompleto'."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "uf": {"type": "string", "description": tr("UF, ex.: SP")},
                "ambiente": {"type": "string", "enum": ["producao", "homologacao"]},
                "arquivo_entrada": {"type": "string", "description": tr("Só o nome do JSON em vault/entrada/, ex.: exemplo-nfse-001.json.")},
            },
            "required": ["uf", "ambiente", "arquivo_entrada"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "consultar_nota_local",
        "description": tr("Consulta nota local via script LOCAL (gestor/auditoria). Só aceita chave de 44 dígitos (NF-e) ou 50 (NFS-e). Não recebe senha nem certificado."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "chave": {"type": "string", "description": tr("Chave de acesso: 44 dígitos NF-e ou 50 NFS-e, só dígitos.")},
            },
            "required": ["chave"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "gestor_resumo",
        "description": tr("Resumo de notas locais (scripts/local/gestor.py): só número, data, chave mascarada, valor e status. Nunca expõe CNPJ/tomador/XML/senha."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "periodo": {"type": "string", "description": tr("Opcional, YYYY-MM, ex.: 2026-12.")},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"total": {"type": "integer"}}},
    },
    {
        "name": "auditar_local",
        "description": tr("Auditoria local (scripts/local/auditar.py): assinatura, protocolo, PL 010h, IBS/CBS janeiro/2027. Gera relatório redigido em vault/saida/. Sem segredos."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "periodo": {"type": "string", "description": tr("Opcional, YYYY-MM.")},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"total_xml": {"type": "integer"}}},
    },
    {
        "name": "editor_listar_layouts",
        "description": tr("Lista os layouts da empresa em vault/layouts/ (só nome, empresa e nº de campos personalizados). Via script local; o MCP não lê a vault."),
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"layouts": {"type": "array"}}},
    },
    {
        "name": "editor_carregar_layout",
        "description": tr("Carrega um layout da empresa (vault/layouts/<nome>.json) via script local, já validado (sem segredos). Só o nome do layout."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "layout": {"type": "string", "description": tr("Só o nome, ex.: empresa-padrao.json. Sem caminho, sem ..")},
            },
            "required": ["layout"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"layout": {"type": "object"}}},
    },
    {
        "name": "editor_salvar_layout",
        "description": tr("Salva um layout da empresa em vault/layouts/ via script local. O JSON do layout NÃO pode conter senha, token CSC, .pfx, chave privada, nem CNPJ/CPF real (só placeholder 999... — o CNPJ real vai no editor local, fora do chat)."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "layout": {"type": "string", "description": tr("Só o nome, ex.: minha-empresa.json.")},
                "layout_json": {"type": "object", "description": tr("Objeto do layout (empresa, campos_personalizados, observacao_padrao, regime_tributario, ibs_cbs). Sem segredos.")},
            },
            "required": ["layout", "layout_json"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"salvo": {"type": "boolean"}}},
    },
    {
        "name": "editor_gerar_xml",
        "description": tr("Gera o XML NF-e (DRAFT) com o layout da empresa via script local (layout_formulator.py). Só layout + arquivo de entrada em vault/entrada/. Não assina nem transmite."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "layout": {"type": "string", "description": tr("Nome do layout, ex.: empresa-padrao.json.")},
                "arquivo_entrada": {"type": "string", "description": tr("Só o nome do JSON em vault/entrada/, ex.: exemplo-nfe-layout-001.json.")},
            },
            "required": ["layout", "arquivo_entrada"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "editor_validar_xml",
        "description": tr("Valida tags obrigatórias NF-e 4.00 (PL 010h) de um XML em vault/saida/ via script local. Só o nome do arquivo — o MCP não recebe o XML."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "arquivo": {"type": "string", "description": tr("Só o nome .xml em vault/saida/, ex.: 1-layout.xml.")},
            },
            "required": ["arquivo"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"valido": {"type": "boolean"}}},
    },
    {
        "name": "adaptador_homologacao_status",
        "description": tr("Prontidão do adaptador de homologação (scripts/local/adapter_homologacao.py): vault, endpoint de homologação, xmlsec1, layouts. Só leitura; produção é bloqueada neste adaptador."),
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"tpAmb": {"type": "integer"}}},
    },
    {
        "name": "adaptador_homologacao_emitir",
        "description": tr("Emite NF-e SOMENTE em homologação (tpAmb=2) via adaptador local: gera o XML com o layout da empresa, assina e transmite. Produção é RECUSADA. Sem vault completo, retorna 'vault incompleto'. Só uf, arquivo de entrada e layout."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "uf": {"type": "string", "description": tr("UF, ex.: SP")},
                "arquivo_entrada": {"type": "string", "description": tr("Só o nome do JSON em vault/entrada/.")},
                "layout": {"type": "string", "description": tr("Nome do layout, ex.: empresa-padrao.json. Padrão: empresa-padrao.json.")},
            },
            "required": ["uf", "arquivo_entrada"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "validar_xml_xsd",
        "description": tr("Valida um XML fiscal em vault/saida/ ou vault/entrada/ contra o XSD oficial do PL_010h v1.03 (lxml, script local validate_xsd.py). Diz a origem do XSD (oficial_zip_PL_010h ou espelho) e lista erros reais com linha e mensagem. Sem XSD, faz validacao estrutural apenas e diz isso. O MCP nao recebe o XML — só o nome do arquivo. Somente leitura."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "arquivo": {"type": "string", "description": tr("Só o nome .xml em vault/saida/ ou vault/entrada/, ex.: 1-layout.xml. Sem caminho, sem ..")},
                "tipo": {"type": "string", "enum": ["auto", "nfe", "enviNFe", "evento", "inutilizacao", "consulta", "status"], "default": "auto"},
            },
            "required": ["arquivo"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"valido": {"type": "boolean"}, "xsd_usado": {"type": ["string", "null"]}, "xsd_origem": {"type": ["string", "null"]}}},
    },
    {
        "name": "evento_gerar_xml",
        "description": tr("Gera o XML de um evento NF-e (cancelar 110111, CC-e 110110 ou inutilizar) e valida contra o XSD oficial do PL_010h — SÓ gera e valida, NAO transmite (papel implementador). Sem vault completo, retorna 'vault incompleto'. Sem xmlsec1, o XML sai DRAFT (sem Signature) e nao transmite. Só identificadores nao-sensiveis."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "tipo": {"type": "string", "enum": ["cancelar", "cce", "inutilizar"]},
                "chave": {"type": "string", "description": tr("Chave NF-e, 44 digitos (cancelar/cce).")},
                "nProt": {"type": "string", "description": tr("Protocolo de autorizacao (cancelar).")},
                "justificativa": {"type": "string", "description": tr("xJust 15-255 caracteres (cancelar/inutilizar).")},
                "correcao": {"type": "string", "description": tr("xCorrecao 15-1000 caracteres (cce).")},
                "n_seq": {"type": "integer", "description": tr("nSeqEvento (cancelar/cce), padrao 1.")},
                "serie": {"type": "string", "description": tr("Serie (inutilizar).")},
                "n_ini": {"type": "string", "description": tr("nNFIni (inutilizar).")},
                "n_fim": {"type": "string", "description": tr("nNFFin (inutilizar).")},
                "ano": {"type": "string", "description": tr("Ano da numeracao (inutilizar), ex.: 2026.")},
            },
            "required": ["tipo"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "evento_cancelar_nfe",
        "description": tr("Cancela NF-e (tpEvento 110111) via NFeRecepcaoEvento: gera, valida contra o XSD oficial, assina e transmite em HOMOLOGACAO por padrao. xJust 15-255, nProt obrigatorio, prazo 24h apos a autorizacao. Producao via MCP e BLOQUEADA (exige --producao-confirmada no terminal local). Sem vault completo ou sem xmlsec1, retorna erro honesto e NAO transmite."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "chave": {"type": "string", "description": tr("Chave NF-e, 44 digitos.")},
                "nProt": {"type": "string", "description": tr("Protocolo de autorizacao.")},
                "justificativa": {"type": "string", "description": tr("xJust 15-255 caracteres.")},
                "n_seq": {"type": "integer", "description": tr("nSeqEvento, padrao 1.")},
            },
            "required": ["chave", "nProt", "justificativa"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": True,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "evento_cce_nfe",
        "description": tr("Carta de Correcao Eletronica (tpEvento 110110) via NFeRecepcaoEvento: gera, valida contra o XSD oficial, assina e transmite em HOMOLOGACAO por padrao. xCorrecao 15-1000 caracteres, max. 20 CC-e por NF-e; NAO corrige base de calculo, aliquota, quantidade, valor ou destinatario. Producao via MCP e BLOQUEADA."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "chave": {"type": "string", "description": tr("Chave NF-e, 44 digitos.")},
                "correcao": {"type": "string", "description": tr("xCorrecao 15-1000 caracteres.")},
                "n_seq": {"type": "integer", "description": tr("nSeqEvento, padrao 1.")},
            },
            "required": ["chave", "correcao"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "evento_inutilizar_nfe",
        "description": tr("Inutiliza numeracao de NF-e/NFC-e via servico proprio NFeInutilizacao (NAO e evento): gera, valida contra inutNFe_v4.00.xsd, assina e transmite em HOMOLOGACAO por padrao. Exige serie, faixa nIni-nFim, ano e xJust 15-255. Producao via MCP e BLOQUEADA."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "serie": {"type": "string", "description": tr("Serie.")},
                "n_ini": {"type": "string", "description": "nNFIni."},
                "n_fim": {"type": "string", "description": "nNFFin."},
                "ano": {"type": "string", "description": tr("Ano da numeracao, ex.: 2026.")},
                "justificativa": {"type": "string", "description": tr("xJust 15-255 caracteres.")},
            },
            "required": ["serie", "n_ini", "n_fim", "ano", "justificativa"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": True,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "evento_codigo_exemplo",
        "description": tr("Retorna esqueleto de codigo para implementar um evento NF-e (cancelar 110111, CC-e 110110, inutilizar) com sped-nfe (PHP) ou NFeWizard (TypeScript). Somente informacao; nao executa nada."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "tipo": {"type": "string", "enum": ["cancelar", "cce", "inutilizar"]},
                "linguagem": {"type": "string", "enum": ["php", "ts"]},
            },
            "required": ["tipo", "linguagem"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"codigo": {"type": "string"}}},
    },
]


RESOURCES = [
    {
        "uri": "fiscal://endpoints.json",
        "name": "endpoints.json",
        "description": tr("Consolidado de endpoints NF-e/NFC-e/NFS-e Nacional (data/endpoints.json). Somente leitura."),
        "mimeType": "application/json",
    },
    {
        "uri": "fiscal://other-dfe.json",
        "name": "other-dfe.json",
        "description": tr("Outros DF-e (CT-e, MDF-e, BP-e, NF3e, NFCom etc.) com status de verificacao (data/other_dfe.json). Somente leitura."),
        "mimeType": "application/json",
    },
    {
        "uri": "fiscal://seguranca-criptografia",
        "name": "seguranca-criptografia",
        "description": SEGURANCA_DESC,
        "mimeType": "text/plain",
    },
    {
        "uri": "fiscal://doacao",
        "name": "doacao",
        "description": tr("Apoie o projeto: projeto gratuito e de código aberto; chave Pix leo@venhapix.com (contribuição opcional). Somente leitura."),
        "mimeType": "text/plain",
    },
]

PROMPTS = [
    {
        "name": "emitir_checklist",
        "description": tr("Checklist de pre-emissao (homologacao primeiro, certificado A1, PL_010h v1.03) para o modelo pedido."),
        "arguments": [
            {"name": "modelo", "description": "55 = NF-e, 65 = NFC-e, nfse = NFS-e Nacional", "required": False},
        ],
    },
]


def load_other_dfe():
    if not OTHER_DFE_FILE.exists():
        raise FileNotFoundError(
            f"{OTHER_DFE_FILE} nao encontrado. Gere com o coletor ou confira docs/OTHER-DFE.md")
    return json.loads(OTHER_DFE_FILE.read_text(encoding="utf-8"))


def load_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"{DATA_FILE} nao encontrado. Rode primeiro: "
            "python3 scripts/collect_endpoints.py --offline"
        )
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


# --- Fronteira de segredos (v1.2.0) -------------------------------------
SENSITIVE_ARG_KEYS = {"senha", "password", "passwd", "token", "csc",
                      "csc_token", "certificado", "certificado_senha",
                      "pfx", "p12", "private", "chave_privada", "secret",
                      "api_key", "cert"}
LOCAL_SCRIPTS = ROOT / "scripts" / "local"


def reject_sensitive_args(args):
    tr("""Recusa qualquer argumento sensível — sem logar o valor.""")
    def walk(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if str(k).lower() in SENSITIVE_ARG_KEYS:
                    return str(k)
                if isinstance(v, str) and (".pfx" in v.lower() or ".p12" in v.lower()):
                    return str(k)
                r = walk(v)
                if r:
                    return r
        elif isinstance(obj, list):
            for v in obj:
                r = walk(v)
                if r:
                    return r
        return None
    bad = walk(args or {})
    if bad:
        raise ValueError(
            f"argumento recusado: '{bad}' e segredo. O MCP nunca recebe "
            "senha, certificado (.pfx/.p12), token CSC ou chave privada. "
            "Coloque-os só em vault/ e deixe o script local ler.")
    return None


def validate_entrada_name(name):
    if not name or "/" in name or "\\" in name or ".." in name or not name.endswith(".json"):
        raise ValueError(tr("arquivo_entrada invalido: use só o nome em vault/entrada/, ex.: exemplo-nfe-001.json"))
    return name


def run_local_script(script, argv, timeout=120):
    tr("""Chama script local por subprocesso, sem passar segredo em argv.
    Devolve o JSON redigido do script (ou erro honesto).""")
    import subprocess
    path = LOCAL_SCRIPTS / script
    if not path.exists():
        return {"status": "erro", "erro": f"script local nao encontrado: {script}"}
    try:
        proc = subprocess.run([sys.executable, str(path)] + argv,
                              capture_output=True, text=True, timeout=timeout)
        out = (proc.stdout or "").strip()
        try:
            return json.loads(out)
        except Exception:
            # Nunca devolver stdout bruto (poderia conter dado sensível
            # se um script futuro vazar) — só status + aviso.
            return {"status": "erro",
                    "erro": tr("script local devolveu saida nao-JSON; nada foi exposto"),
                    "codigo_saida": proc.returncode}
    except subprocess.TimeoutExpired:
        return {"status": "erro", "erro": tr("script local excedeu o timeout")}
    except Exception as exc:
        return {"status": "erro", "erro": f"falha ao chamar script local: {exc}"}


def tool_emitir_nfe_local(_data, args):
    validate_entrada_name(args.get("arquivo_entrada", ""))
    # 1) Assina localmente. Sem xmlsec1, sign_nfe gera DRAFT e NÃO transmite.
    sign = run_local_script("sign_nfe.py", ["--entrada", args["arquivo_entrada"], "--json"])
    if sign.get("status") != "ok":
        return {"status": "erro", "etapa": "assinatura", "detalhe": sign.get("erro"), "modo": sign.get("modo")}
    if sign.get("modo") != "assinado":
        return {"status": "erro", "etapa": "assinatura",
                "detalhe": sign.get("aviso") or tr("XML nao assinado (DRAFT); assine com sped-nfe/NFeWizard antes de transmitir."),
                "modo": sign.get("modo"), "arquivo": sign.get("arquivo")}
    # 2) Transmite o XML assinado via script local (mTLS com o vault).
    xml_name = sign.get("arquivo")
    if not xml_name:
        return {"status": "erro", "etapa": "transmissao", "detalhe": tr("XML assinado sem nome de arquivo.")}
    return run_local_script("send_nfe.py",
                            ["--xml", xml_name, "--entrada", args["arquivo_entrada"], "--json"])


def tool_emitir_nfse_local(_data, args):
    validate_entrada_name(args.get("arquivo_entrada", ""))
    return run_local_script("send_nfse.py",
                            ["--entrada", args["arquivo_entrada"], "--json"])


def tool_consultar_nota_local(_data, args):
    chave = str(args.get("chave", "")).strip()
    if not chave.isdigit() or len(chave) not in (44, 50):
        raise ValueError(tr("chave invalida: use 44 digitos (NF-e) ou 50 (NFS-e), só dígitos."))
    # Consulta local redigida: gestor lista por chave mascarada.
    res = run_local_script("gestor.py", ["--json"])
    notas = res.get("notas", []) if isinstance(res, dict) else []
    alvo = "***" + chave[-4:]
    found = [n for n in notas if n.get("chave_mascarada") == alvo]
    return {"status": "ok", "chave_mascarada": alvo,
            "encontrada_localmente": bool(found), "notas": found,
            "aviso": tr("Consulta na SEFAZ exige certificado local (send/consulta via script local). Aqui só o acervo local.")}


def tool_gestor_resumo(_data, args):
    argv = ["--json"]
    if args.get("periodo"):
        if not __import__("re").fullmatch(r"\d{4}-\d{2}", str(args["periodo"])):
            raise ValueError(tr("periodo invalido: use YYYY-MM"))
        argv += ["--periodo", str(args["periodo"])]
    return run_local_script("gestor.py", argv)


def tool_auditar_local(_data, args):
    argv = ["--json"]
    if args.get("periodo"):
        if not __import__("re").fullmatch(r"\d{4}-\d{2}", str(args["periodo"])):
            raise ValueError(tr("periodo invalido: use YYYY-MM"))
        argv += ["--periodo", str(args["periodo"])]
    return run_local_script("auditar.py", argv)


def validate_layout_name(name):
    if not name or "/" in name or "\\" in name or ".." in name or not name.endswith(".json"):
        raise ValueError(tr("layout invalido: use só o nome em vault/layouts/, ex.: empresa-padrao.json"))
    return name


def run_local_script_stdin(script, argv, stdin_text, timeout=120):
    tr("""Como run_local_script, mas o JSON vai via stdin (nunca em argv/log).""")
    import subprocess
    path = LOCAL_SCRIPTS / script
    if not path.exists():
        return {"status": "erro", "erro": f"script local nao encontrado: {script}"}
    try:
        proc = subprocess.run([sys.executable, str(path)] + argv,
                              input=stdin_text, capture_output=True,
                              text=True, timeout=timeout)
        out = (proc.stdout or "").strip()
        try:
            return json.loads(out)
        except Exception:
            return {"status": "erro",
                    "erro": tr("script local devolveu saida nao-JSON; nada foi exposto"),
                    "codigo_saida": proc.returncode}
    except subprocess.TimeoutExpired:
        return {"status": "erro", "erro": tr("script local excedeu o timeout")}
    except Exception as exc:
        return {"status": "erro", "erro": f"falha ao chamar script local: {exc}"}


def tool_editor_listar_layouts(_data, _args):
    return run_local_script("editor_layout.py", ["--listar", "--json"])


def tool_editor_carregar_layout(_data, args):
    validate_layout_name(args.get("layout", ""))
    return run_local_script("editor_layout.py",
                            ["--carregar", args["layout"], "--json"])


def tool_editor_salvar_layout(_data, args):
    import re as _re
    validate_layout_name(args.get("layout", ""))
    layout_json = args.get("layout_json")
    if not isinstance(layout_json, dict):
        raise ValueError(tr("layout_json deve ser um objeto JSON de layout"))
    # CNPJ/CPF real não passa pelo MCP (só placeholder 999...).
    empresa = layout_json.get("empresa", {}) or {}
    for campo in ("cnpj", "cpf"):
        valor = _re.sub(r"\D", "", str(empresa.get(campo, "")))
        if valor and not valor.startswith("999"):
            raise ValueError(
                f"layout rejeitado: {campo} real nao pode passar pelo MCP. "
                "Preencha CNPJ/CPF reais só no editor local (editor.html) "
                "ou direto em vault/layouts/, fora do chat.")
    return run_local_script_stdin(
        "editor_layout.py", ["--salvar", args["layout"], "--json"],
        json.dumps(layout_json, ensure_ascii=False))


def tool_editor_gerar_xml(_data, args):
    validate_layout_name(args.get("layout", ""))
    validate_entrada_name(args.get("arquivo_entrada", ""))
    return run_local_script("layout_formulator.py",
                            ["--layout", args["layout"],
                             "--entrada", args["arquivo_entrada"], "--json"])


def tool_editor_validar_xml(_data, args):
    arquivo = str(args.get("arquivo", ""))
    if not arquivo or "/" in arquivo or "\\" in arquivo or ".." in arquivo \
            or not arquivo.endswith(".xml"):
        raise ValueError(tr("arquivo invalido: use só o nome .xml em vault/saida/, ex.: 1-layout.xml"))
    return run_local_script("validate_xsd.py",
                            ["--xml", arquivo, "--tipo", "auto", "--json"])


def tool_validar_xml_xsd(_data, args):
    arquivo = str(args.get("arquivo", ""))
    if not arquivo or "/" in arquivo or "\\" in arquivo or ".." in arquivo \
            or not arquivo.endswith(".xml"):
        raise ValueError(tr("arquivo invalido: use só o nome .xml em vault/saida/ ou vault/entrada/, ex.: 1-layout.xml"))
    tipo = str(args.get("tipo") or "auto")
    if tipo not in ("auto", "nfe", "enviNFe", "evento", "inutilizacao", "consulta", "status"):
        raise ValueError(tr("tipo invalido: use auto|nfe|enviNFe|evento|inutilizacao|consulta|status"))
    return run_local_script("validate_xsd.py",
                            ["--xml", arquivo, "--tipo", tipo, "--json"])


def _argv_evento(args, transmitir):
    tr("""Monta argv de eventos_nfe.py a partir dos args MCP (sem segredos,
    sem --producao-confirmada: via MCP a producao e bloqueada).""")
    tipo = args["tipo"]
    argv = ["--gerar" if not transmitir else "--transmitir", "--tipo", tipo, "--json"]
    if tipo in ("cancelar", "cce"):
        chave = str(args.get("chave", "")).strip()
        if not chave.isdigit() or len(chave) != 44:
            raise ValueError(tr("chave invalida: use 44 digitos"))
        argv += ["--chave", chave]
        if args.get("n_seq") is not None:
            argv += ["--n-seq", str(int(args["n_seq"]))]
        if tipo == "cancelar":
            if not args.get("nProt"):
                raise ValueError(tr("nProt e obrigatorio para cancelamento"))
            argv += ["--nprot", str(args["nProt"])]
            if not args.get("justificativa"):
                raise ValueError(tr("justificativa (xJust 15-255) e obrigatoria para cancelamento"))
            argv += ["--justificativa", str(args["justificativa"])]
        else:
            if not args.get("correcao"):
                raise ValueError(tr("correcao (xCorrecao 15-1000) e obrigatoria para CC-e"))
            argv += ["--correcao", str(args["correcao"])]
    else:
        for campo in ("serie", "n_ini", "n_fim", "ano", "justificativa"):
            if not args.get(campo):
                raise ValueError(f"{campo} e obrigatorio para inutilizacao")
        argv += ["--serie", str(args["serie"]), "--n-ini", str(args["n_ini"]),
                 "--n-fim", str(args["n_fim"]), "--ano", str(args["ano"]),
                 "--justificativa", str(args["justificativa"])]
    return argv


def tool_evento_gerar_xml(_data, args):
    tipo = args.get("tipo")
    if tipo not in ("cancelar", "cce", "inutilizar"):
        raise ValueError(tr("tipo invalido: use cancelar|cce|inutilizar"))
    return run_local_script("eventos_nfe.py", _argv_evento(args, transmitir=False))


def tool_evento_cancelar_nfe(_data, args):
    args = dict(args, tipo="cancelar")
    return run_local_script("eventos_nfe.py", _argv_evento(args, transmitir=True))


def tool_evento_cce_nfe(_data, args):
    args = dict(args, tipo="cce")
    return run_local_script("eventos_nfe.py", _argv_evento(args, transmitir=True))


def tool_evento_inutilizar_nfe(_data, args):
    args = dict(args, tipo="inutilizar")
    return run_local_script("eventos_nfe.py", _argv_evento(args, transmitir=True))


EXEMPLOS_EVENTO = {
    ("cancelar", "php"): tr("""<?php
// Cancelamento NF-e (tpEvento 110111) — sped-nfe (PHP).
// xJust 15-255, nProt obrigatorio, prazo 24h apos a autorizacao.
// Homologacao primeiro (tpAmb=2). Certificado lido LOCALMENTE.
require 'vendor/autoload.php';
use NFePHP\\NFe\\Tools;
$tools = new Tools($configJson, $certificado); // $configJson com tpAmb=2
$chNFe = 'CHAVE-DE-44-DIGITOS';
$nProt = 'PROTOCOLO-DE-AUTORIZACAO';
$xJust = 'Cancelamento por erro de digitacao no valor';
$resp = $tools->sefazCancela($chNFe, $nProt, $xJust);
// $resp: XML de retorno (retEnvEvento). Confira cStat=135 (evento registrado).
"""),
    ("cancelar", "ts"): tr("""// Cancelamento NF-e (tpEvento 110111) — NFeWizard (TypeScript).
// xJust 15-255, nProt obrigatorio, prazo 24h apos a autorizacao.
import NFeWizard from 'nfewizard-io';
const nfeWizard = new NFeWizard();
await nfeWizard.NFE_LoadEnvironment({ config: { /* certificado local, ambiente: 2 */ } });
const resp = await nfeWizard.NFE_RecepcaoEvento({
  chNFe: 'CHAVE-DE-44-DIGITOS',
  tpEvento: '110111',
  nProt: 'PROTOCOLO-DE-AUTORIZACAO',
  xJust: 'Cancelamento por erro de digitacao no valor',
});
// Confira cStat=135 (evento registrado) no retorno.
"""),
    ("cce", "php"): tr("""<?php
// Carta de Correcao (tpEvento 110110) — sped-nfe (PHP).
// xCorrecao 15-1000, max. 20 CC-e por NF-e. NAO corrige base/aliquota/
// quantidade/valor/destinatario. xCondUso e texto fixo do leiaute.
require 'vendor/autoload.php';
use NFePHP\\NFe\\Tools;
$tools = new Tools($configJson, $certificado); // tpAmb=2 em homologacao
$chNFe = 'CHAVE-DE-44-DIGITOS';
$xCorrecao = 'Correcao do endereco do destinatario, sem alterar valores fiscais.';
$resp = $tools->sefazCCe($chNFe, $xCorrecao);
// Confira cStat=135 (evento registrado).
"""),
    ("cce", "ts"): tr("""// Carta de Correcao (tpEvento 110110) — NFeWizard (TypeScript).
// xCorrecao 15-1000, max. 20 CC-e por NF-e. NAO corrige base/aliquota/
// quantidade/valor/destinatario.
import NFeWizard from 'nfewizard-io';
const nfeWizard = new NFeWizard();
await nfeWizard.NFE_LoadEnvironment({ config: { /* certificado local, ambiente: 2 */ } });
const resp = await nfeWizard.NFE_RecepcaoEvento({
  chNFe: 'CHAVE-DE-44-DIGITOS',
  tpEvento: '110110',
  xCorrecao: 'Correcao do endereco do destinatario, sem alterar valores fiscais.',
});
// Confira cStat=135 (evento registrado) no retorno.
"""),
    ("inutilizar", "php"): tr("""<?php
// Inutilizacao de numeracao — servico proprio NFeInutilizacao (NAO e evento).
// nSerie, nIni, nFin, xJust 15-255, ano. Homologacao primeiro (tpAmb=2).
require 'vendor/autoload.php';
use NFePHP\\NFe\\Tools;
$tools = new Tools($configJson, $certificado);
$resp = $tools->sefazInutiliza(
  1,    // nSerie
  10,   // nNFIni
  12,   // nNFFin
  'Numeracao nao utilizada em homologacao, sem valor fiscal', // xJust
  2026  // ano
);
// Confira cStat=102 (inutilizacao homologada) no retorno.
"""),
    ("inutilizar", "ts"): tr("""// Inutilizacao de numeracao — servico proprio NFeInutilizacao (NAO e evento).
// nSerie, nIni, nFin, xJust 15-255, ano. Homologacao primeiro (ambiente: 2).
import NFeWizard from 'nfewizard-io';
const nfeWizard = new NFeWizard();
await nfeWizard.NFE_LoadEnvironment({ config: { /* certificado local, ambiente: 2 */ } });
// NFeWizard nao expoe inutilizacao diretamente (ate 2.0.0): use o servico
// NFeInutilizacao via SOAP com o certificado local, ou sped-nfe (PHP).
// Parametros: nSerie=1, nNFIni=10, nNFFin=12, ano=2026,
// xJust='Numeracao nao utilizada em homologacao, sem valor fiscal'.
// Confira cStat=102 (inutilizacao homologada) no retorno.
"""),
}


def tool_evento_codigo_exemplo(_data, args):
    tipo = args.get("tipo")
    linguagem = args.get("linguagem")
    codigo = EXEMPLOS_EVENTO.get((tipo, linguagem))
    if codigo is None:
        raise ValueError(tr("tipo invalido (cancelar|cce|inutilizar) ou linguagem invalida (php|ts)"))
    return {"tipo": tipo, "linguagem": linguagem, "codigo": codigo,
            "aviso": tr("Esqueleto de referencia — complete certificado/config localmente e teste em homologacao (tpAmb=2) antes de qualquer uso em producao.")}


def tool_adaptador_homologacao_status(_data, _args):
    return run_local_script("adapter_homologacao.py", ["--status", "--json"])


def tool_adaptador_homologacao_emitir(_data, args):
    if str(args.get("ambiente", "")).lower() == "producao":
        raise ValueError(tr("producao bloqueada neste adaptador: o adaptador de homologacao só emite com tpAmb=2"))
    validate_entrada_name(args.get("arquivo_entrada", ""))
    layout = args.get("layout") or "empresa-padrao.json"
    validate_layout_name(layout)
    return run_local_script("adapter_homologacao.py",
                            ["--emitir", "--entrada", args["arquivo_entrada"],
                             "--layout", layout, "--json"])


def autorizador_para(data, modelo, uf):
    tr("""Resolve UF -> autorizador (ex.: CE -> SVRS no modelo 55).""")
    key = "nfe" if modelo == "55" else "nfce"
    mapa = data[key].get("uf_para_autorizador", {})
    uf = uf.upper()
    if uf in data[key]["autorizadores"]:
        return uf
    return mapa.get(uf)


def tool_list_endpoints(data, args):
    out = {"nfe_versao": data.get("nfe_versao"), "servicos": data["nfe"]["servicos"]}
    for modelo, key in (("55", "nfe"), ("65", "nfce")):
        if args.get("modelo") and args["modelo"] != modelo:
            continue
        auths = {}
        for auth, envs in data[key]["autorizadores"].items():
            auths[auth] = {}
            for env, svcs in envs.items():
                if args.get("ambiente") and args["ambiente"] != env:
                    continue
                auths[auth][env] = {tag: info.get("url") for tag, info in svcs.items()}
        out[f"modelo_{modelo}"] = auths
    out["nfse_nacional"] = {
        "sefin_producao": data["nfse_nacional"]["sefin"]["producao"],
        "sefin_producao_restrita": data["nfse_nacional"]["sefin"]["producao_restrita"],
        "adn_producao": data["nfse_nacional"]["adn"]["producao"],
        "adn_producao_restrita": data["nfse_nacional"]["adn"]["producao_restrita"],
        "endpoints": data["nfse_nacional"]["endpoints"],
    }
    out["alertas"] = data.get("alertas", [])
    return out


def tool_resolve_endpoint(data, args):
    modelo = args.get("modelo", "55")
    key = "nfe" if modelo == "55" else "nfce"
    auth = autorizador_para(data, modelo, args["uf"])
    if auth is None:
        return {"erro": f"UF/autorizador desconhecido: {args['uf']}", "modelo": modelo}
    envs = data[key]["autorizadores"].get(auth, {})
    env = envs.get(args["ambiente"], {})
    # Aceita tanto o nome do servico quanto a tag do wsnfe.
    servico = args["servico"]
    info = env.get(servico)
    if info is None:
        for tag, v in env.items():
            if tag.lower() == servico.lower():
                info, servico = v, tag
                break
    if info is None:
        return {"uf": args["uf"], "autorizador": auth, "ambiente": args["ambiente"],
                "servico": args["servico"], "modelo": modelo, "url": None,
                "nota": "Servico nao oferecido por este autorizador/ambiente. "
                        "Ex.: NFeConsultaCadastro nao existe em AM, MG, SVAN e em RS/SVRS-homologacao."}
    result = {"uf": args["uf"], "autorizador": auth, "ambiente": args["ambiente"],
              "servico": servico, "modelo": modelo,
              "method": info.get("method"), "operation": info.get("operation"),
              "versao": info.get("version"), "url": info.get("url"),
              "wsdl": (info["url"] + "?wsdl") if info.get("url") else None}
    # Divergencia conhecida: portal SVRS diz que ConsultaCadastro nao existe
    # em homologacao para RS/SVRS, mas o wsnfe traz URL. Avisar, nao esconder.
    if (servico == "NfeConsultaCadastro" and auth in ("SVRS", "RS")
            and args["ambiente"] == "homologacao" and info.get("url")):
        result["aviso_divergencia"] = (
            "O portal SVRS indica ConsultaCadastro AUSENTE em homologacao para RS/SVRS, "
            "mas o wsnfe do sped-nfe traz URL. Conferir no portal SVRS antes de usar.")
    return result


def tool_nfe_servicos(data, _args):
    return {
        "versao": data.get("nfe_versao"),
        "servicos": data["nfe"]["servicos"],
        "servicos_extras_an": data["nfe"]["servicos_extras_an"],
        "excecoes_contagem_servicos": data["nfe"]["excecoes_contagem_servicos"],
        "consulta_cadastro_ausente": data["nfe"]["consulta_cadastro_ausente"],
        "eventos": data["nfe"]["eventos"],
        "schemas_pl_corrente": data.get("schemas_pl", {}).get("corrente"),
    }


def tool_nfse_endpoints(data, args):
    eps = data["nfse_nacional"]["endpoints"]
    if args.get("base"):
        eps = [e for e in eps if e.get("base") == args["base"]]
    return {"sefin": data["nfse_nacional"]["sefin"],
            "adn": data["nfse_nacional"]["adn"],
            "endpoints": eps,
            "eventos": data["nfse_nacional"]["eventos"],
            "danfse": data["nfse_nacional"]["danfse"],
            "auth": data["auth"]["nfse_nacional"]}


def tool_emitir_checklist(data, args):
    modelo = args.get("modelo", "55")
    base = [
        tr("1. Homologacao primeiro (tpAmb=2): emita em homologacao e confira o retorno antes de qualquer nota em producao."),
        tr("2. Certificado digital ICP-Brasil A1 valido (NF-e/NFC-e/NFS-e). A3 nao e suportado diretamente pelas libs — exige middleware do token."),
        tr("3. Schemas no Pacote de Liberacao Nº 010h v1.03 (13/11/2026) — versao corrente confirmada."),
        tr("4. Manual de Orientacao do Contribuinte (26/06/2025) e NTs aplicaveis ao seu caso."),
        tr("5. Resolver o endpoint certo por UF + ambiente + modelo (tool resolve_endpoint) — nao fixar URL na mao."),
        tr("6. Assinar o XML (XMLDSig) e guardar XML autorizado + protocolo."),
        tr("7. Alertas: SVC-AN em producao descontinuada em 11/02/2025 (usar SVAN); DANFSe via API suspenso em 03/08/2026 (gerar localmente); NT 2023.002 anuncia o fim de NFeRetAutorizacao e NFeInutilizacao."),
    ]
    if modelo == "nfse":
        base += [
            tr("8. NFS-e: montar a DPS, assinar, compactar em GZip + Base64 e enviar com POST /nfse a SEFIN Nacional (producao restrita primeiro)."),
            tr("9. NFS-e: consultar com GET /nfse/{chaveAcesso}; eventos com POST /nfse/{chaveAcesso}/eventos (cancelamento 101101)."),
            tr("10. NFS-e: desde 01/11/2026, ME/EPP do Simples Nacional emitem pelo Emissor Nacional (Res. CGSN 191/2026)."),
        ]
    elif modelo == "65":
        base += [tr("8. NFC-e: CSC/token cadastrado na SEFAZ; QR Code conforme leiaute.")]
    else:
        base += [tr("8. NF-e: lote com indSinc conforme o fluxo; consultar recibo com NFeRetAutorizacao quando assincrono."),
                 tr("9. NF-e: eventos (cancelamento 110111, CC-e 110110) via NFeRecepcaoEvento.")]
    return {"modelo": modelo, "checklist": base, "alertas": data.get("alertas", [])}



def tool_list_other_dfe(_data, args):
    other = load_other_dfe()
    docs = other.get("documentos", [])
    if args.get("documento"):
        q = args["documento"].lower().replace("-", "").replace(" ", "")
        docs = [d for d in docs
                if d.get("sigla", "").lower().replace("-", "") == q
                or d.get("modelo", "") == q]
    if args.get("status"):
        docs = [d for d in docs if d.get("status") == args["status"]]
    return {"fonte": other.get("fonte"), "gerado_em": other.get("gerado_em"),
            "aviso": other.get("aviso"), "documentos": docs}


def tool_check_updates(data, args):
    tr("""Versao MCP do check: roda scripts/local/monitorar.py (P1, hash SHA-256
    das fontes oficiais, snapshots.json + changes.json) e devolve o check.
    live=false le apenas o ultimo check gravado. Interface mantida:
    {data, nivel, pl_local, pl_visto, paginas, sinais, recomendacao}.""")
    live = args.get("live", True)
    if live:
        res = run_local_script("monitorar.py", ["--json"], timeout=180)
        if res.get("status") == "erro":
            return res
        return res
    last = ROOT / "data" / "last_check.json"
    if last.exists():
        check = json.loads(last.read_text(encoding="utf-8"))
        try:
            changes = json.loads((ROOT / "data" / "changes.json").read_text(encoding="utf-8"))
            check["ultimas_mudancas"] = changes[-20:] if isinstance(changes, list) else []
        except Exception:
            check["ultimas_mudancas"] = check.get("ultimas_mudancas", [])
        try:
            snaps = json.loads((ROOT / "data" / "snapshots.json").read_text(encoding="utf-8"))
            check["fontes_monitoradas"] = len(snaps) if isinstance(snaps, dict) else 0
        except Exception:
            pass
        return check
    return {"status": "erro",
            "erro": tr("Sem check anterior gravado e live=false. Rode com live=true ou scripts/local/monitorar.py."),
            "nivel": "UNKNOWN"}


HANDLERS = {
    "list_endpoints": tool_list_endpoints,
    "resolve_endpoint": tool_resolve_endpoint,
    "nfe_servicos": tool_nfe_servicos,
    "nfse_endpoints": tool_nfse_endpoints,
    "emitir_checklist": tool_emitir_checklist,
    "check_updates": tool_check_updates,
    "list_other_dfe": tool_list_other_dfe,
    "emitir_nfe_local": tool_emitir_nfe_local,
    "emitir_nfse_local": tool_emitir_nfse_local,
    "consultar_nota_local": tool_consultar_nota_local,
    "gestor_resumo": tool_gestor_resumo,
    "auditar_local": tool_auditar_local,
    "editor_listar_layouts": tool_editor_listar_layouts,
    "editor_carregar_layout": tool_editor_carregar_layout,
    "editor_salvar_layout": tool_editor_salvar_layout,
    "editor_gerar_xml": tool_editor_gerar_xml,
    "editor_validar_xml": tool_editor_validar_xml,
    "adaptador_homologacao_status": tool_adaptador_homologacao_status,
    "adaptador_homologacao_emitir": tool_adaptador_homologacao_emitir,
    "validar_xml_xsd": tool_validar_xml_xsd,
    "evento_gerar_xml": tool_evento_gerar_xml,
    "evento_cancelar_nfe": tool_evento_cancelar_nfe,
    "evento_cce_nfe": tool_evento_cce_nfe,
    "evento_inutilizar_nfe": tool_evento_inutilizar_nfe,
    "evento_codigo_exemplo": tool_evento_codigo_exemplo,
}


def handle(message):
    method = message.get("method")
    msg_id = message.get("id")
    if method == "initialize":
        params = message.get("params", {}) or {}
        requested = params.get("protocolVersion")
        negotiated = (requested if requested in SUPPORTED_PROTOCOL_VERSIONS
                      else DEFAULT_PROTOCOL_VERSION)
        return {"jsonrpc": "2.0", "id": msg_id, "result": {
            "protocolVersion": negotiated,
            "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
            "serverInfo": {"name": "fiscal-nfe-nfse", "version": SERVER_VERSION},
            "instructions": INSTRUCTIONS}}
    if method in ("notifications/initialized", "notifications/cancelled"):
        # notifications nao tem resposta; cancelled apenas encerra o pedido
        # do cliente — nada a desfazer aqui (todas as tools sao leitura).
        return None
    if method.startswith("notifications/"):
        return None
    if method == "resources/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"resources": RESOURCES}}
    if method == "resources/read":
        uri = (message.get("params", {}) or {}).get("uri")
        if uri == "fiscal://seguranca-criptografia":
            return {"jsonrpc": "2.0", "id": msg_id, "result": {"contents": [
                {"uri": uri, "mimeType": "text/plain", "text": SEGURANCA_TEXTO}]}}
        if uri == "fiscal://doacao":
            return {"jsonrpc": "2.0", "id": msg_id, "result": {"contents": [
                {"uri": uri, "mimeType": "text/plain", "text": DOACAO_TEXTO}]}}
        mapping = {"fiscal://endpoints.json": DATA_FILE,
                   "fiscal://other-dfe.json": OTHER_DFE_FILE}
        path = mapping.get(uri)
        if path is None or not path.exists():
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32602, "message": f"resource desconhecido: {uri}"}}
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"contents": [
            {"uri": uri, "mimeType": "application/json",
             "text": path.read_text(encoding="utf-8")}]}}
    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"prompts": PROMPTS}}
    if method == "prompts/get":
        params = message.get("params", {}) or {}
        if params.get("name") != "emitir_checklist":
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32602, "message": f"prompt desconhecido: {params.get('name')}"}}
        modelo = (params.get("arguments", {}) or {}).get("modelo", "55")
        return {"jsonrpc": "2.0", "id": msg_id, "result": {
            "description": tr("Checklist de pre-emissao para o modelo pedido."),
            "messages": [{"role": "user", "content": {"type": "text", "text":
                tr("Antes de emitir (modelo ") + str(modelo) +
                tr("): rode a tool emitir_checklist com modelo=") + str(modelo) +
                tr(", confira homologacao (tpAmb=2) primeiro, certificado A1 valido e "
                   "schemas PL_010h v1.03. Este pacote E um emissor completo: o MCP "
                   "orquestra a emissao e os scripts locais (layout_formulator, "
                   "sign_nfe, send_nfe, send_nfse) geram, assinam e transmitem — "
                   "em homologacao por padrao; producao exige terminal local com "
                   "--producao-confirmada. O usuario interage pelo servidor "
                   "emissor localhost (http://127.0.0.1:8765) ou por vault/entrada/.\n\n"
                   "Apoie o projeto: ") + DOACAO_TEXTO +
                "\n\n" + SEGURANCA_RESUMO}}]}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = message.get("params", {})
        name = params.get("name")
        args = params.get("arguments", {}) or {}
        # Fronteira de segredos: recusa antes de qualquer handler, sem logar o valor.
        try:
            reject_sensitive_args(args)
        except ValueError as exc:
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32602, "message": str(exc)}}
        handler = HANDLERS.get(name)
        if handler is None:
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32602, "message": f"tool desconhecida: {name}"}}
        try:
            data = None if name == "list_other_dfe" else load_data()
            result = handler(data, args)
        except Exception as exc:  # noqa: BLE001 - erro vira resposta JSON-RPC, nao crash
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32603, "message": str(exc)}}
        tool_def = next((t for t in TOOLS if t["name"] == name), {})
        payload = {"content": [{"type": "text",
                                "text": json.dumps(result, ensure_ascii=False, indent=2)}]}
        if "outputSchema" in tool_def and isinstance(result, dict):
            payload["structuredContent"] = result
        return {"jsonrpc": "2.0", "id": msg_id, "result": payload}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    return {"jsonrpc": "2.0", "id": msg_id,
            "error": {"code": -32601, "message": f"method desconhecido: {method}"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(message)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
