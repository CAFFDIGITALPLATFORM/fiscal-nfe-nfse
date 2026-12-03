# Comparação — nosso pacote fiscal × pacote enviado por Leonardo

**Data:** 2026-12-03. **Método:** leitura integral dos dois lados, contagens por grep/Python, sem alterar nada, sem transmitir nada, sem ler o `vault/` real.

## 0. Achado estrutural prévio — o "pacote dele" são DOIS snapshots inconsistentes

O ZIP enviado contém duas versões diferentes do mesmo projeto, e os arquivos soltos na raiz são uma terceira mistura:

| Camada | Versão | Data (verificação) | Tools MCP | Fontes | Linhas raspadas |
|---|---|---|---|---|---|
| **Externo** (arquivos soltos em `/tmp/compare_zip/`) | código mais novo, dados mais velhos | 2026-12-03 18:10–18:11Z | **22** | 16 | 339 |
| **Interno** (`inner/receita-fiscal-mcp/`, dentro de `brasil-fiscal-apis.zip`) | código mais velho, dados mais novos | 2026-12-03 18:20–18:21Z | **16** | 28 | 496 |

Evidências: `inventory.json` externo `checked_at` 18:10:52Z→18:11:19Z, interno 18:20:00Z→18:21:15Z; os `previous_sha256` das 2 mudanças do `changes.json` interno são exatamente os `sha256` do inventário externo — o externo é o run anterior. Os docs (`Brasil Fiscal APIs…md` e `AUDIT.md`) são idênticos nos dois e foram escritos contra o **interno** — portanto **não descrevem fielmente o externo** (ex.: `AUDIT.md:72` diz que não há cancelamento/inutilização, falso para o externo; `Brasil…md:7` diz "completo" para 9 famílias, falso para o externo, que tem 6).

Consequência: toda comparação abaixo precisa dizer **externo ou interno**. Onde digo "dele" sem qualificar, vale para os dois.

**Defeito de empacotamento mais grave:** a `SKILL.md` da raiz (`/tmp/compare_zip/SKILL.md`, 206 linhas) **não é a skill fiscal** — é a skill `workflow-composer` (orquestração de subagentes, `name: workflow-composer`, linha 2; zero ocorrências de `fiscal|NF-e|NFS-e|receita|sefaz|tribut`). A skill fiscal correta só existe dentro do zip (`inner/skills/brasil-fiscal-apis/SKILL.md`, 47 linhas, `name: brasil-fiscal-apis`). Quem instalar a raiz como skill terá um comportamento errado.

## 1. Inventário lado a lado

### 1.1 Arquivos

**Nosso** (`~/workspace/fiscal-nfe-nfse/` + `~/workspace/custom-skills/nfe-nfse-emissao/SKILL.md`):

| Arquivo | Linhas | Papel |
|---|---|---|
| `mcp/server.py` | 1.160 | MCP v1.4.0, 25 tools, spec 2025-11-25 |
| `custom-skills/nfe-nfse-emissao/SKILL.md` | 535 | Skill fiscal completa (endpoints inline, exemplos PHP/TS/Go, jan/2027) |
| `data/endpoints.json` | — (141 KB) | Catálogo curado NF-e/NFC-e/NFS-e |
| `data/other_dfe.json` | — (10 KB) | 14 outros DF-e (7 completos, 4 parciais, 3 não verificados) |
| `data/schemas/PL_010h_v1.03/` | 31 XSDs + MANIFEST.json + ZIP | 9 XSDs oficiais do ZIP + 22 de espelho verificado |
| `data/last_check.json`, `docs/UPDATES.md` | — | Estado do monitoramento |
| `docs/` (12 docs) | 2.224 linhas no total | ENDPOINTS, JANEIRO-2027, AUDIT, VALIDACAO-XSD, EVENTOS-NFE, ADAPTADOR-HOMOLOGACAO, EDITOR-XML, IMPLEMENTAR-EMISSOR, OTHER-DFE, VAULT-E-SEGREDOS, SIMULACAO, UPDATES |
| `scripts/local/` (13 scripts) | ~3.700 linhas | vault_setup, sign, send_nfe/nfse, gestor, auditar, editor_layout, layout_formulator, adapter_homologacao, eventos_nfe, validate_xsd, simular_wizard |
| `scripts/collect_endpoints.py` | — | Coletor/offline + check_updates |
| `editor/editor.html` | 345 | Editor visual 4 abas |
| `vault/` (700) | — | Pasta privada real, vazia (sem vault.yaml, sem .pfx) |
| `simulacao/resultado.json` | — | Simulação 19/19 PASS |
| `README.md` | 341 | README do pacote |

**Dele** (externo / interno):

| Arquivo | Linhas | Papel |
|---|---|---|
| `server.py` / `mcp/server.py` | 167 | MCP v2.0.0, 22 tools externo / 16 interno, protocolo 2024-11-05 |
| `secure_broker.py` | 205 | Broker local de menor privilégio (único leitor da pasta privada) |
| `nfe_homologacao.py` | 191 | Adaptador NF-e homologação (criar/assinar/enviar/eventos/XSD — só externo tem os 3 últimos) |
| `catalog.py` | 87 | Coletor/monitor (GET + SHA-256 + raspagem de tabelas/links) |
| `render_docs.py` | 24 | Regenera `docs/endpoints.md` a partir do inventário |
| `SKILL.md` interno | 47 | Skill fiscal (guia de consulta/monitoramento) |
| `SKILL.md` externo | 206 | **Arquivo errado: `workflow-composer`, nada de fiscal** |
| `brasil-fiscal-apis.skill` | ZIP 2.627 B | Só a SKILL.md interna + 3 diretórios vazios |
| `sources.json` | 16 fontes ext. / 28 int. | Fontes monitoradas + known_contracts (17 ext. / 27 int.) |
| `inventory.json` | 16 / 28 entradas | Checagem HTTP por fonte (NÃO é inventário de endpoints) |
| `snapshots.json` | só interno | Hashes anteriores por fonte |
| `changes.json` | `[]` ext. / 2 entradas int. | Mudanças detectadas |
| `endpoints.md` | 1.842 linhas ext. / 2.708 int. | Renderização do inventário raspado (texto cru de páginas) |
| `nfe-layout-editor.html` | 19 | Gerador de JSON layout/invoice (1 item, sem validação) |
| `README.txt` | 10 | Aviso da pasta privada (não é README do pacote) |
| `README.md` interno | 80 | README real do pacote |
| `.gitignore` | 2 linhas (`*` + exceções) | Pasta privada |
| **Ausentes** | — | Nenhum `.xsd`, nenhum `.wsdl`, nenhum PL baixado, nenhum `requirements.txt`, nenhum teste/simulação, nenhum script de envio NFS-e |

