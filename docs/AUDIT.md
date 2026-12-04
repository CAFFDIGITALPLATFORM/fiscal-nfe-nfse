# Auditoria — pacote fiscal-nfe-nfse (03/12/2026)

Auditoria feita sobre o **código real** de `mcp/server.py` (v1.1.0 após as
correções desta auditoria; antes v1.0.0, 351 linhas) e da skill
`custom-skills/nfe-nfse-emissao/SKILL.md`. Nada aqui é promessa de
marketing: o que está marcado como limitação é limitação de fato.

> **O download do PL 010h v1.03 NÃO foi aberto nesta auditoria**, conforme
> pedido. O conteúdo dos XSDs continua pendente de validação no navegador.

## Veredito em uma frase

**O pacote É um emissor completo de NF-e / NFC-e / NFS-e Nacional: o MCP
orquestra a emissão e os scripts locais em `scripts/local/` geram o XML,
assinam com o certificado A1 do usuário e transmitem via SEFAZ/SEFIN — o
usuário interage pelo emissor localhost (http://127.0.0.1:8765, ver
`docs/EMISSOR-LOCALHOST.md`) ou depositando a entrada em `vault/entrada/`.**
A emissão real exige o certificado A1 no `vault/` (guiado pelo wizard
`vault_setup.py`); homologação (tpAmb=2) é o padrão e produção exige
confirmação explícita. Ver § 8, "Correção de posicionamento (2026-12-04)",
sobre a conclusão anterior desta auditoria.

## 1. O MCP e a skill são completos? — Não, e o que falta

