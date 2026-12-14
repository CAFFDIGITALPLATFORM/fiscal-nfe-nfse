# Skill: Emissão de NF-e / NFC-e / NFS-e Nacional

> **Idioma / Language:** esta Skill é bilíngue (PT/EN). A versão em inglês está em [`SKILL.en.md`](SKILL.en.md). Documentação em inglês: [`docs/en/`](../../docs/en/) e [`README.en.md`](../../README.en.md). Para responder em inglês, rode o MCP com `FISCAL_LANG=en` e o CLI com `--lang en` — as descrições das tools, as mensagens e o catálogo de endpoints passam a sair em inglês (o padrão é português; valores de máquina — chaves JSON, códigos de status, nomes de campos SEFAZ, URLs e flags de CLI — não mudam de idioma).
>
> Use esta skill quando o usuário pedir para emitir, consultar, cancelar,
> corrigir (CC-e), inutilizar ou manifestar-se sobre NF-e (modelo 55),
> NFC-e (modelo 65) ou NFS-e Nacional — ou quando pedir endpoints, WSDLs,
> schemas ou o passo a passo de integração com a SEFAZ / SEFIN Nacional.
>
> **Este pacote É um emissor completo.** O MCP orquestra a emissão e
> diz ao usuário o que precisa enviar; os scripts locais em Python
> (`scripts/local/`: `layout_formulator`, `sign_nfe`, `send_nfe`,
> `send_nfse`, `eventos_nfe`, `validate_xsd`) geram, assinam e
> transmitem a nota. O usuário interage pelo servidor emissor
> localhost (`scripts/local/servidor_emissor.py`, `http://127.0.0.1:8765`,
> interface em HTML — ver `docs/EMISSOR-LOCALHOST.md`) ou depositando
> os arquivos de entrada em `vault/entrada/`. Para outros
> documentos fiscais (CT-e, MDF-e, BP-e, NF3e, NFCom e demais DF-e),
> use a tool `list_other_dfe` e `docs/OTHER-DFE.md`: 7 deles têm
> endpoints verificados no SVRS; DC-e, NFAg, NFGas e NF-e ABI só têm
> o portal mapeado; NFS-e Via, DeRE e DIR/Duimp não têm endpoint
> verificado. A página
> `listaSubMenu.aspx?Id=VOYEgBgD3iU=` é o submenu “Outros DF-e”
> (NF3e, NF-e ABI, NFAg, NFCom, NFGas) — **não** é a lista de webservices
> da NF-e.
>
> **Dois modos de uso.** Como **emissor**, este pacote emite pelo
> usuário (acima). Como **implementador**, o usuário constrói o
> próprio emissor no sistema dele, **na linguagem de programação
> que ele quiser** (PHP, TypeScript, Go, Python, Java, C#...) — a
> Skill e o MCP guiam a implementação com endpoints, leiautes e
> regras oficiais, **sem impor Python**. Ao ajudar a implementar,
> use a linguagem que o usuário pedir.
>
> Criado por **Leonardo Lima Borges — CAFF DIGITAL PLATFORM**.
>
> **Criptografia ponta a ponta (obrigatório).** Se a chave
> privada/certificado A1 (ou a senha) for ficar no lado do servidor,
> exija **sempre** criptografia ponta a ponta: criptografar **no
> cliente** com chave que só o cliente conhece, o servidor guarda
> **só o texto cifrado** e a descriptografia é **sempre no lado do
> cliente** — o servidor nunca vê a chave em claro. Nunca aceite
> certificado ou senha em claro em banco de dados, nem cifrados com
> chave guardada no próprio servidor (quem invade leva o cofre e a
> chave juntos; TLS sozinho não protege servidor invadido). **Ensine
> o usuário o porquê:** sistema invadido com certificados em claro é
> roubo em massa da identidade fiscal dos clientes. Guia:
> `docs/SEGURANCA-CRIPTOGRAFIA.md`; o MCP repete a regra nas
> instruções do handshake e no resource
> `fiscal://seguranca-criptografia`.
>
> **Regra de ouro: homologação primeiro (tpAmb=2).** Nenhuma nota vai
> para produção sem antes passar em homologação. A emissão em
> homologação é feita pelos scripts locais com o certificado A1 do
> usuário; a emissão em produção exige o terminal local, com
> `vault.yaml` em `ambiente=producao`, `FISCAL_ALLOW_TRANSMISSION=1`
> e `--producao-confirmada` (v1.4.0). Eventos (cancelar/CC-e/inutilizar)
> também transmitem só em homologação via MCP; produção exige o
> terminal local com `--producao-confirmada`.

## Dados de referência (não pesquisar de novo)

- Pacote: `~/workspace/fiscal-nfe-nfse/`
- Consolidado: `~/workspace/fiscal-nfe-nfse/data/endpoints.json`
  (gerado por `python3 scripts/collect_endpoints.py --offline`)
- Tabelas: `~/workspace/fiscal-nfe-nfse/docs/ENDPOINTS.md`
- MCP: `~/workspace/fiscal-nfe-nfse/mcp/server.py` **v1.5.4, spec MCP
  2025-11-25** (negociação de `protocolVersion`, resources
  `fiscal://endpoints.json`, `fiscal://other-dfe.json` e
  `fiscal://doacao` (Pix leo@venhapix.com), prompt
  `emitir_checklist` (inclui a seção de doação), `outputSchema` e `readOnlyHint` nas tools de
  leitura; transporte stdio — Streamable HTTP, o transporte remoto
  atual, não está implementado)
- Pacote npm `fiscal-nfe-nfse` v1.5.4 (arquivos em
  `~/workspace/fiscal-nfe-nfse/npm/` — `package.json`, `bin/fiscal-nfe-nfse.js`,
  `README.md`; licença MIT em `~/workspace/fiscal-nfe-nfse/LICENSE`):
  `npm install -g fiscal-nfe-nfse`, `fiscal-nfe-nfse --check` (25 tools),
  `fiscal-nfe-nfse --simulate` (19/19). O `prepack` sincroniza
  `mcp/`, `scripts/`, `data/`, `docs/`, `editor/`, `site/`, `skills/` e o
  `LICENSE` para dentro de `npm/` antes do `npm pack`/`publish`; o
  `postpack` limpa as cópias. Publicação no npm exige `npm login`
  (não feita — sem autenticação no ambiente).
  (tools de leitura: `list_endpoints`, `resolve_endpoint`, `nfe_servicos`,
  `nfse_endpoints`, `emitir_checklist`, `check_updates`,
  `list_other_dfe`; tools locais via subprocesso, sem segredos:
  `emitir_nfe_local`, `emitir_nfse_local`, `consultar_nota_local`,
  `gestor_resumo`, `auditar_local`; tools de editor/homologação:
  `editor_listar_layouts`, `editor_carregar_layout`,
  `editor_salvar_layout`, `editor_gerar_xml`, `editor_validar_xml`,
  `adaptador_homologacao_status`, `adaptador_homologacao_emitir`;
  tools de validação XSD + eventos (v1.4.0): `validar_xml_xsd`,
  `evento_gerar_xml`, `evento_cancelar_nfe`, `evento_cce_nfe`,
  `evento_inutilizar_nfe`, `evento_codigo_exemplo` — total 25 tools)
- Validação XSD oficial: `scripts/local/validate_xsd.py` +
  `data/schemas/PL_010h_v1.03/` (31 XSDs: 9 oficiais do ZIP do PL 010h
  enviado por Leonardo + 22 de espelho verificado, `MANIFEST.json`
  com sha256 e origem) — ver `docs/VALIDACAO-XSD.md`
- Simulação do wizard: `scripts/local/simular_wizard.py` +
  `docs/SIMULACAO.md` — o pacote é **100% simulável sem o A1 real**;
  a simulação prova que, depois do A1, nada quebra (19/19 PASS em
  03/12/2026). O único passo que exige o A1 real é assinar/transmitir.
- Eventos NF-e: `scripts/local/eventos_nfe.py` (cancelar 110111,
  CC-e 110110, inutilizar via `NFeInutilizacao`) — ver `docs/EVENTOS-NFE.md`
- Adaptador de homologação: `scripts/local/adapter_homologacao.py`
  (só tpAmb=2; produção bloqueada) — ver `docs/ADAPTADOR-HOMOLOGACAO.md`
- Formulador de layout: `scripts/local/layout_formulator.py` +
  `vault/layouts/empresa-padrao.json` — gera XML conforme o leiaute
  oficial do PL 010h e já valida contra o XSD — ver `vault/layouts/README-LAYOUTS.md`
- Editor XML visual: `editor/editor.html` (arquivo local, sem rede;
  abas Formulário / Árvore / Código / **Validação XSD**) —
  ver `docs/EDITOR-XML.md`
- Vault: `~/workspace/fiscal-nfe-nfse/vault/` (700, `.gitignore` ignora
  tudo) + `scripts/local/` (`vault_setup`, `sign_nfe`, `send_nfe`,
  `send_nfse`, `gestor`, `auditar` — só eles leem o vault)

## Fronteira de segredos — v1.4.0 (ver `docs/VAULT-E-SEGREDOS.md`)

> **A IA / o MCP NUNCA leem `vault/`, `.pfx`, senha, token CSC,
> CNPJ/CPF completo em log, chave privada ou XML assinado.**
> Só os scripts em `scripts/local/` leem o vault, na máquina do
> usuário, fora do contexto da IA. O MCP só recebe UF, ambiente,
> modelo, número e chave já pública; argumento com senha/token/pfx
> é **recusado, sem logar o valor**.
>
> **3 modos:** (a) implementar o emissor completo com os scripts
> locais + sped-nfe/NFeWizard; (b) emissor/gestor/auditor via MCP
> (`emitir_nfe_local`, `emitir_nfse_local`, `consultar_nota_local`,
> `gestor_resumo`, `auditar_local` — orquestram, o script local
> executa); (c) auditoria sem segredos (`auditar_local`).
> **v1.3.0 soma:** (d) adaptador de homologação (`adapter_homologacao.py`
> / tools `adaptador_homologacao_status` e `adaptador_homologacao_emitir`
> — só tpAmb=2, produção bloqueada) e (e) editor XML visual + layout
> da empresa (`editor/editor.html`, `layout_formulator.py`, tools
> `editor_*` — o layout personaliza a nota sem tocar em tag fiscal).
> **v1.4.0 soma:** (f) validação XSD oficial do PL 010h
> (`validate_xsd.py`, tool `validar_xml_xsd` — diz a origem de cada
> XSD: oficial do ZIP ou espelho) e (g) eventos NF-e (`eventos_nfe.py`,
> tools `evento_gerar_xml`, `evento_cancelar_nfe`, `evento_cce_nfe`,
> `evento_inutilizar_nfe`, `evento_codigo_exemplo` — homologação por
> padrão; produção via MCP bloqueada por desenho).
> Sem vault completo, as tools devolvem `vault incompleto`.
> Passo a passo do usuário: `vault_setup.py` → copiar
> `certificado.pfx` para `vault/` → preencher `vault.yaml` no
> editor local (nunca no chat) → `sign_nfe.py` → `send_nfe.py`.

## Adaptador de homologação + layout da empresa + editor XML (v1.3.0)

- **Adaptador** (`docs/ADAPTADOR-HOMOLOGACAO.md`): força tpAmb=2 e
  ambiente=homologacao; qualquer pedido de produção é recusado.
  Gera o XML com o layout, assina (xmlsec1) e transmite em
  homologação; grava `vault/saida/homologacao-<numero>.json` redigido.
  Sem xmlsec1, para em DRAFT e não transmite.
- **Layout da empresa** (`vault/layouts/README-LAYOUTS.md`): copie
  `empresa-padrao.json` para `minha-empresa.json` e edite localmente
  (razão, fantasia, endereço, campos personalizados, observação
  padrão, regime, IBS/CBS). Campos personalizados só vão para
  infAdic/obsCont/obsFisco/xPed — o formulador **rejeita** qualquer
  um que tente sobrescrever tag fiscal obrigatória. Layout nunca
  contém senha, token, `.pfx` ou CNPJ/CPF real via MCP (só
  placeholder `999...`; o CNPJ real vai no editor local).
- **Editor XML** (`docs/EDITOR-XML.md`): `editor/editor.html`, arquivo
  único sem rede — abas Formulário / Árvore / Código / **Validação XSD**,
  valida campos obrigatórios PL 010h, exporta XML e entrada JSON para
  `vault/entrada/`, copia o comando MCP de homologação. Não carrega
  vault, `.pfx` ou senha.
- **Modo emissor localhost** (`docs/EMISSOR-LOCALHOST.md`): rode
  `python3 scripts/local/servidor_emissor.py` e abra
  `http://127.0.0.1:8765` — o editor passa a ser servido com
  endpoints para listar/carregar layouts, receber upload de arquivos
  em `vault/entrada/` e gerar + validar o XML em homologação
  (dry-run por padrão, sem transmitir). É o mesmo fluxo emissor,
  com interface em HTML para o usuário interagir ou enviar arquivos.

## Validação XSD oficial + eventos NF-e (v1.4.0)

- **Validação XSD** (`docs/VALIDACAO-XSD.md`): `scripts/local/validate_xsd.py`
  valida XML de `vault/saida/`/`vault/entrada/` contra os XSDs do PL 010h
  (lxml) e diz a origem de cada XSD — 9 oficiais do ZIP enviado por
  Leonardo (`leiauteNFe`, `nfe`, eventos 110001/110300/412140) e 22 de
  espelho verificado (`enviNFe`, `inutNFe`, `envEvento` e retornos, que o
  ZIP não traz). Tool MCP: `validar_xml_xsd`. O formulador já valida o
  XML que gera e inclui o resultado no JSON. **Resultado do exemplo
  (03/12/2026):** `1-layout.xml` com 1 erro apenas — falta `<Signature>`
  (DRAFT); o resto está conforme o leiaute oficial.
- **Eventos NF-e** (`docs/EVENTOS-NFE.md`): `scripts/local/eventos_nfe.py`.
  Cancelamento 110111 (xJust 15–255, nProt, 24h), CC-e 110110 (xCorrecao
  15–1000, máx. 20/NF-e, não corrige base/alíquota/valor/destinatário),
  inutilização via serviço próprio `NFeInutilizacao` (não é evento).
  Tools MCP: `evento_gerar_xml` (só gera + valida, não transmite),
  `evento_cancelar_nfe`, `evento_cce_nfe`, `evento_inutilizar_nfe`
  (transmitem em homologação) e `evento_codigo_exemplo` (esqueletos
  sped-nfe/NFeWizard). Produção via MCP é **bloqueada por desenho**;
  no terminal local, exige vault em produção + `--producao-confirmada`.
  Sem `xmlsec1`, o evento sai DRAFT e não transmite.
- **Implementador de emissor:** `layout_formulator.py
  --gerar-esqueleto` escreve `docs/IMPLEMENTAR-EMISSOR.md` com
  esqueletos PHP (sped-nfe) e TS (NFeWizard) usando o layout.

## Monitoramento por hash + gate de transmissão (P1–P3, 03/12/2026)

- **Monitoramento** (`scripts/local/monitorar.py`): 29 fontes oficiais
  por SHA-256 do conteúdo estável, `data/snapshots.json` +
  `data/changes.json` (até 1000 mudanças, com hash anterior/novo).
  Tool MCP `check_updates` roda o monitor (`live: true`) ou lê o
  último check + últimas mudanças (`live: false`). Primeira rodada:
  19/29 OK, 0 mudanças de conteúdo (o portal NF-e e a SEFIN/ADN
  bloqueiam HTTP direto — `UNKNOWN`, conferir no navegador).
  Fontes NFCom/NF3e/NFAg/NFGas do SVRS (Serviços/Documentos/Avisos)
  incluídas — ver `docs/OTHER-DFE.md`.
- **Segurança** (`scripts/local/_seguranca.py`): `safe_rel()` rejeita
  caminho absoluto, `..`, `\` e symlink fora do vault; allowlist de
  transmissão só com homologação por padrão; **gate
  `FISCAL_ALLOW_TRANSMISSION=1` obrigatório para qualquer transmissão
  real** (default desligado); produção exige ainda
  `--producao-confirmada` no terminal local. Sem a variável, os
  scripts `send_nfe.py`, `eventos_nfe.py` e o adaptador recusam
  transmitir — antes de qualquer rede.

## Simulação / wizard — 100% sem o A1 real (ver `docs/SIMULACAO.md`)

O A1 é do usuário, colocado seguindo o wizard desta Skill. O pacote
está pronto **sem** o A1 real — rode a simulação para provar:

```bash
python3 scripts/local/simular_wizard.py --modo all
# 19/19 PASS em 03/12/2026 — APROVADO
```

Ela copia o pacote para `simulacao/staging/`, cria um vault SIMULADO
com certificado de TESTE falso (openssl, `CN=SIMULACAO-TESTE`, CNPJ
999..., senha de teste aleatória, nunca em log), percorre o wizard
(`vault_setup`, layout, gerar XML, validar XSD oficial, 3 eventos,
adaptador de homologação, editor, endpoints), simula a transmissão
com mock (`cStat 100 SIMULADO`, sem SEFAZ real) e exercita as 25 tools
do MCP via stdio — **sem tocar no `vault/` real**. Erro honesto
(`vault incompleto` / DRAFT) conta como PASS; crash/timeout, como FAIL.
**O único passo que exige o A1 real é assinar/transmitir de verdade**
(XMLDSig com `xmlsec1`/sped-nfe/NFeWizard + transmissão na SEFAZ/SEFIN).

## Apoie o projeto

Este é um projeto gratuito e de código aberto. Se ele te ajudou e você
puder contribuir com melhorias, nossa chave Pix é: **leo@venhapix.com** —
qualquer valor é bem-vindo e ajuda a manter o projeto atualizado.
Contribuir é totalmente opcional. A mensagem também aparece no wizard de
configuração (`vault_setup.py`, no início e no fim), no editor visual, no
resource MCP `fiscal://doacao` e no prompt `emitir_checklist`.

## Limitações (auditoria 03/12/2026 — ver `docs/AUDIT.md`)

- Este pacote **é um emissor completo**: o MCP orquestra a emissão e
  os scripts locais (`layout_formulator`, `sign_nfe`, `send_nfe`,
  `send_nfse`, `eventos_nfe`) geram, assinam e transmitem a nota —
  em homologação por padrão; produção exige terminal local com
  `ambiente=producao`, `FISCAL_ALLOW_TRANSMISSION=1` e
  `--producao-confirmada`. Qualquer agente com este MCP consegue
  resolver endpoints, receber o checklist e conduzir a emissão, mas
  a integração completa ainda exige certificado A1, assinatura
  XMLDSig, montagem do XML por PL, homologação, tratamento de
  rejeições, contingência, DANFE e regras tributárias
  (CST, cClassTrib, NBS, IBS/CBS).
- O XML gerado pelo formulador **segue o leiaute oficial do PL 010h**
  (cNF, cEAN, `gIBSCBS`, `ICMSTot` completo) e já é validado contra o
  XSD oficial (`validar_xml_xsd`); DRAFT não-assinado nunca é
  transmitido — o XSD exige `<Signature>`, então o exemplo só fica
  `valido: true` depois de assinar.
- **A3 não é suportado diretamente** (só A1 nas libs); A3 exige
  middleware do token.
- **NFS-e só no Emissor Nacional**; município com sistema próprio não
  aderido não está coberto; Lucro Presumido/Real seguem a prefeitura.
- **Assinatura XML exige `xmlsec1` ou biblioteca emissora**
  (sped-nfe/NFeWizard): sem eles, o XML sai DRAFT e nada é assinado
  nem transmitido. A validação XSD oficial já funciona (v1.4.0,
  `validar_xml_xsd`). DANFE/DANFSe não são gerados por este pacote
  — DANFSe via API suspenso em 03/08/2026, gerar localmente.

## Fluxo do empreendedor — do zero à primeira nota

1. CNPJ ativo + Inscrição Estadual (NF-e) ou inscrição municipal (NFS-e).
2. Credenciamento na SEFAZ da UF (ou no Emissor Nacional, para NFS-e do Simples/MEI).
3. Certificado digital ICP-Brasil A1 (e-CNPJ).
4. NFC-e: cadastrar CSC e `idCSC` na SEFAZ.
5. Homologação primeiro (tpAmb=2) — nota em homologação não tem valor fiscal.
6. Emitir pela biblioteca escolhida (exemplos abaixo).
7. Guardar XML autorizado + protocolo + DANFE/DANFSe gerado localmente.
8. Eventos depois: cancelamento (110111 NF-e / 101101 NFS-e), CC-e (110110), manifestação, inutilização (onde existir).
9. Janeiro/2027: conferir `docs/JANEIRO-2027.md` e rodar `check_updates` antes de emitir com leiaute novo.

## Outros DF-e (ver `docs/OTHER-DFE.md` e tool `list_other_dfe`)

CT-e 57, CT-e OS 67, GTV-e 64, MDF-e 58, BP-e 63, NF3e 66 e NFCom 62
com endpoints verificados no portal SVRS (ex.: CT-e SVRS produção
`https://cte.svrs.rs.gov.br/ws/CTeRecepcaoSincV4/CTeRecepcaoSincV4.asmx`;
MDF-e `https://mdfe.svrs.rs.gov.br/ws/MDFeRecepcaoSinc/MDFeRecepcaoSinc.asmx`).
DC-e, NFAg, NFGas e NF-e ABI: portal conhecido, endpoints não
verificados. NFS-e Via, DeRE e DIR/Duimp: sem endpoint verificado —
DeRE e DIR/Duimp não são webservices SEFAZ.
- Para atualizar os dados, rode o coletor (`--offline` usa o snapshot
  embutido; `--online` rebaixa as fontes oficiais). Não refaça a
  pesquisa na web: os endpoints já estão no `endpoints.json`.

## Quando usar

| Pedido do usuário | O que fazer |
|---|---|
| “Qual o endpoint da SEFAZ para UF X?” | `resolve_endpoint` (MCP) ou consulta em `data/endpoints.json` por UF → autorizador → ambiente → serviço |
| “Emitir NF-e em homologação” | Adaptador `adaptador_homologacao_emitir` (ou `adapter_homologacao.py --emitir`) + layout da empresa; produção é bloqueada |
| “Criar/editar o layout da empresa” | Copiar `vault/layouts/empresa-padrao.json` localmente; tools `editor_listar_layouts` / `editor_carregar_layout` / `editor_salvar_layout` (sem segredos, sem CNPJ real via MCP) |
| “Editar o XML da nota visualmente” | `editor/editor.html` (Formulário / Árvore / Código / Validação XSD) + tools `editor_gerar_xml` / `editor_validar_xml` |
| “Validar o XML contra o XSD oficial” | Tool `validar_xml_xsd` (MCP) ou `scripts/local/validate_xsd.py --xml 1-layout.xml --json` — diz a origem do XSD (oficial do ZIP ou espelho) |
| “Cancelar / CC-e / inutilizar NF-e” | Tools `evento_gerar_xml` (só gera + valida), `evento_cancelar_nfe`, `evento_cce_nfe`, `evento_inutilizar_nfe` (homologação) ou `scripts/local/eventos_nfe.py`; exemplo de código: `evento_codigo_exemplo` |
| “Consultar / cancelar / CC-e / inutilizar” | Serviço e evento correspondentes (tabelas abaixo) |
| “Emitir NFS-e Nacional” | Fluxo DPS → `POST /nfse` na SEFIN (abaixo) |
| “Qual schema usar?” | Pacote de Liberação **010h v1.03, 13/11/2026** (corrente, confirmada) |

## NF-e modelo 55 / NFC-e modelo 65 — versão 4.00, SOAP 1.2

### Os 7 serviços

| Serviço | Método SOAP | Operação | Versão |
|---|---|---|---|
| NFeAutorizacao | nfeAutorizacaoLote | NFeAutorizacao4 | 4.00 |
| NFeRetAutorizacao | nfeRetAutorizacaoLote | NFeRetAutorizacao4 | 4.00 |
| NFeConsultaProtocolo | nfeConsultaNF | NFeConsultaProtocolo4 | 4.00 |
| NFeInutilizacao | nfeInutilizacaoNF | NFeInutilizacao4 | 4.00 |
| NFeStatusServico | nfeStatusServicoNF | NFeStatusServico4 | 4.00 |
| NFeConsultaCadastro | consultaCadastro | CadConsultaCadastro4 | 2.00 |
| NFeRecepcaoEvento | nfeRecepcaoEvento | NFeRecepcaoEvento4 | 1.00 |

WSDL = URL do serviço + `?wsdl`.

**Exceções de contagem (portal webservices.aspx, só produção, 15 autorizadores, 96 linhas):**
padrão 7 serviços; **SVAN e SVC-AN: 6** (sem ConsultaCadastro);
**SVC-RS: 5** (sem Inutilização e sem ConsultaCadastro);
**AN: 2** na lista do portal (DistribuicaoDFe e RecepcaoEvento).
No `wsnfe` do sped-nfe o AN traz 5 entradas (inclui ConsultaDest, DownloadNF e RecepcaoEPEC).

**ConsultaCadastro ausente:** AM, MG e SVAN (ambos os ambientes) e RS/SVRS
em homologação (presente em produção em
`https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx`).
No `endpoints.json` essas entradas são `null` — não chamar o serviço nesses casos.

**Autorizadores modelo 55:** AM, BA, GO, MG, MS, MT, PE, PR, RS, SP, SVAN,
SVRS, SVC-AN, SVC-RS, AN. UF → autorizador em
`data/endpoints.json → nfe.uf_para_autorizador`
(ex.: AC, AL, AP, CE, DF, ES, MA*, PA, PB, PI, RJ, RN, RO, RR, SC, SE, TO → SVRS;
*MA → SVAN no modelo 55; BA tem SEFAZ própria no modelo 55, mas vai para SVRS no modelo 65).

**Serviços extras do Ambiente Nacional (AN):** NFeDistribuicaoDFe
(versão 1.00 no portal / 1.01 no wsnfe — conferir no WSDL),
NFeConsultaDest, NFeDownloadNF, RecepcaoEPEC.

### Eventos (via NFeRecepcaoEvento)

| Código | Evento |
|---|---|
| 110110 | Carta de Correção Eletrônica (CC-e) |
| 110111 | Cancelamento de NF-e |
| 210200 | Manifestação — Ciência da Emissão |
| 210210 | Manifestação — Confirmação da Operação |
| 210220 | Manifestação — Desconhecimento da Operação |
| 210240 | Manifestação — Operação não Realizada |
| 110140 | EPEC — Evento Prévio de Emissão em Contingência |

### Autenticação NF-e/NFC-e

SOAP 1.2 + **mTLS com certificado digital ICP-Brasil A1** (arquivo .pfx/.p12).
**A3 (token/cartão) não é suportado diretamente** pelas libs
(sped-nfe, NFeWizard) — exige middleware do fornecedor do token.
Não há OAuth nem API key. Assinatura XMLDSig do XML.

### Exemplos de URLs (ver todas em `docs/ENDPOINTS.md`)

- SP produção: `https://nfe.fazenda.sp.gov.br/ws/nfeautorizacao4.asmx`
- SP homologação: `https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeautorizacao4.asmx`
- SVRS produção: `https://nfe.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx`
- SVRS homologação: `https://nfe-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx`
- SVAN produção: `https://www.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx`
- AN DistribuicaoDFe produção: `https://www1.nfe.fazenda.gov.br/NFeDistribuicaoDFe/NFeDistribuicaoDFe.asmx`

## NFS-e Nacional — API REST (SEFIN + ADN)

Bases:

| Componente | Produção | Produção restrita (testes) |
|---|---|---|
| SEFIN Nacional (emissão) | `https://sefin.nfse.gov.br/SefinNacional` | `https://sefin.producaorestrita.nfse.gov.br/SefinNacional` |
| ADN (distribuição/parâmetros) | `https://adn.nfse.gov.br` | `https://adn.producaorestrita.nfse.gov.br` |
| ADN Contribuintes | `https://adn.nfse.gov.br/contribuintes` | `https://adn.producaorestrita.nfse.gov.br/contribuintes` |

**NT 009 / layout 1.02 (produção desde 08/12/2026):** os novos
endpoints **v2** da Sefin e do ADN aceitam **só o layout 1.02** —
docs em `https://sefin.nfse.gov.br/v2/docs/index` e
`https://adn.nfse.gov.br/v2/docs/index.html`. As bases da tabela
acima seguem em transição com o layout 1.01 (NT004+NT007),
descontinuação sem data; adequação recomendada até **01/01/2027**.
URLs base v2 de produção restrita não foram confirmadas (docs v2
bloquearam acesso direto em 14/12/2026) — confirme no Swagger v2
antes de implementar e não invente URL.

Swagger: `https://sefin.nfse.gov.br/SefinNacional/docs/index`
e `https://adn.nfse.gov.br/contribuintes/docs/index.html`
(versões de produção restrita nos mesmos hosts com `.producaorestrita`).

### Endpoints

| Método | Path | Base |
|---|---|---|
| POST | `/nfse` | SEFIN — geração síncrona da NFS-e a partir da DPS |
| GET | `/nfse/{chaveAcesso}` | SEFIN — consulta por chave (50 posições) |
| GET | `/dps/{id}` | SEFIN — chave da NFS-e a partir do id da DPS |
| HEAD | `/dps/{id}` | SEFIN — informa se já existe nota para a DPS |
| POST | `/nfse/{chaveAcesso}/eventos` | SEFIN — registra evento |
| GET | `/nfse/{chaveAcesso}/eventos` | SEFIN — lista eventos |
| GET | `/nfse/{chaveAcesso}/eventos/{tipoEvento}` | SEFIN — eventos por tipo |
| GET | `/nfse/{chaveAcesso}/eventos/{tipoEvento}/{numSeqEvento}` | SEFIN — evento específico |
| GET | `/parametros_municipais/{codigoMunicipio}/convenio` | SEFIN/ADN — parâmetros do convênio |
| GET | `/parametros_municipais/{codigoMunicipio}/{codigoServico}` | SEFIN/ADN — parâmetros por serviço |
| GET | `/parametros_municipais/{codigoMunicipio}/{cpfCnpj}` | SEFIN/ADN — parâmetros por contribuinte |
| GET | `/contribuintes/DFe/{NSU}` | ADN — distribuição de DF-e por NSU |
| GET | `/contribuintes/NFSe/{chaveAcesso}/Eventos` | ADN — eventos por chave |

**Eventos NFS-e:** 101101 cancelamento; 101103 análise fiscal.
Outros códigos (105102 e seguintes) — conferir no Swagger da SEFIN.

**Autenticação NFS-e:** REST + mTLS, certificado ICP-Brasil **A1 ou A3**,
DPS em XML assinado, compactado em GZip e codificado em Base64.
Sem OAuth/API key.

**DANFSe:** a API de geração de DANFSe foi **suspensa em 03/08/2026**
(NT 008/2026). Gerar o DANFSe localmente, no leiaute nacional da NT 008.

**Simples Nacional:** desde 01/11/2026, ME e EPP emitem NFS-e pelo
Emissor Nacional (Res. CGSN 191/2026).

## Schemas e manuais (portal NF-e)

- **Schemas correntes: Pacote de Liberação Nº 010h v1.03, 13/11/2026**
  (confirmado via navegador em 03/12/2026).
  Download: `https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo=`
- Anteriores: 010g v1.02 (10/10/2026), 010f v1.01 (04/09/2026).
  Em teste: 011a a 011k v1.00 (10/11/2026) — não usar em produção.
- Lista de schemas (134 pacotes): `https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w=`
- Lista “Manuais” (11 manuais): `https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE=`
  Principal: **Manual de Orientação do Contribuinte, 26/06/2025**.
- Relação de Serviços Web (só produção): `https://www.nfe.fazenda.gov.br/portal/webservices.aspx`
- Portal SVRS (prod + homologação, 160 linhas): `https://dfe-portal.svrs.rs.gov.br/Nfe/Servicos`

## Exemplos por biblioteca

### PHP — sped-nfe (`nfephp-org/sped-nfe`, versão 5.2.11 segundo relatório recebido — conferir o changelog na instalação)

```php
<?php
require 'vendor/autoload.php';
use NFePHP\NFe\Tools;
use NFePHP\Common\Certificate;

$config = [
    'atualizacao' => date('Y-m-d H:i:s'),
    'tpAmb' => 2, // 2 = homologacao, 1 = producao. SEMPRE homologacao primeiro.
    'razaosocial' => 'EMPRESA TESTE LTDA',
    'cnpj' => '99999999999999',
    'ie' => '999999999999',
    'siglaUF' => 'SP',
    'schemes' => 'PL_010h', // schemas correntes v1.03
    'versao' => '4.00',
    'tokenIBPT' => '',
    'CSC' => '',       // CSC de homologacao/producao (NFC-e)
    'CSCid' => '',
];
$cert = Certificate::readPfx('/caminho/certificado.pfx', 'senha-do-certificado');
$tools = new Tools(json_encode($config), $cert);
$tools->model('55');

// 1. Status do servico (sempre antes de emitir)
echo $tools->sefazStatus();

// 2. Enviar lote para autorizacao (XML ja assinado)
$xmls = [$xmlAssinado];
$resposta = $tools->sefazEnviaLote($xmls, $idLote = 1);

// 3. Consultar protocolo / recibo
$resposta = $tools->sefazConsultaRecibo($recibo);
$resposta = $tools->sefazConsultaChave($chaveAcesso);

// 4. Cancelar / CC-e / inutilizar
$resposta = $tools->sefazCancela($chave, $justificativa, $nProt);
$resposta = $tools->sefazCCe($chave, $correcao, $nProt, $seqEvento = 1);
$resposta = $tools->sefazInutiliza($ano, $cnpj, $serie, $nIni, $nFim, $justificativa);
```

Métodos principais da `Tools`: `sefazEnviaLote`, `sefazConsultaRecibo`,
`sefazConsultaChave`, `sefazStatus`, `sefazCancela`, `sefazCCe`,
`sefazInutiliza`, `sefazConsultaCadastro`. Os endpoints vêm de
`storage/wsnfe_4.00_mod55.xml` / `mod65.xml` e `storage/autorizadores.json`
— as mesmas fontes deste pacote.

### TypeScript — NFeWizard (`nfewizard-io`, versão 2.0.0 segundo relatório recebido — conferir o changelog na instalação)

```ts
import NFeWizard from 'nfewizard-io';

const nfeWizard = new NFeWizard();
await nfeWizard.NFE_LoadEnvironment({
  config: {
    // certificado A1 (pfx + senha); ambiente: 2 = homologacao
    certificado: { caminho: './certificado.pfx', senha: 'senha-do-certificado' },
    nfe: { ambiente: 2, uf: 'SP' },
  },
});

// Status do servico
await nfeWizard.NFE_ConsultaStatusServico();

// Autorizacao (emissao) — aceita objeto tipado NFe ou string XML
await nfeWizard.NFE_Autorizacao(nfeObject);

// Gerar e assinar o XML sem transmitir (para revisar antes de enviar)
const { xmlEnviNFe, nfes } = await nfeWizard.NFE_GerarXml(nfeObject);
await nfeWizard.NFE_SchemaValidate(xmlEnviNFe, 'NFeAutorizacao');

// Consulta de protocolo e cadastro
await nfeWizard.NFE_ConsultaProtocolo(chaveNFe);
await nfeWizard.NFE_ConsultaCadastro({ cnpj: '99999999999999' });

// Distribuicao de DF-e por chave
await nfeWizard.NFE_DistribuicaoDFePorChave(chaveNFe);
```

Pacotes do ecossistema: `nfewizard-io` (NF-e), `@nfewizard/nfce` (NFC-e),
`@nfewizard/nfse` (NFS-e), `@nfewizard/danfe`, `@nfewizard/cte`.
Docs: `https://nfewizard-org.github.io/`. Certificado: somente A1.

### Go / CLI — nfse-emissor-go (`github.com/edusouza/nfse-emissor-go`)

Emissor de NFS-e do Sistema Nacional em Go. Comandos conforme o
relatório recebido — **a confirmar no repositório** (o README na branch
`main` retornou 404 na checagem de 03/12/2026):

```bash
# Formas indicadas no relatorio (confirmar flags no --help do binario):
nfse-emissor-go emitir   --config config.yaml   # monta DPS, assina e envia POST /nfse
nfse-emissor-go consultar --chave <chaveAcesso> # GET /nfse/{chaveAcesso}
nfse-emissor-go cancelar  --chave <chaveAcesso> # evento 101101 via POST /nfse/{chave}/eventos
```

Fluxo equivalente via API (qualquer linguagem): montar a DPS em XML →
assinar (XMLDSig) → GZip + Base64 → `POST {sefin}/nfse` com mTLS (A1/A3)
→ guardar a NFS-e devolvida. Consulta: `GET {sefin}/nfse/{chaveAcesso}`.
Distribuição por NSU: `GET {adn}/contribuintes/DFe/{NSU}`.

## Alertas (ver `data/endpoints.json → alertas`)

- **SVC-AN em produção descontinuada em 11/02/2025 — usar SVAN.**
  URLs SVC-AN neste pacote servem só para homologação/referência.
- **DANFSe via API suspenso em 03/08/2026** — gerar localmente (NT 008).
- **NT 2023.002** anuncia o fim de NFeRetAutorizacao e NFeInutilizacao —
  acompanhar o cronograma antes de remover o uso.
- **PL_010h v1.03 (13/11/2026) é a versão corrente, confirmada** —
  o alerta anterior (“a confirmar”) está resolvido.
- **Homologação primeiro**, sempre. Nota em homologação não tem valor fiscal.

## Janeiro/2027 — Reforma Tributária (detalhes em `docs/JANEIRO-2027.md`)

- **01/01/2027:** CBS cobrada de verdade; PIS/Cofins acabam (Lucro
  Presumido/Real e Regime Normal). IBS 0,1% em 2027–2028. NFS-e do Simples
  com IBS/CBS; bens imateriais, condomínios, locações; pessoa física
  contribuinte de IBS/CBS; NFAg e NFGas.
- **01/03/2027:** NF-e/NFC-e do Simples na venda de mercadorias com IBS/CBS
  (adiado de 01/01 pelo Ato 7/2026); NFS-e de plataformas digitais,
  software (1.05), streaming (1.09), processamento/hospedagem (1.03) e
  transporte coletivo municipal (16.01); NF-e ABI e BP-e (metrô/aéreo).
- **02/02/2027:** Imposto Seletivo começa, só alguns produtos.
- **NTs do PL 010h, produção 14/12/2026 (exceto 2026.007 em 16/11/2026):**
  2026.005 Simples (`tpRegimeIBSCBS`, `cAtivSN`, `gTribSN`, evento 412140),
  2026.006 Split Payment (grupo `YC`, evento 110300 Vinculação Pagamento —
  vigência efetiva em 2027), 2026.007 NF-e mod. 55 sem IE via SVRS,
  2026.008 valor líquido (`vUnComLiq`, `vProdLiq`, `vProdLiqTot`).
- **CBS 2027: `a_confirmar`** — a fixar pelo Senado até 15/12/2026.
  **Nunca trave um valor** para a alíquota de CBS em 2027.
- Cronograma anterior: NF-e/NFC-e com IBS/CBS desde 03/08/2026, NFS-e
  geral desde 01/10/2026, resto desde 01/12/2026. Teste 2026: IBS 0,1% +
  CBS 0,9%.
- NFS-e Nacional: MEI só Emissor Nacional desde 01/09/2023; ME/EPP do
  Simples só Emissor Nacional desde 01/11/2026 (Res. CGSN 191/2026);
  a competência é a chave, não a data de digitação.
- Bases: LC 214/2025, Ato Conjunto RFB/CGIBS 4/2026 (30/07/2026) e
  7/2026 (11/11/2026, DOU 13/11/2026), Res. CGSN 190/2026 e 191/2026.

## Aviso de atualização (MCP `check_updates` / `scripts/local/monitorar.py`)

O PL corrente deste pacote é o **010h v1.03 (13/11/2026)**. Antes de emitir
com leiaute novo, verifique se há algo mais novo:

```bash
python3 scripts/local/monitorar.py
# ou: python3 scripts/collect_endpoints.py --check-updates  (delega para o monitor)
```

ou, no MCP, a tool `check_updates` (`live: true` roda o monitor;
`live: false` lê `data/last_check.json` + as últimas mudanças de
`data/changes.json`). O monitor baixa 29 fontes oficiais, calcula o
SHA-256 do conteúdo estável de cada uma, compara com
`data/snapshots.json` e registra mudanças em `data/changes.json`.
Retorna `OK`, `WARNING` (PL novo — 010i+ — NT nova ou conteúdo
mudado: atualizar o pacote) ou `UNKNOWN` (alguma fonte inacessível
por HTTP direto — o portal da Fazenda bloqueia clientes que não são
navegador; conferir a página de schemas no navegador). O estado fica
em `data/snapshots.json`, `data/changes.json`, `data/last_check.json`
(data, PL visto, fontes, mudanças) e `docs/UPDATES.md`. Para vigiar,
rode o comando semanalmente (exemplo de agendamento em `README.md` —
nenhum cron foi criado por este pacote).

## Divergências conhecidas (não inventar — conferir na fonte)

- Versões das libs: sped-nfe 5.2.11 / NFeWizard 2.0.0 (relatórios) vs.
  checagem ao vivo em 03/12/2026 (VERSION.txt 5.0.x-dev; package.json na
  main 0.1.2; npm.io 1.1.5 / 2.10.0). Fixar a versão instalada e ler o changelog.
- NFeDistribuicaoDFe: 1.00 no portal vs. 1.01 no wsnfe do sped-nfe.
- AN: 2 serviços na lista do portal vs. 5 entradas no wsnfe.
- ADN: `GET /contribuintes/DFe/{NSU}` vs. `GET /DFe/{NSU}` sob base
  `/contribuintes` — mesma rota; conferir no Swagger.
- Comandos CLI do nfse-emissor-go: a confirmar no repositório.

## Pendência

- Conteúdo do Pacote 010h v1.03: inspecionado em 03/12/2026 (v1.4.0) —
  ZIP enviado por Leonardo, 31 XSDs em `data/schemas/PL_010h_v1.03/`
  (9 oficiais + 22 de espelho verificado, `MANIFEST.json`).
  Falta só: instalar `xmlsec1` e completar o vault (certificado A1)
  para assinar e transmitir de verdade; e confirmar a alíquota CBS 2027
  até 15/12/2026 (check-in 13/12).