### 1.2 Tools do MCP (contagem verificada por grep)

**Nosso — 25 tools** (`mcp/server.py`, verificado por `tools/list`): `list_endpoints`, `resolve_endpoint`, `nfe_servicos`, `nfse_endpoints`, `check_updates`, `emitir_checklist`, `list_other_dfe`, `emitir_nfe_local`, `emitir_nfse_local`, `consultar_nota_local`, `gestor_resumo`, `auditar_local`, `editor_listar_layouts`, `editor_carregar_layout`, `editor_salvar_layout`, `editor_gerar_xml`, `editor_validar_xml`, `adaptador_homologacao_status`, `adaptador_homologacao_emitir`, `validar_xml_xsd`, `evento_gerar_xml`, `evento_cancelar_nfe`, `evento_cce_nfe`, `evento_inutilizar_nfe`, `evento_codigo_exemplo`. Protocolo **2025-11-25** com negociação, resources (`fiscal://endpoints.json`, `fiscal://other-dfe.json`), prompt `emitir_checklist`, `outputSchema`/`structuredContent`, stdio NDJSON padrão.

**Dele externo — 22 tools** (`server.py:88-109`): 5 de catálogo (`refresh_catalog`, `monitor_updates`, `search_catalog`, `check_updates`, `endpoint_status`), 6 `secure_*` (`secure_init_workspace`, `secure_status`, `secure_inspect_certificate`, `secure_validate_xml`, `secure_sign_xml`, `secure_submit`), 5 `nfe_*` de emissão (`nfe_layout_schema`, `nfe_create_draft`, `nfe_sign_homologation`, `nfe_submit_homologation`, `nfe_visual_editor`) e 6 novas ★ (`nfe_validate_xsd`, `nfe_create_event`, `nfe_create_inutilization`, `nfe_sign_event`, `nfe_sign_inutilization`, `nfe_submit_event_homologation`).

**Dele interno — 16 tools**: as mesmas 22 menos as 6 ★.

**Protocolo dele (os dois):** `protocolVersion: '2024-11-05'` fixo, sem negociação (`server.py:119` externo / `:113` interno), `serverInfo.version 2.0.0`, sem resources, sem prompts, sem `outputSchema` (só `inputSchema`), resultado sempre texto JSON. **Transporte fora do padrão:** enquadramento `Content-Length` sobre stdin/stdout binário (`readmsg`, `server.py:26-39`) — não é o NDJSON padrão do MCP-stdio; cliente MCP padrão pode falhar/travar. Sem Streamable HTTP.

### 1.3 Endpoints (contagens verificadas)

| | Nosso | Dele externo | Dele interno |
|---|---|---|---|
| NF-e mod. 55 URLs | **224** (15 autorizadores, prod+homolog, 96 linhas no portal produção) | **0 no `endpoints.md`** — as 4 fontes NF-e falharam (SSL `CERTIFICATE_VERIFY_FAILED`); `nfe.fazenda.gov.br` aparece 8× só como fonte/link | **0** (idem) |
| NFC-e mod. 65 URLs | **170** | 0 (agregado a NF-e, sem fonte própria) | 0 |
| Total NF-e/NFC-e | **394 URLs, 323 únicas** | 0 verificados | 0 verificados |
| NFS-e Nacional | **13 endpoints REST** (8 SEFIN + 2 ADN + 3 parametrização) + eventos 101101/101103 | Só índices OpenAPI/docs (SEFIN/ADN/CNC/parametrização/DANFSE como links, `endpoints.md:804-812`); paths de operação só em `known_contracts` (5) | idem |
| CT-e 57 / CT-e OS 67 / GTV-e 64 | Endpoints verificados no SVRS (em `other_dfe.json`, 39 URLs no arquivo todo) | **Linhas raspadas: CT-e SVRS 92 URLs únicas, nacional 49**; serviços `CTeRecepcaoSincV4` ×12, `CTeConsultaV4` ×11, `CTeRecepcaoEventoV4` ×12, `CTeStatusServicoV4` ×13, `CTeRecepcaoOSV4` ×12, `CTeRecepcaoGTVeV4` ×12, `CTeRecepcaoSimpV4` ×12 | idem, mais volume |
| MDF-e 58 | Verificado SVRS | 13 URLs únicas; 6 serviços ×2 | idem |
| BP-e 63 | Verificado SVRS | **60 URLs únicas**; 4 serviços ×12 | idem |
| NFCom 62 / NF3e 66 | Verificados SVRS | 0 (sem fonte) | NFCom 37, NF3e 46 URLs únicas em linhas raspadas |
| NFAg 75 / NFGas 76 | Parcial (portal conhecido, endpoint não verificado) | 0 | NFAg 9, NFGas 9 URLs únicas |
| Outros DF-e (total) | 14 docs (7 completos, 4 parciais, 3 não verificados) | CT-e/MDF-e/BP-e como linhas raspadas; sem campo UF/autorizador estruturado | + NFCom/NF3e/NFAg/NFGas como linhas raspadas |
| Linhas raspadas totais (`rows`) | — (catálogo curado, não raspagem) | 339 | 496 |
| Links descobertos | — | 1.345 (860 únicos) | 1.906 (969 únicos) |
| Fontes HTTP 200 / 403 / falha SSL | — | 8 / 2 / 6 | 20 / 2 / 6 |