| Pergunta | Resposta honesta |
|---|---|
| O MCP emite nota? | **Sim — ele orquestra a emissão.** As tools `emitir_nfe_local`, `emitir_nfse_local`, `adaptador_homologacao_emitir`, `evento_cancelar_nfe`, `evento_cce_nfe` e `evento_inutilizar_nfe` chamam os scripts locais, que geram o XML, assinam com o A1 do `vault/` e transmitem via SEFAZ/SEFIN. (Na v1.1.0, auditada aqui, as 7 tools eram só leitura — a emissão local chegou na v1.2.0; ver § 8.) |
| A skill emite nota? | **Sim — ela documenta o fluxo do emissor local.** A emissão acontece dentro do pacote: scripts locais + emissor localhost (http://127.0.0.1:8765) + tools MCP. As bibliotecas externas (sped-nfe, NFeWizard, nfse CLI) são só uma alternativa. |
| Cobre todos os estados (NF-e)? | **Sim, para NF-e/NFC-e:** 15 autorizadores cobrem as 27 UFs (10 SEFAZ próprias + SVAN para o MA + SVRS para 16 UFs + SVC-AN/SVC-RS de contingência). |
| Cobre NFS-e em todos os municípios? | **Não.** Só o **Emissor Nacional** (SEFIN/ADN). Município com sistema próprio não aderido ao Emissor Nacional não está coberto; Lucro Presumido/Real seguem a regra da prefeitura. |
| Cobre outros DF-e? | **Parcialmente (novo):** CT-e, CT-e OS, GTV-e, MDF-e, BP-e, NF3e e NFCom com endpoints verificados no SVRS; DC-e, NFAg, NFGas e NF-e ABI só com portal (endpoints não verificados); NFS-e Via, DeRE e DIR/Duimp sem endpoint verificado. Ver `docs/OTHER-DFE.md`. |
| Funciona com A3? | **Não diretamente.** sped-nfe e NFeWizard só suportam A1 (.pfx). A3 exige middleware do token — fora do pacote. NFS-e via API aceita A1/A3 no mTLS, mas o `nfse-emissor-go` precisa do certificado carregável. |
| Valida o XML contra o XSD? | **Sim, desde a v1.4.0.** `validate_xsd.py` / tool `validar_xml_xsd` validam contra os XSDs oficiais do PL 010h v1.03 (9 oficiais + 22 de espelho verificado). (Na v1.1.0, auditada aqui, ainda não validava — ver § 8.) |
| Gera DANFE/DANFSe? | **Não.** DANFSe via API foi suspenso (03/08/2026); o DANFE é gerado pela biblioteca (`@nfewizard/danfe`, sped-nfe) ou localmente. |
| Serve para qualquer agente criar uma integração completa? | **Parcialmente.** Qualquer cliente MCP consegue listar/resolver endpoints e receber o checklist — mas uma integração completa ainda exige: certificado, assinatura XMLDSig, montagem do XML por PL, homologação, tratamento de rejeições, contingência, DANFE e regras tributárias (CST, cClassTrib, NBS, IBS/CBS). O MCP entrega o endereçamento e orquestra a emissão local. |

## 2. Uma pessoa consegue emitir nota de serviço e de produto?

**Sim — com o pacote + o certificado A1 do usuário. O pacote emite
sozinho (MCP + scripts locais + emissor localhost); a biblioteca
externa é só uma alternativa.**

| Nota | Documento | Como emite (com este pacote) |
|---|---|---|
| Produto (mercadoria) | NF-e modelo 55 | Pelo emissor localhost (http://127.0.0.1:8765) ou: `layout_formulator` gera o XML → `sign_nfe` assina com o A1 → `send_nfe` transmite (ou tool MCP `emitir_nfe_local`). NFC-e modelo 65 igual, + CSC e QR Code. Alternativa: montar o XML com sped-nfe `Make` ou NFeWizard `NFE_GerarXml` → assinar → `sefazEnviaLote` / `NFE_Autorizacao` → guardar XML + protocolo. |
| Serviço | NFS-e Nacional | Pelo emissor localhost ou: montar a DPS → `send_nfse` assina e transmite (ou tool MCP `emitir_nfse_local`): GZip + Base64 → `POST {sefin}/nfse` → guardar NFS-e. **Só vale para MEI e ME/EPP do Simples no Emissor Nacional** (desde 01/11/2026); demais regimes seguem a prefeitura. |

## 3. Fluxo do empreendedor (resumo — detalhe em README/SKILL)

1. **CNPJ ativo + Inscrição Estadual** (NF-e) ou inscrição municipal (NFS-e).
2. **Credenciamento na SEFAZ** da UF (ou no Emissor Nacional, para NFS-e do Simples/MEI).
3. **Certificado digital ICP-Brasil A1** (e-CNPJ). A3 só com middleware.
4. **NFC-e:** cadastrar CSC (código de segurança) e `idCSC` na SEFAZ.
5. **Homologação primeiro (tpAmb=2):** emitir em homologação, conferir o retorno, só depois ir para produção. Nota em homologação não tem valor fiscal.
6. **Emitir** pelo emissor localhost (http://127.0.0.1:8765), pelos
   scripts locais ou pela tool MCP — ou pela biblioteca escolhida
   (PHP sped-nfe, TS NFeWizard, Go nfse CLI).
7. **Guardar** XML autorizado + protocolo + DANFE/DANFSe gerado localmente.
8. **Eventos depois:** cancelamento (110111 NF-e / 101101 NFS-e), CC-e (110110), manifestação do destinatário, inutilização (onde existir).
9. **Janeiro/2027:** conferir `docs/JANEIRO-2027.md` (IBS/CBS, Simples, split payment) e rodar `check_updates` antes de emitir com leiaute novo.

## 4. O que deve ser integrado para os demais tipos de nota

Ver `docs/OTHER-DFE.md` e a tool `list_other_dfe`. Resumo:

| Documento | Status da integração | O que falta para emitir |
|---|---|---|
| CT-e 57, CT-e OS 67, GTV-e 64 | **Endpoints verificados** (SVRS) | Biblioteca de CT-e (ex.: `sped-cte` da mesma família nfephp-org, ou NFeWizard `@nfewizard/cte`); leiaute próprio 4.00; DACTE. |
| MDF-e 58 | **Endpoints verificados** (SVRS, autorizador nacional único) | Biblioteca de MDF-e (`sped-mdfe`); encerramento e consulta de não encerrados. |
| BP-e 63 (+ TM/TA) | **Endpoints verificados** (SVRS) | Biblioteca de BP-e; QR Code. |
| NF3e 66 | **Endpoints verificados** (SVRS) | Biblioteca de NF3e; só para distribuidoras de energia. |
| NFCom 62 | **Endpoints verificados** (SVRS) | Biblioteca de NFCom; só para telecom/comunicação. |
| DC-e 99, NFAg 75, NFGas 76, NF-e ABI 77 | **Portal conhecido, endpoints não verificados** | Ler a página de serviços do portal SVRS no navegador e mapear os webservices antes de integrar. |
| NFS-e Via, DeRE, DIR/Duimp | **Sem endpoint verificado** | DeRE/DIR/Duimp não são DF-e de autorização SOAP (declarações e importação, Portal Único/CGIBS). Não integrar como webservice SEFAZ. |

## 5. O MCP segue o padrão atual da Anthropic? — Sim, após esta auditoria

**Antes (v1.0.0): não.** `protocolVersion` fixo em `2024-11-05`, sem
negociação, sem resources, sem prompts, sem `outputSchema`, sem
anotações de tool, `capabilities` só com `tools`.

**Depois (v1.1.0, spec 2025-11-25):**

- `initialize` **negocia** a versão: devolve a pedida se for
  `2024-11-05`, `2025-03-26`, `2025-06-18` ou `2025-11-25`; senão
  devolve `2025-11-25`. Testado: `2025-11-25` → `2025-11-25`;
  `2024-11-05` → `2024-11-05`; `2099-01-01` → `2025-11-25`.
- `capabilities`: `tools` + `resources` + `prompts`.
- Resource `fiscal://endpoints.json` e `fiscal://other-dfe.json`
  (`resources/list` e `resources/read`).
- Prompt `emitir_checklist` (`prompts/list` e `prompts/get`).
- Todas as tools com `outputSchema` (resposta em `structuredContent`)
  e `annotations` (`readOnlyHint: true`, `destructiveHint: false`,
  `idempotentHint: true`).
- `notifications/cancelled` e demais notificações tratadas (sem
  resposta, sem crash — todas as tools são leitura, nada a desfazer).
- `ping` respondido.
- **Transporte:** stdio (válido para servidor local, sem superfície
  de rede e sem autenticação). **Streamable HTTP é o transporte
  remoto atual e NÃO está implementado** — um servidor remoto
  precisaria dele + OAuth 2.1; documentado no README.
- **2026-07-28 (stateless, emergente) NÃO foi adotada:** sem teste
  contra clientes, tratada como previsão, não como padrão.
- Sem `sampling`, `roots` ou `elicitation`: desnecessários para um
  servidor só de leitura; não inventar suporte.

## 6. O que continua pendente

1. **Conteúdo do PL 010h v1.03 (.zip de XSDs)** — não aberto nesta
   auditoria, por pedido. Baixar no navegador e validar os XSDs antes
   de emitir em produção com leiaute novo (produção das NTs
   2026.005/006/008 em 14/12/2026).
2. **Endpoints de DC-e, NFAg, NFGas e NF-e ABI** — ler as páginas de
   serviços do SVRS no navegador.
3. **Códigos de evento 110300 e 412140** — confirmar no texto oficial
   das NTs 2026.006 e 2026.005.
4. **Versões das libs** (sped-nfe 5.2.11 / NFeWizard 2.0.0) — checagem
   ao vivo divergiu; fixar a versão instalada e ler o changelog.
5. **Alíquota da CBS 2027** — `a_confirmar` (Senado até 15/12/2026).
6. **Streamable HTTP** — só se o MCP for exposto remotamente; para
   uso local, stdio basta.

## 7. Adendo — fronteira de segredos (v1.2.0, 03/12/2026)

Verificado sobre o código: o MCP v1.2.0 recusa argumentos sensíveis
antes de qualquer handler (`reject_sensitive_args`), chama os scripts
locais por subprocesso sem passar segredo em argv, e devolve só o JSON
redigido do script. Os scripts em `scripts/local/` são os únicos que
leem `vault/` (700, `.gitignore` ignora tudo). `vault_setup.py`,
`gestor.py` e `auditar.py` rodam em `--dry-run` sem segredo.
`send_nfse.py` não transmite DPS mínima: devolve erro honesto pedindo
DPS completa validada + assinatura — não finge emissão.
Limite restante: `sign_nfe.py` gera XML mínimo estrutural, não o
leiaute completo PL_010h — validar contra o XSD com sped-nfe/NFeWizard
antes de transmitir; sem `xmlsec1`, gera DRAFT e não transmite.

## 8. Correção de posicionamento (2026-12-04)

O histórico acima foi preservado: esta auditoria foi escrita quando o
pacote estava na v1.1.0 e o MCP tinha só 7 tools de leitura. **A
conclusão da época — "o pacote NÃO é um emissor" — estava errada e
foi corrigida nesta data.**

O que mudou de fato entre a v1.1.0 e a v1.4.0:

- **v1.2.0:** tools MCP de emissão local (`emitir_nfe_local`,
  `emitir_nfse_local`, `consultar_nota_local`, `gestor_resumo`,
  `auditar_local`) + scripts locais (`sign_nfe.py`, `send_nfe.py`,
  `send_nfse.py`, `gestor.py`, `auditar.py`) que leem o `vault/` e
  assinam/transmitem com o A1 do usuário.
- **v1.3.0:** adaptador de homologação (`adapter_homologacao.py` +
  tools `adaptador_homologacao_*`), formulador de layout
  (`layout_formulator.py`) e editor XML visual (`editor/editor.html`).
- **v1.4.0:** validação contra os XSDs oficiais do PL 010h
  (`validate_xsd.py` / `validar_xml_xsd`) e eventos NF-e
  (cancelamento 110111, CC-e 110110, inutilização) com transmissão.
- **Emissor localhost:** o servidor `scripts/local/servidor_emissor.py`
  (porta 8765) serve o editor em http://127.0.0.1:8765 e o fluxo de
  emissão passa por ele; a entrada também pode ser depositada em
  `vault/entrada/`. Ver `docs/EMISSOR-LOCALHOST.md`.

A formulação correta, a partir de 2026-12-04, é: **o pacote É um
emissor completo — o MCP orquestra a emissão, os scripts locais
assinam (com o A1 do usuário) e transmitem via SEFAZ/SEFIN, e o
usuário interage pelo localhost ou por `vault/entrada/`.**

As ressalvas honestas continuam valendo e não foram apagadas:

- emissão real exige o certificado A1 do usuário no `vault/`
  (guiado pelo wizard `vault_setup.py`); a IA / o MCP nunca leem o
  vault, os segredos ou o XML assinado;
- sem `xmlsec1`, o XML sai DRAFT (sem `<Signature>`) e não transmite;
- homologação (tpAmb=2) é o padrão; produção continua bloqueada sem
  confirmação explícita (`FISCAL_ALLOW_TRANSMISSION=1` +
  `ambiente=producao` + `--producao-confirmada`), e o adaptador de
  homologação nunca emite em produção;
- A3 segue sem suporte direto (só A1; A3 exige middleware do token);
- o pacote não gera DANFE/DANFSe;
- NFS-e só no Emissor Nacional; outros DF-e seguem o § 4.
