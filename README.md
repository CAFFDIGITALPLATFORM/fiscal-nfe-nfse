# fiscal-nfe-nfse — Endpoints NF-e / NFC-e / NFS-e Nacional

> **Idioma / Language:** este pacote é bilíngue (PT/EN). Você está lendo a versão em português — [read the English version](README.en.md). A documentação em inglês está em [`docs/en/`](docs/en/) e a Skill em inglês em [`skills/nfe-nfse-emissao/SKILL.en.md`](skills/nfe-nfse-emissao/SKILL.en.md). No CLI, use `fiscal-nfe-nfse --lang en`; no MCP, `FISCAL_LANG=en`. O site de documentação tem um seletor PT/EN.

Pacote **emissor completo** + dados e ferramentas com **todos os endpoints
oficiais para emitir NF-e (modelo 55), NFC-e (modelo 65) e NFS-e Nacional**,
coletados do portal da NF-e, do `sped-nfe`, do `NFeWizard` e do
`nfse-emissor-go`, com as correções feitas no navegador em 03/12/2026 e o
cronograma da Reforma Tributária de janeiro/2027.

> **Este pacote É um emissor completo de NF-e / NFC-e / NFS-e Nacional.**
> O MCP orquestra a emissão e os scripts locais em `scripts/local/`
> (`layout_formulator`, `sign_nfe`, `send_nfe`, `send_nfse`, `eventos_nfe`,
> `validate_xsd`) geram o XML, assinam com o seu certificado A1 e
> transmitem via SEFAZ/SEFIN. Você interage pelo [emissor localhost](docs/EMISSOR-LOCALHOST.md)
> em http://127.0.0.1:8765 ou depositando a entrada em `vault/entrada/`.
> A emissão real exige o seu certificado digital A1 no `vault/` (guiado
> pelo wizard `vault_setup.py`), sempre em **homologação primeiro**
> (tpAmb=2).

> **Criado por Leonardo Lima Borges — CAFF DIGITAL PLATFORM.**

## Dois modos de uso: emissor ou implementador

Este sistema funciona de **duas formas**, e você escolhe:

1. **Como emissor** — o próprio pacote emite NF-e, NFC-e e NFS-e Nacional por você: o MCP orquestra a emissão e os scripts locais geram o XML, assinam com o seu certificado A1 e transmitem via SEFAZ/SEFIN (emissor localhost em http://127.0.0.1:8765 ou `vault/entrada/`).
2. **Como implementador** — você constrói o **seu próprio emissor**, no seu sistema, **na linguagem de programação que você quiser** (PHP, TypeScript, Go, Python, Java, C#...). Nesse modo, o MCP e a Skill são o guia de implementação: endpoints oficiais, leiautes, schemas, regras de validação e o passo a passo de integração — **sem obrigar Python**; a linguagem é a sua.

## Segurança: criptografia ponta a ponta (obrigatório)

O certificado A1 é a identidade fiscal da empresa: quem o rouba emite em nome dela. Por isso, **se a chave privada/certificado (ou a senha) for ficar no lado do servidor, este sistema exige sempre criptografia ponta a ponta**: criptografar **no cliente**, com chave que só o cliente conhece; o servidor guarda **só o texto cifrado**; **descriptografar sempre no lado do cliente** — o servidor nunca vê a chave em claro. Nunca guarde certificado ou senha em claro em banco de dados, nem cifrados com chave do próprio servidor (quem invade leva o cofre e a chave juntos). É assim que se evita o roubo em massa de certificados quando um sistema é invadido. Guia completo: [docs/SEGURANCA-CRIPTOGRAFIA.md](docs/SEGURANCA-CRIPTOGRAFIA.md). O MCP impõe a regra nas instruções do handshake e no resource `fiscal://seguranca-criptografia`.

## Apoie o projeto

Este é um projeto gratuito e de código aberto. Se ele te ajudou e você
puder contribuir com melhorias, nossa chave Pix é: **leo@venhapix.com** —
qualquer valor é bem-vindo e ajuda a manter o projeto atualizado.
Contribuir é totalmente opcional.

- Site de documentação: https://caffdigitalplatform.github.io/fiscal-nfe-nfse/
- Repositório: https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse
- Instalar: `npm install -g fiscal-nfe-nfse`
- **Licença:** [MIT](LICENSE) — Copyright (c) 2026 CAFF DIGITAL (Leonardo Lima Borges). Uso livre, veja o arquivo `LICENSE`.

## Instalar via npm

> Pacote `fiscal-nfe-nfse` v1.5.4 — requer Node.js 18+ e Python 3.10+ (o MCP é Python stdlib).

```bash
npm install -g fiscal-nfe-nfse
fiscal-nfe-nfse --check     # lista as 25 tools do MCP
fiscal-nfe-nfse --simulate  # simulação do wizard, 19 passos, sem A1 real
# ou sem instalar: npx fiscal-nfe-nfse --check
```

Configuração MCP (Claude Desktop): `command: fiscal-nfe-nfse`, sem argumentos. Os arquivos do pacote npm estão em `npm/` (`package.json`, `bin/fiscal-nfe-nfse.js`, `README.md`). Para publicar uma nova versão no npm, depois de `npm login`: `cd npm && npm publish` (o `prepack` sincroniza `mcp/`, `scripts/`, `data/`, `docs/`, `editor/`, `site/`, `skills/` e o `LICENSE` do repo para dentro do pacote).

## Novidades da v1.5.4

- **NT 009 da NFS-e Nacional (layout v1.02) incorporada:** endpoints v2 da Sefin e do ADN (produção desde 08/12/2026, só layout 1.02) no catálogo (`data/endpoints.json`), cronograma de janeiro/2027, Skill e monitor (novas fontes `sefin-v2-docs`/`adn-v2-docs`). Endpoints atuais seguem em transição com layout 1.01 (NT004+NT007); adequação recomendada até 01/01/2027. URLs base v2 de produção restrita não confirmadas (docs v2 bloquearam acesso direto em 14/12/2026) — registradas como não verificadas, sem URL inventada. Detectado pela vigilância semanal de 14/12/2026.

## Novidades da v1.5.3

- **NT 2026.002 v1.11 no monitoramento:** o marco de 14/12/2026 em `data/endpoints.json` e `docs/JANEIRO-2027.md` agora inclui a NT 2026.002 v1.11 e suas três regras de validação (I08-180/rejeição 375, BA02-35 e VC02-40/rejeição 679), que vedam NF-e de saída referenciando NFC-e, CF-e-SAT ou DANFE Simplificado Tipo 2, salvo complementar/devolução — o MCP passa a alertar sobre ela.
- **Site:** o botão de download (.zip) foi substituído pelo comando `npm install -g fiscal-nfe-nfse`.
- **Boas-vindas no CLI:** ao iniciar, o `fiscal-nfe-nfse` exibe a tela de boas-vindas com os dois modos de uso (emissor ou implementador, na linguagem que o usuário quiser), a contribuição ao projeto e os créditos — Leonardo Lima Borges, CAFF DIGITAL PLATFORM. READMEs, site e Skill deixam os dois modos explícitos.
- **Criptografia ponta a ponta (regra obrigatória):** se a chave/certificado for ficar no servidor, o MCP e a Skill exigem criptografia ponta a ponta — cifrar no cliente, servidor guarda só o texto cifrado, descriptografar sempre no cliente. Instruções no handshake do MCP, novo resource `fiscal://seguranca-criptografia` e guia [docs/SEGURANCA-CRIPTOGRAFIA.md](docs/SEGURANCA-CRIPTOGRAFIA.md), para evitar roubo de certificados em invasões a sistemas.

## Novidades da v1.5.0

- **Pacote bilíngue PT/EN com escolha de idioma:** o português continua o padrão; a versão em inglês está em `README.en.md`, `docs/en/` (14 docs), `skills/nfe-nfse-emissao/SKILL.en.md` e `editor/editor.en.html`. No CLI, `fiscal-nfe-nfse --lang en`; no MCP, `FISCAL_LANG=en`; o site de documentação tem um seletor PT/EN. Nomes de campos SEFAZ, URLs, chaves JSON e flags de CLI não mudam de idioma.
- **Modo emissor localhost:** `scripts/local/servidor_emissor.py` (só stdlib Python) serve a interface em HTML em http://127.0.0.1:8765 — listar/carregar layouts, receber upload de arquivos em `vault/entrada/` e gerar + validar o XML em homologação (DRAFT, dry-run, sem transmitir). Ver `docs/EMISSOR-LOCALHOST.md`.
- **Posicionamento corrigido:** o pacote **é um emissor completo** — o MCP orquestra a emissão e os scripts locais geram, assinam e transmitem a nota (os docs antigos diziam que ele não emitia; ver `docs/AUDIT.md`, §8). A emissão real continua exigindo o certificado A1 do usuário no `vault/`, guiado pelo wizard.

## Arquivos

| Arquivo | O que é |
|---|---|
| `scripts/collect_endpoints.py` | Coletor automatizador (Python stdlib). `--offline` gera tudo do snapshot embutido; `--online` rebaixa as fontes; `--check` valida URLs; `--check-updates` compara o PL local com o portal |
| `data/endpoints.json` | Consolidado: NF-e 55, NFC-e 65, NFS-e Nacional, auth, alertas, divergências, `janeiro_2027`, `cobertura_nacional` |
| `data/last_check.json` | Estado do último `--check-updates` (data, PL visto, hash das páginas) |
| `docs/ENDPOINTS.md` | Tabelas completas por autorizador × ambiente × serviço |
| `docs/JANEIRO-2027.md` | Cronograma IBS/CBS 2027 (LC 214/2025, Atos 4 e 7/2026, NTs 2026.005–008) |
| `docs/UPDATES.md` | Último check de atualizações |
| `data/other_dfe.json` | Outros DF-e: CT-e, MDF-e, BP-e, NF3e, NFCom, DC-e, NFAg, NFGas, NF-e ABI, NFS-e Via, DeRE, DIR/Duimp (14 documentos, 7 com endpoints verificados) |
| `docs/EMISSOR-LOCALHOST.md` | Emissor localhost (servidor `scripts/local/servidor_emissor.py`, porta 8765): interface em HTML + `vault/entrada/` — o modo recomendado de emitir |
| `docs/AUDIT.md` | Auditoria honesta: o que o pacote faz e o que NÃO faz (ler antes de abrir o PL 010h) |
| `docs/OTHER-DFE.md` | Outros DF-e: tabela, serviços verificados no SVRS e o que falta integrar |
| `mcp/server.py` | Servidor MCP stdio v1.5.4, spec **2025-11-25** (negociação de versão, resources, prompts, `outputSchema`, anotações): 19 tools + 6 novas (validação XSD + eventos NF-e) = **25 tools** — ver “Servidor MCP” |
| `scripts/local/validate_xsd.py` | Validação de XML contra os XSDs oficiais do PL_010h v1.03 (lxml) + checagem estrutural; diz a origem de cada XSD (oficial do ZIP ou espelho) |
| `scripts/local/simular_wizard.py` | **Simulação de ponta a ponta do wizard, sem A1 real**: staging + vault simulado (cert. de teste), wizard completo, mock de transmissão (cStat 100 SIMULADO) e as 25 tools do MCP via stdio — ver `docs/SIMULACAO.md` (19/19 PASS em 03/12/2026) |
| `scripts/local/eventos_nfe.py` | Eventos NF-e: cancelamento (110111), CC-e (110110) e inutilização (serviço próprio); valida XSD, assina com xmlsec1, transmite em homologação por padrão |
| `data/schemas/PL_010h_v1.03/` | 31 XSDs: 9 oficiais do ZIP enviado por Leonardo + 22 de espelho verificado, com `MANIFEST.json` (sha256 + origem por arquivo) |
| `docs/VALIDACAO-XSD.md` | Validação XSD oficial: origens, saída, resultado do XML de exemplo, armadilhas do leiaute |
| `docs/EVENTOS-NFE.md` | Eventos NF-e: regras, prazos, limites, uso local e via MCP |
| `scripts/local/adapter_homologacao.py` | Adaptador NF-e SOMENTE em homologação (tpAmb=2; produção bloqueada). Gera XML do layout, assina e transmite em homologação |
| `scripts/local/layout_formulator.py` | Formulador de layout da empresa: valida layout + entrada, gera XML NF-e conforme o leiaute oficial do PL_010h (cNF, cEAN, gIBSCBS, ICMSTot completo) e já valida contra o XSD; gera `docs/IMPLEMENTAR-EMISSOR.md` |
| `scripts/local/editor_layout.py` | Operações locais do editor: listar/carregar/salvar layouts, validar XML em `vault/saida/` |
| `vault/layouts/empresa-padrao.json` | Layout padrão da empresa (template, placeholders 999...) + `vault/layouts/README-LAYOUTS.md` |
| `editor/editor.html` | Editor XML visual: Formulário / Árvore / Código / **Validação XSD**, valida PL 010h, exporta XML e entrada JSON — servido pelo emissor localhost (http://127.0.0.1:8765) ou como arquivo local |
| `site/index.html` | Site de documentação (GitHub Pages, estático, sem dependências): passo a passo, docs, instalação e doação — ver `docs/SITE.md` |
| `docs/SITE.md` | Como funciona e como atualizar o site de documentação |
| `docs/ADAPTADOR-HOMOLOGACAO.md` | Adaptador de homologação: fluxo, bloqueio de produção, limites |
| `docs/EDITOR-XML.md` | Editor XML visual: abas, uso, tools MCP do editor |
| `docs/IMPLEMENTAR-EMISSOR.md` | Esqueletos PHP (sped-nfe) e TS (NFeWizard) para implementar um emissor com o layout |
| `../custom-skills/nfe-nfse-emissao/SKILL.md` | Skill completa (quando usar, exemplos PHP/TS/Go, alertas) |

## Contagem (ver `data/endpoints.json → cobertura_nacional`)

- **NF-e modelo 55:** 15 autorizadores no `wsnfe` (AM, BA, GO, MG, MS, MT, PE,
  PR, RS, SP, SVAN, SVRS, SVC-AN, SVC-RS, AN) + aliases SVC-AN/SVC-RS →
  **224 entradas de URL** (produção + homologação), 113 só em produção.
  O portal `webservices.aspx` lista **96 linhas em produção** — a diferença
  vem dos aliases, dos serviços extras do AN e dos dois ambientes no `wsnfe`.
- **NFC-e modelo 65:** 28 chaves (26 UFs + SVRS + aliases) → **170 entradas**.
- **URLs únicas (55 + 65): 323.**
- **NFS-e Nacional (REST): 13 endpoints** — 8 SEFIN + 2 ADN + 3 parametrização.
- **Cobertura:** todos os 15 autorizadores × produção/homologação; portal
  SVRS com 160 linhas (12 autorizadores × 2 ambientes).

Exceções já marcadas: ConsultaCadastro ausente em AM, MG e SVAN (ambos os
ambientes) e em RS/SVRS-homologação; Inutilização ausente em SVC-RS;
SVAN/SVC-AN com 6 serviços, SVC-RS com 5, AN com 2 na lista do portal.

## Como rodar

```bash
# 1. Gerar tudo a partir do snapshot embutido (zero rede, zero tokens de pesquisa)
python3 scripts/collect_endpoints.py --offline

# 2. Rebaixar as fontes oficiais e regenerar
python3 scripts/collect_endpoints.py --online

# 3. Validar URLs (HEAD, sem transmitir nota)
python3 scripts/collect_endpoints.py --check

# 4. Verificar se há PL/NT/URL mais nova que a local (PL_010h v1.03)
python3 scripts/collect_endpoints.py --check-updates
```

Validar o código:

```bash
python3 -m py_compile scripts/collect_endpoints.py mcp/server.py
```

## Servidor MCP

```bash
python3 mcp/server.py   # JSON-RPC 2.0 sobre stdio
```

Exemplo:

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"resolve_endpoint","arguments":{"uf":"SP","ambiente":"producao","servico":"NFeAutorizacao","modelo":"55"}}}' | python3 mcp/server.py
echo '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"check_updates","arguments":{"live":false}}}' | python3 mcp/server.py
```

Tools (25): `list_endpoints`, `resolve_endpoint`, `nfe_servicos`,
`nfse_endpoints`, `emitir_checklist`, `check_updates`, `list_other_dfe`,
`emitir_nfe_local`, `emitir_nfse_local`, `consultar_nota_local`,
`gestor_resumo`, `auditar_local` (v1.2.0) +
`editor_listar_layouts`, `editor_carregar_layout`,
`editor_salvar_layout`, `editor_gerar_xml`, `editor_validar_xml`,
`adaptador_homologacao_status`, `adaptador_homologacao_emitir` (v1.3.0) +
`validar_xml_xsd`, `evento_gerar_xml`, `evento_cancelar_nfe`,
`evento_cce_nfe`, `evento_inutilizar_nfe`, `evento_codigo_exemplo` (v1.4.0).
O MCP orquestra a emissão local: as tools de emissão chamam os scripts
em `scripts/local/`, que geram o XML, assinam com o A1 do `vault/` e
transmitem via SEFAZ/SEFIN — o adaptador só emite em homologação
(produção bloqueada nele por desenho). O servidor nunca pede certificado.

**Padrão MCP (auditoria 03/12/2026):** servidor v1.5.4 na spec
**2025-11-25** — `initialize` negocia a versão (aceita 2024-11-05,
2025-03-26, 2025-06-18 e 2025-11-25; versão desconhecida cai para
2025-11-25), capabilities `tools` + `resources` + `prompts`, resources
`fiscal://endpoints.json` e `fiscal://other-dfe.json`, prompt
`emitir_checklist`, `outputSchema` (resposta em `structuredContent`)
e anotações `readOnlyHint` em todas as tools. `notifications/cancelled`
e `ping` tratados. Transporte **stdio** (válido para servidor local).
**Streamable HTTP é o transporte remoto atual e não está
implementado** — só seria necessário se o MCP fosse exposto na rede,
caso em que também seria preciso OAuth 2.1. A revisão 2026-07-28
(stateless, emergente) não foi adotada sem teste.

## Adaptador de homologação + layout + editor XML (v1.3.0)

Ver `docs/ADAPTADOR-HOMOLOGACAO.md` e `docs/EDITOR-XML.md`.

```bash
# 1. Criar o layout da empresa (copiar o template, editar localmente)
cp vault/layouts/empresa-padrao.json vault/layouts/minha-empresa.json

# 2. Gerar o XML (DRAFT) com o layout
python3 scripts/local/layout_formulator.py --layout minha-empresa.json \
    --entrada exemplo-nfe-layout-001.json

# 3. Prontidão do adaptador (só homologação, tpAmb=2)
python3 scripts/local/adapter_homologacao.py --status --json

# 4. Emitir em homologação (produção é RECUSADA pelo adaptador)
python3 scripts/local/adapter_homologacao.py --emitir \
    --entrada exemplo-nfe-layout-001.json --layout minha-empresa.json
```

Ou abra `editor/editor.html` no navegador (arquivo local, sem rede):
Formulário → Árvore → Código → **Validação XSD**, valida PL 010h,
exporta XML e a entrada JSON para `vault/entrada/`.

Limites: o XML gerado segue o leiaute oficial do PL 010h e é validado
contra o XSD pelo formulador — mas sai DRAFT (sem `<Signature>`) e
nunca é transmitido sem assinar; homologação não tem valor fiscal.

## Validação XSD oficial + eventos NF-e (v1.4.0)

Ver `docs/VALIDACAO-XSD.md` e `docs/EVENTOS-NFE.md`.

```bash
# Validar o XML de exemplo contra o XSD oficial do PL_010h
python3 scripts/local/validate_xsd.py --xml 1-layout.xml --json
# Resultado em 03/12/2026: 1 erro apenas — falta <Signature> (DRAFT).
# O XML está conforme o leiaute oficial; assine antes de transmitir.

# Gerar evento (só gera + valida, não transmite)
python3 scripts/local/eventos_nfe.py --gerar --tipo cancelar \
  --chave <44 digitos> --nprot <protocolo> \
  --justificativa "Cancelamento por erro de digitacao no valor" --json

# Transmitir em homologação (produção exige --producao-confirmada no terminal)
python3 scripts/local/eventos_nfe.py --transmitir --tipo cce \
  --chave <44 digitos> --correcao "Correcao do endereco do destinatario." --json
```

XSDs: 9 oficiais do ZIP do PL 010h enviado por Leonardo (leiauteNFe,
eventos 110001/110300/412140) + 22 de espelho verificado
(`data/schemas/PL_010h_v1.03/MANIFEST.json` diz a origem de cada um).
Eventos: cancelamento 110111 (xJust 15–255, nProt, 24h), CC-e 110110
(xCorrecao 15–1000, máx. 20/NF-e), inutilização via serviço próprio
`NFeInutilizacao`. Produção via MCP exige confirmação explícita
(`FISCAL_ALLOW_TRANSMISSION=1` + `ambiente=producao` +
`--producao-confirmada`); sem ela, é bloqueada.

## Simulação do wizard — 100% sem o A1 real (ver `docs/SIMULACAO.md`)

O A1 é do usuário, colocado seguindo o wizard da Skill. A simulação
prova que, depois do A1, nada quebra:

```bash
python3 scripts/local/simular_wizard.py --modo all
# Resultado em 03/12/2026: 19/19 PASS — APROVADO
```

Ela copia o pacote para `simulacao/staging/`, cria um vault SIMULADO
com certificado de TESTE falso (openssl, CN=SIMULACAO-TESTE, CNPJ
999...), percorre o wizard (vault_setup, layout, gerar XML, validar
XSD oficial, 3 eventos, adaptador de homologação, editor, endpoints),
simula a transmissão com mock (cStat 100 SIMULADO, sem SEFAZ real) e
exercita as 25 tools do MCP via stdio — sem tocar no `vault/` real.
**O único passo que depende do A1 real é assinar/transmitir de verdade.**

## Limitações — ler antes de prometer emissão (auditoria, `docs/AUDIT.md`)

- **Este pacote emite NF-e / NFC-e / NFS-e Nacional.** O MCP orquestra
  e os scripts locais assinam (com o seu A1) e transmitem via
  SEFAZ/SEFIN — pelo emissor localhost (http://127.0.0.1:8765, ver
  `docs/EMISSOR-LOCALHOST.md`) ou por `vault/entrada/`. Homologação
  (tpAmb=2) é o padrão; produção exige confirmação explícita
  (`FISCAL_ALLOW_TRANSMISSION=1` + `ambiente=producao` +
  `--producao-confirmada`). O adaptador v1.3.0, por desenho, só emite
  em homologação.
- **Sem `xmlsec1`, nada é assinado nem transmitido.** `xmlsec1` não
  está instalado: sem ele, o XML sai DRAFT (sem `<Signature>`) e não
  transmite. Com `xmlsec1` + A1 no vault, `sign_nfe.py` assina e
  `send_nfe.py` / `send_nfse.py` transmitem. O pacote não gera
  DANFE/DANFSe. A validação XSD oficial (v1.4.0) já funciona:
  `validate_xsd.py` / tool `validar_xml_xsd`.
- **A3 não é suportado diretamente** pelas libs (só A1); A3 exige
  middleware do token.
- **NFS-e só no Emissor Nacional.** Município com sistema próprio não
  aderido não está coberto; Lucro Presumido/Real seguem a prefeitura.
- **Outros DF-e:** só CT-e, CT-e OS, GTV-e, MDF-e, BP-e, NF3e e NFCom
  têm endpoints verificados; DC-e, NFAg, NFGas e NF-e ABI só têm o
  portal mapeado; NFS-e Via, DeRE e DIR/Duimp não têm endpoint
  verificado (ver `docs/OTHER-DFE.md`).
- **Qualquer agente consegue criar endpoints/integração com este
  MCP?** Em parte: qualquer cliente MCP lista e resolve endpoints e
  recebe o checklist. Mas a integração completa ainda exige
  certificado, assinatura XMLDSig, montagem do XML por PL,
  homologação, tratamento de rejeições, contingência, DANFE e regras
  tributárias (CST, cClassTrib, NBS, IBS/CBS). O MCP entrega o
  endereçamento e orquestra a emissão local — não é só um catálogo.

## Fluxo do empreendedor — do zero à primeira nota

1. **CNPJ ativo + Inscrição Estadual** (NF-e) ou inscrição municipal (NFS-e).
2. **Credenciamento na SEFAZ** da UF (ou no Emissor Nacional, para NFS-e do Simples/MEI).
3. **Certificado digital ICP-Brasil A1** (e-CNPJ). A3 só com middleware.
4. **NFC-e:** cadastrar CSC (código de segurança) e `idCSC` na SEFAZ.
5. **Homologação primeiro (tpAmb=2):** emitir em homologação, conferir o retorno, só depois ir para produção.
6. **Emitir** pelo emissor localhost (http://127.0.0.1:8765), pelos
   scripts locais (`sign_nfe.py` + `send_nfe.py` / `send_nfse.py`) ou
   pela tool MCP — ou, se preferir, pela biblioteca escolhida (PHP
   sped-nfe, TS NFeWizard, Go nfse CLI); o passo a passo das
   bibliotecas está em `docs/IMPLEMENTAR-EMISSOR.md`.
7. **Guardar** XML autorizado + protocolo + DANFE/DANFSe gerado localmente.
8. **Eventos depois:** cancelamento (110111 NF-e / 101101 NFS-e), CC-e (110110), manifestação do destinatário, inutilização (onde existir).
9. **Janeiro/2027:** conferir `docs/JANEIRO-2027.md` e rodar `check_updates` antes de emitir com leiaute novo.

## Outros DF-e (resumo — detalhes em `docs/OTHER-DFE.md`)

CT-e 57, CT-e OS 67, GTV-e 64, MDF-e 58, BP-e 63, NF3e 66 e NFCom 62
com endpoints verificados no portal SVRS (tool `list_other_dfe`).
DC-e 99, NFAg 75, NFGas 76 e NF-e ABI 77: portal conhecido, endpoints
não verificados. NFS-e Via, DeRE e DIR/Duimp: sem endpoint verificado
(DeRE e DIR/Duimp não são webservices SEFAZ).

### Instalar o MCP no seu cliente (exemplo genérico, Claude Desktop / MCP)

```json
{
  "mcpServers": {
    "fiscal-nfe-nfse": {
      "command": "python3",
      "args": ["/home/hatch/workspace/fiscal-nfe-nfse/mcp/server.py"]
    }
  }
}
```

Ajuste o caminho se o pacote estiver noutro lugar. A Skill vai em
`~/workspace/custom-skills/nfe-nfse-emissao/SKILL.md`.

## Vigiar atualizações — monitoramento por hash (P1, 03/12/2026)

`scripts/local/monitorar.py` baixa 29 fontes oficiais (portal NF-e,
SVRS NF-e/CT-e/MDF-e/BP-e/NFCom/NF3e/NFAg/NFGas, SEFIN/ADN, gov.br
NFS-e, cronograma RTC), calcula o SHA-256 do conteúdo estável (texto
visível + links de serviço — sem o ruído de servidor, ex.: o
`<!-- SRVPRO... -->` rotativo do SVRS), compara com
`data/snapshots.json` e registra mudanças em `data/changes.json`
(hash anterior/novo, data, fonte). Fonte que falha não gera mudança
falsa nem apaga o último snapshot válido. Uma nova tentativa após 5s
em 503/429 e 1s de pausa entre fontes evitam o rate-limit do SVRS.

O portal da Fazenda **bloqueia HTTP direto** (a página de schemas fecha a
conexão para clientes que não são navegador — verificado em 03/12/2026).
Por isso o check pode retornar `UNKNOWN` mesmo com o SVRS respondendo
(primeira rodada: 19/29 OK, 0 mudanças de conteúdo, 19 baselines).
Nesse caso, confira a página de schemas no navegador e rode o check de novo.

Para vigiar semanalmente, rode (manualmente ou no seu agendador):

```bash
# Toda segunda-feira, por exemplo (crontab de exemplo — NÃO instalado por este pacote):
# 0 9 * * 1 cd /home/hatch/workspace/fiscal-nfe-nfse && python3 scripts/local/monitorar.py >> docs/UPDATES.log 2>&1
python3 scripts/local/monitorar.py
# ou o caminho antigo (delega para o monitor):
python3 scripts/collect_endpoints.py --check-updates
```

O que o check faz:

- baixa as 29 fontes e calcula o SHA-256 do conteúdo estável de cada uma;
- compara com `data/snapshots.json`; mudança vira entrada em
  `data/changes.json` (até 1000);
- procura PLs (`010i+`, `011a–011k`) e NTs novas na página de schemas;
- compara com o PL local (**010h v1.03, 13/11/2026**);
- retorna `OK`, `WARNING` (há PL/NT/conteúdo novo — atualizar o pacote
  antes de emitir com leiaute novo) ou `UNKNOWN` (alguma fonte
  inacessível — check incompleto, nada confirmado);
- grava `data/snapshots.json`, `data/changes.json`,
  `data/last_check.json` (data, PL visto, fontes, mudanças) e
  `docs/UPDATES.md`.

O MCP avisa do mesmo jeito: tool `check_updates`
(`live: true` roda o monitor; `live: false` lê o último check gravado
+ as últimas mudanças de `data/changes.json`).

## Gate de transmissão (P3)

Nenhuma transmissão real acontece sem `FISCAL_ALLOW_TRANSMISSION=1`
no terminal local (default: desligado), e só para URLs da allowlist —
por padrão só homologação (168 URLs do catálogo + SEFIN/ADN de
produção restrita); produção exige ainda `--producao-confirmada` no
terminal local. Caminhos de arquivo vindos de fora passam por
`safe_rel()` (`scripts/local/_seguranca.py`): absoluto, `..` e
symlink fora do vault são recusados. Ver `docs/VAULT-E-SEGREDOS.md`.

## Janeiro/2027 — resumo (detalhes em `docs/JANEIRO-2027.md`)

- **01/01/2027:** CBS passa a ser cobrada de verdade; PIS/Cofins acabam
  (Lucro Presumido/Real e Regime Normal). IBS segue 0,1% em 2027–2028.
  NFS-e do Simples com IBS/CBS; bens imateriais, condomínios e locações.
- **01/03/2027:** NF-e/NFC-e do Simples na venda de mercadorias com IBS/CBS;
  NFS-e de plataformas digitais, software, streaming e transporte coletivo
  municipal; NF-e ABI e BP-e (metrô/aéreo).
- **02/02/2027:** Imposto Seletivo começa (só alguns produtos).
- **NTs do PL 010h (produção 14/12/2026, exceto 2026.007 em 16/11/2026):**
  2026.005 Simples, 2026.006 Split Payment, 2026.007 NF-e sem IE via SVRS,
  2026.008 valor líquido.
- **CBS 2027: `a_confirmar`** — a fixar pelo Senado até 15/12/2026.
  Não trave valor nenhum até lá.

## Fontes (URLs verbatim em `data/endpoints.json → fontes`)

Portal NF-e (`webservices.aspx`, listas de Manuais e Schemas),
`raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/`,
`dfe-portal.svrs.rs.gov.br/Nfe/Servicos`,
`portal.fazenda.sp.gov.br/servicos/nfe/Paginas/URL-WEBSERVICES.aspx`,
`github.com/nfewizard-org/nfewizard-io`,
`github.com/edusouza/nfse-emissor-go`, portal `gov.br/nfse`,
Swaggers SEFIN/ADN.

## Pendências

- Conteúdo do Pacote 010h v1.03 (schemas XSD em .zip): o navegador
  confirmou existência e link, mas o conteúdo não foi inspecionado.
  Baixar `https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo=`
  e validar os XSDs antes de emitir em produção com leiaute novo.
- Códigos de evento 110300 (NT 2026.006) e 412140 (NT 2026.005): conforme a
  exigência recebida; confirmar no texto oficial de cada NT.
- Comandos CLI do `nfse-emissor-go`: a confirmar no repositório.

## Fronteira de segredos — v1.4.0 (ver docs/VAULT-E-SEGREDOS.md)

A IA / o MCP **NUNCA** leem `vault/`, `.pfx`, senha, token CSC ou XML
assinado. Só os scripts em `scripts/local/` leem o vault, na sua máquina.

```bash
python3 scripts/local/vault_setup.py            # cria vault/ 700 + vault.yaml
python3 scripts/local/sign_nfe.py --entrada exemplo-nfe-001.json
python3 scripts/local/send_nfe.py --xml 1-assinado.xml --entrada exemplo-nfe-001.json --dry-run
python3 scripts/local/gestor.py --json
python3 scripts/local/auditar.py --json
```

MCP v1.5.4 (spec 2025-11-25): 12 tools (só leitura + emissão local) + 7 novas
— `editor_listar_layouts`, `editor_carregar_layout`,
`editor_salvar_layout`, `editor_gerar_xml`, `editor_validar_xml`,
`adaptador_homologacao_status`, `adaptador_homologacao_emitir` + 6 novas
— `validar_xml_xsd`, `evento_gerar_xml`, `evento_cancelar_nfe`,
`evento_cce_nfe`, `evento_inutilizar_nfe`, `evento_codigo_exemplo`.
Argumento com senha/token/pfx é recusado, sem logar o valor.
Sem vault completo, as tools de emissão devolvem `vault incompleto`.
Produção é bloqueada por desenho no adaptador de homologação; nas
tools de evento e nos scripts de envio, exige confirmação explícita
(`FISCAL_ALLOW_TRANSMISSION=1` + `ambiente=producao` +
`--producao-confirmada`).