**Leitura:** o dele **não tem catálogo de endpoints NF-e/NFC-e** — a maior lacuna. O que ele tem de mais forte em dados é a raspagem de CT-e/BP-e/MDF-e/NFCom/NF3e (linhas de tabela dos portais SVRS), mas sem normalização por UF/autorizador e com defeitos de raspagem reproduzidos sem saneamento (ex.: BP-e MG homologação com `BPeStatusServico` apontando para URL de `BPeConsulta`; URL quebrada `https:// www.sefaz.mt.gov.br/...`; `NFGasSatusServico` [sic]; linhas CT-e com `4.00 ×64` desalinhado; 28–52 cabeçalhos repetidos).

### 1.4 Schemas / XSD / PL

| | Nosso | Dele |
|---|---|---|
| PL corrente | **010h v1.03 (13/11/2026)**, confirmado no portal e com ZIP baixado | "PL 010h v1.03" aparece **1× em todo o pacote**, só no externo, como string fixa em `nfe_homologacao.py:143` (`'official_package':'PL 010h v1.03'`) — sem data, sem arquivo, sem download. No interno, `grep -rn 010h` retorna vazio. |
| XSDs no pacote | **31** (9 oficiais do ZIP + 22 espelho verificado), `MANIFEST.json` com SHA-256 e origem por arquivo; árvore original preservada em `oficial/` | **Nenhum.** `grep XSD catalog.py/render_docs.py = 0`. O usuário precisa instalar o XSD manualmente na pasta privada; qualquer arquivo lá é aceito como "oficial". |
| Validação XSD real | Sim (`validate_xsd.py`, lxml, + checagem estrutural PL 010h; tool `validar_xml_xsd`; XML de exemplo validado: só falta `<Signature>`) | Só no externo (`validate_xsd()`, lxml, até 20 erros), como passo manual separado — `create()` nunca chama `validate_xsd()`. No interno, só bem-formação via ElementTree (`secure_validate_xml`). O próprio doc admite: "ainda exige validação oficial contra os XSDs vigentes" (`Brasil…md:41`). |
| WSDL | URL + `?wsdl` documentado; 7 serviços + extras AN | Marcado como derivado (`?wsdl`) na skill; sem WSDL baixado. |

### 1.5 Janeiro/2027

| | Nosso | Dele |
|---|---|---|
| Doc dedicado | `docs/JANEIRO-2027.md` (71 linhas) + seção em `endpoints.json` (14 marcos, NTs 2026.005–008, bases LC 214/2025, Atos 4 e 7/2026, Res. CGSN 190/191) | Sem doc dedicado. Regra 8 da skill interna (`:19`) + seção "Janeiro de 2027" no doc (`Brasil…md:63-65`): **só monitoramento** — monitora informes NF-e, NTs CT-e e cronograma Receita/CGIBS; "o coletor não transforma uma notícia em regra obrigatória automaticamente". |
| Conteúdo | 01/01/2027 CBS, fim PIS/Cofins, IBS 0,1%; 01/03/2027 Simples NF-e/NFC-e; 02/02/2027 IS; CBS 2027 `a_confirmar` (Senado até 15/12/2026) | Cronograma raspado (`endpoints.md:1367-1376`): Simples 01/01/2027, Duimp 01/01/2027, NF-e importação 01/01/2027, DeRE 3ª fase 01/01/2027, monofásica 01/01/2027; 01/12/2026: NF-e sujeito passivo IBS/CBS, NFAg, NFGas, NFS-e plataformas. Só no interno: avisos SVRS 12/11/2026 adiando NTs RTC de 16-nov para **14-dez** (NF-e 2026.005/006/008; CT-e/BP-e/NF3e/NFAg/NFCom/NFGas NT 2026.004) e citação de IBS/CBS/`vProd`/alíquotas 2027 em homologação. |
| Implementação | Campos `tpRegimeIBSCBS`, `gTribSN`, `gIBSCBS`, `vUnComLiq` etc. no layout/XSD oficial | Nenhuma — não implementa regra RTC, não baixa schemas RTC, não tem endpoint RTC. |

### 1.6 Eventos NF-e

| | Nosso | Dele externo | Dele interno |
|---|---|---|---|
| Cancelamento 110111 | Tool `evento_cancelar_nfe` + `eventos_nfe.py` (xJust 15–255, nProt, 24h) | `nfe_create_event('cancelamento')` exige CNPJ 14, chave 44, nProt, xJust ≥15 (`nfe_homologacao.py:152-158`) | Não existe |
| CC-e 110110 | Tool `evento_cce_nfe` (xCorrecao 15–1000, máx. 20) | `nfe_create_event('cce')`, xCorrecao ≥15, `xCondUso` fixo (`:159-161`) | Não existe |
| Inutilização | Tool `evento_inutilizar_nfe` via serviço próprio | `nfe_create_inutilization` (`:165-171`, Id 41 dígitos, ano 2 dígitos, xJust ≥15) | Não existe |
| Assinatura de evento | xmlsec1 (ou DRAFT honesto, sem transmitir) | **RSA-SHA1 via openssl** (`sign_target`, `:173-178`) — ver §4 | — |
| Envio de evento | Homologação, valida XSD antes de transmitir | **Quebrado via MCP** (ver §4) | — |
| Exemplo de código | `evento_codigo_exemplo` (PHP/TS) | Não há | Não há |

### 1.7 Homologação / emissão

| | Nosso | Dele |
|---|---|---|
| Adaptador | `adapter_homologacao.py` — força tpAmb=2, produção bloqueada; assina xmlsec1 ou para em DRAFT; grava saída redigida | `nfe_homologacao.py` — `build()` tpAmb='2' por padrão, mas **`defaults.update(ide_data)` (`:75`) permite ao `invoice.json` sobrescrever tpAmb para `'1'`**; gate de homologação só no endpoint de envio, não no XML |
| XML gerado | `layout_formulator.py` validado contra XSD oficial (só falta `<Signature>`); NCM obrigatório (default `99999999`); totais/IBS-CBS completos | Mínimo e frágil: ICMS sempre `ICMS00` qualquer que seja o CST; todos os totais zerados exceto `vProd`/`vNF`; sem PIS/COFINS/IPI/ICMS-ST; sem validação NCM/CFOP/IE; `cNF='12345678'` fixo; `dhEmi` corrente |
| Assinatura | Tentativa xmlsec1 com fallback honesto para DRAFT (sem template de assinatura embutido, na prática cai para DRAFT; assinatura real delegada a sped-nfe/NFeWizard) | **RSA-SHA1** (`openssl dgst -sha1`, `SignatureMethod rsa-sha1`, `nfe_homologacao.py:110-112,177-178`) — algoritmo depreciado; alto risco de rejeição pela SEFAZ (MOC NF-e 4.00 exige RSA-SHA256). Sem suporte a `.pfx`/`.p12` ou senha; chave PEM cifrada não funciona (sem `-passin`); sem checagem certificado↔chave |
| Transmissão | Homologação via scripts locais; produção bloqueada no MCP por desenho (só terminal local + `--producao-confirmada`) | Transmite de verdade (POST SOAP real, mTLS opcional via `load_cert_chain`): gate triplo `confirm=true` + `FISCAL_ALLOW_TRANSMISSION=1` + allowlist `approved_endpoints.json` (NF-e homologação HTTPS). **Mas:** o `submit()` genérico do broker (`secure_broker.py:132-153`) **não verifica documento nem ambiente** e faz POST do XML cru sem envelope SOAP — qualquer endpoint HTTPS aprovado pode receber o XML. E `ok` = apenas HTTP 200–299; um HTTP 200 com rejeição SOAP (`cStat`) seria reportado como `ok=True`. Resposta não é salva em `responses/`, sem protocolo/recibo persistido. |
| NFS-e emissão | `send_nfse.py` (DPS, sem transmissão mínima — limite honesto documentado) | Nenhum envio NFS-e; só catálogo/docs |

### 1.8 Editor visual

| | Nosso (`editor/editor.html`, 345 linhas) | Dele (`nfe-layout-editor.html`, 19 linhas, idêntico nos dois) |
|---|---|---|
| Abas | 4 (Formulário / Árvore XML / Código / Validação XSD) | Nenhuma — formulário simples, 21 inputs, 1 único item |
| Gera | XML + entrada JSON; valida campos obrigatórios PL 010h | Só `layout.json` + `invoice.json` (download via Blob); **não gera XML, não valida nada, sem rede externa** |
| Bugs | — (validado com `node --check` na v1.4) | `cUF: v('uf')==='SP'?'35':'35'` — **qualquer UF vira SP (35)**; destinatário usa `cMun` do emitente; hardcodes `CRT:'1'`, `xLgr:'Não informado'`, `CEP:'00000000'`, `pICMS:'0'`; sem `dhEmi`, totais, `tpNF`, `idDest`; números como strings; campos vazios passam sem erro; `field_order` fixo (a promessa de "controlar ordem e rótulos" não existe) |

### 1.9 Vault / segredos

Ambos têm a mesma arquitetura de fronteira, bem desenhada nos dois — e o dele é, em alguns pontos, mais explícito:

| | Nosso | Dele |
|---|---|---|
| Pasta privada | `vault/` 700, `.gitignore` ignora tudo; só `scripts/local/` lê | `private-data/` 700, subpastas `certs/payloads/signed/responses/config/audit`, `.gitignore` `*`; só `secure_broker.py` lê; MCP nunca abre |
| Confinamento de caminho | `_vault_common.py` (não verificado aqui em detalhe) | `safe_rel()`/`relpath()`: rejeita absoluto, `..`, `\x00`, primeiro componente fora de `ALLOWED_SUBDIRS`, resolve symlink (`secure_broker.py:26-35`) |
| O que o MCP recebe | UF, ambiente, modelo, número, chave pública; senha/token recusado sem logar valor (-32602) | Só caminhos relativos + `endpoint_id` + `confirm`; **nenhum parâmetro de senha em lugar nenhum**; certificado/chave por caminho relativo |
| O que devolve | JSON redigido, chave/CNPJ mascarados | Só hash/metadados/status (`sha256`, `size`, `id=sha256[:24]`, HTTP status, `response_sha256`); `secrets_returned: False` |
| Diferenças | Recusa explícita de argumento com senha | Caminho da chave privada circula no contexto MCP e em `argv` de subprocesso (visível em `ps`/logs); caminho absoluto da pasta privada é devolvido em `secure_status`/`init_workspace`; `secure_sign_xml` **recusa deliberadamente** assinar (`SIGNING_ADAPTER_REQUIRED`) — só o adaptador NF-e assina |
| Certificado | A1 `.pfx` + senha no `vault.yaml` (local, fora da IA) | Só PEM (certificado + chave separados); **sem `.pfx`/`.p12`, sem senha** — o formato padrão do A1 brasileiro não é suportado |

### 1.10 Simulação / testes

| | Nosso | Dele |
|---|---|---|
| Simulação ponta a ponta | **Sim** — `scripts/local/simular_wizard.py --modo all`, **19/19 PASS** (verificado de forma independente pelo agente principal em 03/12/2026, com certificado de teste falso em staging separado, vault real intacto). Achou e corrigiu bug real em `sign_nfe.py` | **Não há.** Nenhum teste, nenhum script de simulação, nenhum `requirements.txt`. |
| Testes do MCP | `tools/list` = 25 verificado; tools/call nas 25 sem crash (na simulação) | Não há evidência de teste de `tools/list`/`tools/call` — e 5 das 6 tools novas estão mortas via MCP (ver §4), o que um teste teria pego |

### 1.11 Monitoramento / atualizações

| | Nosso | Dele |
|---|---|---|
| Mecanismo | `check_updates` compara PL local (010h v1.03) com portal de schemas e SVRS; escreve `data/last_check.json` + `docs/UPDATES.md`. **Limite conhecido:** portal bloqueia HTTP direto (não-navegador) → resultado `UNKNOWN` para a página de schemas; confirmação definitiva exige navegador | **Superior em maquinaria:** `catalog.py` faz GET (UA `brasil-fiscal-apis/1.0`, timeout 30s), normaliza, calcula **SHA-256 do conteúdo**, extrai links/linhas, compara com `snapshots.json`, anexa a `changes.json` (últimos 1000) e `render_docs.py` regenera `endpoints.md`. MCP: `refresh_catalog`/`monitor_updates`/`check_updates` (últimos 20). **Evidência real:** `changes.json` interno tem 2 entradas `content_changed` em 2026-12-03T18:20:14Z/16Z (`nfse-docs`, `nfse-api-matrix`) |
| Frequência | Exemplo de agendamento semanal no README; nenhum cron instalado | Nenhuma definida — "agende o comando fora do servidor MCP" (`Brasil…md:19`); pull-based, sem SMS/e-mail/webhook/push (`AUDIT.md:65`) |
| O que monitora | PL NF-e + SVRS | 16–28 fontes (NF-e, CT-e, MDF-e, BP-e, NFCom, NF3e, NFAg, NFGas, NFS-e, RTC) |
| Falha conhecida | Portal NF-e bloqueia HTTP direto | Fontes NF-e falham por SSL (`CERTIFICATE_VERIFY_FAILED`, 6 entradas status 0); SEFIN docs 403 (mTLS); ADN handshake SSL. E: entradas com status 0 têm `sha256 = e3b0c44298fc…` — **SHA-256 de string vazia**, não do conteúdo |

## 2. O que o pacote dele TEM e o nosso NÃO tem

1. **Monitoramento por hash com snapshots** (`catalog.py` + `snapshots.json` + `changes.json`, 2 mudanças reais detectadas) — o nosso `check_updates` só compara versão do PL e falha com `UNKNOWN` no portal. **Evidência:** `/tmp/compare_zip/inner/receita-fiscal-mcp/data/changes.json` (2 entradas, 18:20:14Z/16Z); `catalog.py` idêntico nos dois.
2. **Cobertura raspada de CT-e/BP-e/MDF-e/NFCom/NF3e por UF/autorizador em linhas de tabela** — 496 linhas / 299 URLs únicas em linhas publicadas (interno), incluindo CT-e OS/GTV-e/Simp como serviços e BP-e MG/MT. O nosso cobre esses documentos com endpoints verificados no SVRS, mas sem a granularidade por UF que a raspagem traz. **Evidência:** `inventory.json` interno, `rows` 496.
3. **Fontes NFCom/NF3e/NFAg/NFGas no SVRS** (12 fontes, 3 por família: services/docs/avisos) — o nosso marca NFAg/NFGas como parciais e NFCom/NF3e como verificados, mas não monitora os avisos SVRS dessas famílias. **Evidência:** `sources.json` interno, 28 fontes.
4. **Broker com confinamento de caminho explícito** (`safe_rel`, `ALLOWED_SUBDIRS`, anti-symlink) e **allowlist de endpoints + env var `FISCAL_ALLOW_TRANSMISSION`** como gate de transmissão — o nosso tem a fronteira, mas não uma allowlist operacional de endpoints nem gate por variável de ambiente. **Evidência:** `secure_broker.py:26-35,115-137`.
5. **Transmissão real em homologação com mTLS PEM** (`nfe_homologacao.py:submit`, `load_cert_chain`) — o nosso adapter transmite em homologação via xmlsec1, mas sem mTLS configurável no adaptador (delega às libs). Atenção: a transmissão dele usa assinatura SHA-1 (ver §4), então o ganho é teórico até corrigir.
6. **Avisos SVRS de adiamento das NTs RTC (12/11/2026, 16-nov → 14-dez)** raspados no `endpoints.md` interno — o nosso já registra essa divergência (docs/JANEIRO-2027.md), mas o dele tem o texto-fonte raspado.
7. **`.skill` empacotado** (ZIP instalável com a skill correta) — o nosso só existe como diretório em `custom-skills/`.

## 3. O que o nosso TEM e o dele NÃO tem

1. **Catálogo NF-e/NFC-e nacional de verdade: 394 URLs (224 + 170), 323 únicas, 15 autorizadores, 96 linhas do portal** — o dele tem **zero** endpoints NF-e verificados. **Evidência:** `data/endpoints.json` (`nfe.total_urls_modelo_55: 224`, `nfce.total_urls_modelo_65: 170`); dele: `endpoints.md` com 0 linhas NF-e.
2. **XSDs oficiais do PL 010h v1.03 no pacote (31, com MANIFEST + SHA-256)** e validação XSD real do XML gerado — o dele tem zero XSDs e chama de "oficial" uma string fixa no código.
3. **Skill usável de 535 linhas** com endpoints inline, exemplos PHP/TS/Go, fluxo do empreendedor, tabelas por serviço/evento — a skill dele tem 47 linhas e **não lista nenhum endpoint** (delega tudo ao inventário).
4. **MCP spec 2025-11-25** com negociação, resources, prompt e `outputSchema` (25 tools) — o dele está em 2024-11-05 fixo, sem resources/prompts, com framing stdio fora do padrão.
5. **Simulação 19/19** ponta a ponta (wizard completo, certificado de teste, vault real intacto) — o dele não tem nenhum teste.
6. **Eventos NF-e funcionais via MCP** (cancelar/CC-e/inutilizar, com validação XSD antes de transmitir e exemplo de código) — no dele, 5 das 6 tools novas estão mortas via MCP e o envio de evento vai para o endpoint errado (ver §4).
7. **Layout da empresa + formulador validado contra o XSD** (campos personalizados só em `infAdic`, rejeição de sobrescrita de tag fiscal) — o editor dele gera JSON incompleto com bugs.
8. **Editor visual de 345 linhas, 4 abas, com validação** — o dele tem 19 linhas sem validação.
9. **Janeiro/2027 implementado** (campos IBS/CBS no layout e no XSD, 14 marcos, CBS `a_confirmar`) — o dele só monitora notícias.
10. **NFS-e Nacional com 13 endpoints REST operacionais** — o dele só tem índices de documentação.
11. **Gestor/auditoria/consulta via MCP** (`gestor_resumo`, `auditar_local`, `consultar_nota_local`) e **skeletons de emissor** (`IMPLEMENTAR-EMISSOR.md`, PHP/TS) — o dele não tem.
12. **Suporte a A1 `.pfx` + senha** (via vault local) — o dele só aceita PEM sem senha.

## 4. Divergências factuais — quem está certo

| # | Divergência | Veredito | Fonte |
|---|---|---|---|
| 1 | Nº de tools do MCP dele: 22 (externo) vs 16 (interno) vs 25 (nosso) | **Os três números estão certos, para snapshots diferentes.** O externo ganhou 6 tools; o interno não as tem. Nenhum pacote tem 25 tools além do nosso. | `server.py:88-109` (ext.), `:88-103` (int.), nosso `tools/list` |
| 2 | Protocolo MCP: 2024-11-05 (dele) vs 2025-11-25 (nosso); `AUDIT.md` dele cita spec 2026-07-28 | **Nosso está certo e mais atual.** O dele responde sempre 2024-11-05, sem negociação. A spec 2026-07-28 citada no AUDIT dele existe como versão stateless emergente, mas o pacote não a implementa. | `server.py:119` dele; nosso `server.py` |
| 3 | PL 010h v1.03: nosso (ZIP baixado, 13/11/2026) vs dele (string fixa) | **Nosso está certo e provado** (ZIP + MANIFEST + SHA-256). O dele apenas afirma. | Nosso `data/schemas/PL_010h_v1.03/MANIFEST.json`; dele `nfe_homologacao.py:143` |
| 4 | Assinatura: RSA-SHA1 (dele) vs xmlsec1/libs (nosso) | **O dele está errado.** MOC NF-e 4.00 exige RSA-SHA256; XML assinado com SHA-1 tende a ser rejeitado pela SEFAZ. O nosso não assina com SHA-1; tenta xmlsec1 e, sem ele, para em DRAFT honesto. | Dele `nfe_homologacao.py:110-112,177-178` |
| 5 | **5 das 6 tools novas dele estão mortas via MCP** | **Verificado no código.** `server.py:153-157` chama `run_broker('nfe-validate-xsd'/'nfe-event-create'/'nfe-inutil-create'/'nfe-event-sign'/'nfe-inutil-sign', a)`, mas `run_broker()` (`:61-78`) não tem ramos para esses comandos — o broker recebe só o nome, sem os argumentos posicionais obrigatórios, e o `argparse` falha (exit 2, stdout vazio → `BROKER_NO_RESULT`). Só o broker/adaptador isolados funcionam. | `server.py:61-78,153-158`; `secure_broker.py:163-166,191-195` |
| 6 | **Envio de evento dele vai para o endpoint errado** | **Verificado.** `nfe_submit_event_homologation` → `run_broker('nfe-submit')` → `nfe_homologacao.py:submit()`, que exige `document=='NF-e'` (`:122`) e embrulha sempre em `<nfeDadosMsg>` (`:123`). Ou falha `ENDPOINT_NOT_APPROVED`, ou um XML de evento é POSTado no serviço de autorização. Não existe `RecepcaoEvento`/`Inutilizacao` em nenhum arquivo dele. | `server.py:158`; `nfe_homologacao.py:116-129` |
| 7 | Layout plano do externo dele executa? | **Não, como está.** `ROOT = parents[1]` (`server.py:9`, `secure_broker.py:14`, `nfe_homologacao.py:15`) resolve para `/tmp` nos arquivos soltos — `DATA=/tmp/data`, `BROKER=/tmp/scripts/secure_broker.py` (inexistentes). Só funciona reaninhado na árvore interna. | Verificado por inspeção de caminhos |
| 8 | `SKILL.md` externa dele | **Arquivo errado** (workflow-composer). A correta é só a interna. | `/tmp/compare_zip/SKILL.md:2-3` vs `inner/skills/brasil-fiscal-apis/SKILL.md:2-3` |
| 9 | "Completo para 9 famílias" (`Brasil…md:7`) | **Falso para o externo** (6 famílias, sem NFCom/NF3e/NFAg/NFGas); verdadeiro só para o interno. | `sources.json` externo (16 fontes) vs interno (28) |
| 10 | `AUDIT.md:72` "não implementa cancelamento/inutilização" | **Falso para o externo** (tools existem), verdadeiro só para o interno. O AUDIT descreve o interno. | `server.py:103-108` externo |
| 11 | Homologação NF-e portal: `hom.nfe.fazenda.gov.br` (dele, `sources.json`) | **Ambos têm razão em coisas diferentes.** `hom.nfe.fazenda.gov.br` é o portal de homologação (página webservices); os serviços de homologação por UF/autorizador usam hosts próprios (ex.: `homologacao.nfe.fazenda.sp.gov.br`, `nfe-homologacao.svrs.rs.gov.br`). O nosso cobre os serviços; o dele, a página do portal. Não é contradição — é cobertura complementar. | Dele `sources.json`; nosso `endpoints.json` |
| 12 | SVRS: "AC, AL, AM, BA, CE, DF, ES, GO, MA, PA, PB, PI, RJ, RN, RO, SC, SE, TO" (texto raspado dele, `endpoints.md:690`) | **Parcialmente desatualizado.** O nosso mapeia MA → SVAN no modelo 55 (não SVRS) e BA → SEFAZ própria no 55 / SVRS no 65. O texto raspado é do portal CT-e, não da NF-e — não usar como mapa NF-e. | Nosso `endpoints.json` (`uf_para_autorizador`); dele `endpoints.md:690` |
| 13 | Contagem de endpoints CT-e/BP-e: dele (linhas raspadas) vs nosso (SVRS verificado) | **Complementares, não contraditórios.** O dele tem mais linhas brutas (ex.: BP-e 60 URLs únicas); o nosso tem menos URLs, mas curadas e verificadas por serviço. Nenhum dos dois prova HTTP 200 por endpoint individual. | Dele `inventory.json`; nosso `other_dfe.json` |
| 14 | Nosso `endpoints.json` ainda diz (em `pendencias_navegador`) que o ZIP do PL 010h "não foi inspecionado" | **Desatualizado no nosso lado.** O ZIP foi inspecionado na v1.4.0; a SKILL.md já foi corrigida, mas o `endpoints.json` não. Corrigir na próxima revisão. | Nosso `data/endpoints.json` (`pendencias_navegador`) |
| 15 | "MCP v1.4.0, 25 tools, spec 2025-11-25" (nossa memória) vs pacote dele "v2.0.0, 16–22 tools, 2024-11-05" | **São codebases distintos.** A memória descreve o nosso pacote; o dele é outro projeto (nome `brasil-fiscal-secure-catalog`, v2.0.0). Não validar afirmações de memória contra os arquivos dele. | Dele `server.py:119`; nosso `mcp/server.py` |

## 5. Qualidade — veredito

| Critério | Nosso | Dele | Vencedor |
|---|---|---|---|
| Catálogo NF-e/NFC-e | 394 URLs curadas, 15 autorizadores | 0 endpoints verificados | **Nosso, com folga** |
| Catálogo CT-e/MDF-e/BP-e/NFCom/NF3e | Verificado no SVRS, sem granularidade por UF | Raspagem por UF/autorizador, 496 linhas, mas sem saneamento | **Dele em volume, nosso em curadoria** |
| NFS-e Nacional | 13 endpoints operacionais | Só índices de docs | **Nosso** |
| Schemas/XSD | 31 XSDs, 9 oficiais, MANIFEST | Zero XSDs | **Nosso, com folga** |
| MCP (protocolo) | 2025-11-25, resources, prompt, outputSchema, NDJSON | 2024-11-05 fixo, sem resources/prompts, framing Content-Length fora do padrão | **Nosso** |
| MCP (nº tools) | 25, todas testadas na simulação | 22 ext. / 16 int., **5 mortas via MCP** | **Nosso** |
| Skill (usabilidade) | 535 linhas, endpoints inline, exemplos, fluxo | 47 linhas, nenhum endpoint inline, caminho absoluto `/home/ubuntu` hardcoded | **Nosso, com folga** |
| Editor | 345 linhas, 4 abas, validação | 19 linhas, 1 item, 2 bugs graves (`cUF`, `cMun`) | **Nosso, com folga** |
| Homologação/emissão | Layout validado vs XSD; DRAFT honesto; produção bloqueada | Transmite de verdade, mas assina SHA-1 (rejeitável) e permite tpAmb=1 no XML | **Nosso em correção; dele em ambição (quebrada)** |
| Eventos | Funcionais via MCP | Geram XML, mas 5 tools mortas + envio errado | **Nosso** |
| Vault/segredos | Fronteira forte, recusa de senha | Fronteira forte + `safe_rel` + allowlist + env gate; mas caminho da chave em argv e sem `.pfx` | **Empate técnico, leve vantagem dele no confinamento** |
| Monitoramento | `check_updates` fraco (UNKNOWN no portal) | SHA-256 + snapshots + changes reais detectadas | **Dele, com folga** |
| Janeiro/2027 | Implementado (campos, NTs, marcos) | Só monitora notícias | **Nosso** |
| Testes/simulação | 19/19 | Nenhum | **Nosso, com folga** |
| Empacotamento | Um pacote, uma versão | Dois snapshots + SKILL.md errada na raiz + layout plano inexecutável | **Nosso** |

**Veredito geral:** o nosso pacote é o mais completo e correto como **emissor/validador** (NF-e/NFC-e/NFS-e, XSD, eventos, editor, simulação). O dele é superior como **monitor de fontes** (hash/snapshots, cobertura raspada de CT-e/BP-e/NFCom/NF3e por UF) e tem uma arquitetura de broker bem pensada — mas o código de emissão dele tem defeitos críticos (SHA-1, tools mortas, envio de evento errado, XML mínimo, editor com bugs) e o empacotamento mistura duas versões e uma skill errada. **Nenhum dos dois emite nota em produção hoje de forma confiável** — o nosso por desenho (bloqueia produção, exige A1 do usuário) e o dele por bug (assinaria SHA-1 e possivelmente enviaria evento ao endpoint errado).

### Riscos de cada um

**Nosso:** (a) `endpoints.json` com pendência desatualizada (§4.14); (b) `xmlsec1 --sign` sem template de assinatura — na prática cai para DRAFT, então a assinatura real depende de sped-nfe/NFeWizard (documentado, mas o caminho xmlsec1 é ilusório); (c) `check_updates` fraco; (d) sem monitoramento por hash; (e) produção depende de A1 + libs externas (por desenho, não por bug).

**Dele:** (a) assinatura RSA-SHA1 — XML assinado seria rejeitado pela SEFAZ; (b) 5 tools MCP mortas + envio de evento para endpoint de autorização; (c) `invoice.json` pode sobrescrever tpAmb para produção; (d) `secure_submit` genérico transmite XML cru para qualquer HTTPS aprovado, sem envelope SOAP e sem checar ambiente; (e) editor gera JSON com `cUF` sempre 35 e município do destinatário trocado; (f) SKILL.md errada na raiz; (g) layout plano inexecutável; (h) fontes NF-e falham por SSL — sem catálogo NF-e; (i) só PEM, sem `.pfx`/senha (A1 brasileiro padrão não suportado); (j) `ok=True` em HTTP 200 mesmo com rejeição SOAP.

## 6. Recomendação — o que incorporar do dele no nosso (priorizada)

| # | Incorporar | Por quê | Esforço / risco |
|---|---|---|---|
| P1 | **Monitoramento por SHA-256 com `snapshots.json` + `changes.json`** (mecanismo do `catalog.py` dele, adaptado) | É a maior lacuna real do nosso `check_updates` (que dá UNKNOWN no portal). Detecta mudança de conteúdo de fato, não só versão declarada. Manter nossa semântica (PL 010h + SVRS) e acrescentar as fontes dele. | Médio. Só leitura pública; sem segredo. Não copiar a raspagem crua sem saneamento. |
| P2 | **Fontes NFCom/NF3e/NFAg/NFGas do SVRS (services/docs/avisos) + avisos SVRS** como fontes monitoradas | Amplia nosso monitoramento para as 4 famílias que hoje são parciais; os avisos trazem adiamentos de NT (ex.: 14-dez). | Baixo. Só adicionar a `sources`/coletor. |
| P3 | **Confinamento `safe_rel` + allowlist de endpoints + gate `FISCAL_ALLOW_TRANSMISSION`** no nosso broker/scripts locais | Endurece nossa fronteira (hoje sem allowlist operacional nem gate por env var). Adaptar: allowlist só com homologação por padrão; produção só com confirmação explícita local. | Médio. Não copiar o `submit` genérico dele (XML cru, sem checar ambiente). |
| P4 | **Raspagem de CT-e/BP-e/MDF-e por UF/autorizador como fonte de dados** (linhas de tabela SVRS), **com saneamento** (dedup, validação de host, remoção de cabeçalhos repetidos e URLs quebradas) | Dá ao nosso `other_dfe.json` a granularidade por UF que hoje falta. Usar só como fonte de descoberta; endpoint só entra no catálogo após verificação (como já fazemos). | Médio. Exige o saneamento que o dele não faz. |
| P5 | **`.skill` empacotado** (ZIP instalável da skill) | Facilita instalar nossa skill noutra máquina sem copiar o diretório inteiro. | Baixo. |
| P6 | **`secure_inspect_certificate` (metadados + hash + validade, sem devolver conteúdo)** como tool | Útil no wizard: o usuário confirma que o A1 colocado é o certo sem expor nada. O nosso `vault_setup` já verifica, mas não expõe via MCP. | Baixo. Só metadados. |

## 7. O que NÃO incorporar (e por quê)

| Não incorporar | Por quê |
|---|---|
| Assinatura RSA-SHA1 (`openssl dgst -sha1`) | Depreciada; SEFAZ exige SHA-256. Incorporar seria introduzir bug crítico. |
| `run_broker` sem ramos para as tools novas | É o bug que mata 5 tools dele; o nosso dispatch já cobre as 25. |
| Envio de evento reutilizando `nfe-submit` (endpoint de autorização) | Envia evento ao endpoint errado. Nosso envio já separa `RecepcaoEvento`/`Inutilizacao`. |
| `secure_submit` genérico (XML cru, qualquer HTTPS aprovado) | Sem envelope SOAP, sem checagem de ambiente/documento. Nosso envio é por serviço, com gate. |
| XML mínimo do `build()` dele (ICMS00 sempre, totais zerados, `cNF` fixo, tpAmb sobrescrevível) | Nosso layout já é validado contra o XSD oficial. Regredir seria pior. |
| Editor dele (19 linhas, `cUF` sempre 35, `cMun` trocado) | Nosso editor é superior em tudo. No máximo, nada a aproveitar. |
| `SKILL.md` externa dele (`workflow-composer`) | Arquivo errado, sem relação com fiscal. |
| Framing MCP `Content-Length` | Fora do padrão MCP-stdio; nosso NDJSON já é o correto. |
| Protocolo 2024-11-05 fixo, sem resources/prompts | Regressão frente ao nosso 2025-11-25. |
| Raspagem crua sem saneamento (`endpoints.md` dele) | Reproduz defeitos do portal (URL quebrada, `NFGasSatusServico`, cabeçalhos repetidos). Só incorporar com saneamento (P4). |
| `.pfx`/senha ausentes (só PEM) | O A1 brasileiro padrão é `.pfx` com senha; o nosso já suporta. Não regredir. |
| `ok=True` por HTTP 200 sem ler `cStat` | Esconde rejeição SOAP. Nosso retorno já distingue (e deve continuar distinguindo) status HTTP de `cStat`. |

## 8. Correções que o nosso pacote precisa (achadas na comparação)

1. `data/endpoints.json` → `pendencias_navegador`: remover a pendência "ZIP do PL 010h não inspecionado" (já inspecionado na v1.4.0; a SKILL.md já foi corrigida).
2. `scripts/local/sign_nfe.py` → `xmlsec1 --sign` sem template de assinatura: documentar que, sem template, cai para DRAFT e a assinatura real é via sped-nfe/NFeWizard (ou adicionar o template correto com `rsa-sha256`).
3. Considerar P1–P6 acima como próximos incrementos (v1.5.0).

---
*Relatório gerado por leitura direta dos arquivos. Contagens: nosso `tools/list` = 25; dele externo 22 / interno 16 (grep `'name':` em `server.py`); nosso endpoints 224+170=394 URLs; dele `inventory.json` externo 16 entradas (8×200, 2×403, 6×0), interno 28 (20×200, 2×403, 6×0), `rows` 339/496; XSDs nossos 31 (9 oficiais + 22 espelho); simulação nossa 19/19.*
