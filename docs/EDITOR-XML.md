# Editor XML visual — NF-e (homologação)

`editor/editor.html` — arquivo único, sem dependências externas e sem
rede: nada é enviado para nenhum servidor. Abra no navegador, direto
do disco. Serve nos dois papéis:

- **(a) Como emissor:** gera o XML, valida, exporta a entrada JSON
  para `vault/entrada/` e mostra o comando MCP para emitir em
  homologação com o adaptador.
- **(b) Como implementador de um emissor:** exporta o layout, o XML
  e o esqueleto de código (PHP sped-nfe e TS NFeWizard) em
  `docs/IMPLEMENTAR-EMISSOR.md`, gerado pelo formulador de layout.

## As 4 abas

| Aba | O que mostra |
|---|---|
| **1 · Formulário** | Emitente, destinatário, identificação (ide), itens (det), totais e IBS/CBS, informações complementares (infAdic). Edite e clique em “Aplicar formulário ao XML”. |
| **2 · Árvore XML** | XML colapsável, tag por tag — para navegar e conferir onde cada campo caiu. |
| **3 · Código XML** | XML com destaque de sintaxe simples, para revisar antes de exportar. |
| **4 · Validação XSD** | Como validar contra o XSD oficial do PL 010h (terminal/MCP) + validação estrutural no navegador (tags obrigatórias, chave + DV, cNF, cEAN, estrutura `gIBSCBS`, totais, assinatura) e a origem de cada XSD (oficial do ZIP ou espelho). |

## Como usar

1. Abra `editor/editor.html` no navegador.
2. **Abrir XML NF-e:** escolha um `.xml` (ou clique em “Carregar XML
   de exemplo”). O formulário é preenchido a partir dele.
3. **Abrir layout da empresa (JSON):** escolha o layout em
   `vault/layouts/` — razão social, fantasia e observação padrão vão
   para o formulário. Campos personalizados vão para infAdic.
4. Edite os campos. O ambiente fica travado em **2 (homologação)**.
5. **Validar campos obrigatórios (PL 010h):** confere ide, emit,
   dest, det, total, transp, pag, versão 4.00, tpAmb=2 e presença de
   IBSCBS (obrigatório para jan/2027). Na aba **4 · Validação XSD**,
   a validação estrutural completa (chave + DV, cNF, cEAN, `gIBSCBS`,
   totais, assinatura) e as instruções da validação XSD oficial
   (`validar_xml_xsd` / `validate_xsd.py`).
6. **Exportar XML:** baixa `nota-homologacao.xml`.
   **Exportar entrada JSON:** baixa o JSON para salvar em
   `vault/entrada/` e usar com o adaptador de homologação.
7. **Copiar comando MCP (homologação):** copia a chamada
   `adaptador_homologacao_emitir(...)` para usar no cliente MCP.

## Fronteira de segredos (vale para o editor também)

O editor **não** carrega `vault/`, certificado `.pfx`, senha nem
token CSC — há um aviso na tela. CNPJ/CPF reais só vão para o
formulário se você digitá-los localmente; o editor não envia nada
para rede. O MCP, por sua vez, recusa salvar layout com CNPJ/CPF
real (só placeholder `999...` passa) — o CNPJ real da empresa vai
no layout editado localmente, fora do chat.

## Via MCP (v1.4.0) — as tools do editor

| Tool | O que faz |
|---|---|
| `editor_listar_layouts` | Lista layouts em `vault/layouts/` |
| `editor_carregar_layout` | Carrega um layout (só o nome) |
| `editor_salvar_layout` | Salva um layout (JSON via stdin do script local; sem segredos, sem CNPJ real) |
| `editor_gerar_xml` | Gera o XML DRAFT com o layout + entrada (e já valida contra o XSD oficial) |
| `editor_validar_xml` | Valida um XML em `vault/saida/` contra o XSD oficial do PL 010h (`validate_xsd.py`, lxml) — só o nome do arquivo |
| `validar_xml_xsd` | Validação XSD completa, com origem do XSD (oficial do ZIP ou espelho) |

Todas chamam `scripts/local/editor_layout.py` / `layout_formulator.py`
/ `validate_xsd.py` por subprocesso. O MCP nunca lê `vault/` diretamente.

## Limites honestos

- O editor edita XML, não valida contra o XSD oficial: valide com
  sped-nfe/NFeWizard (`NFE_SchemaValidate` / `sefazStatus`) antes de
  transmitir.
- O XML exportado é **DRAFT não-assinado** até passar por `xmlsec1`,
  sped-nfe ou NFeWizard. DRAFT nunca pode ser transmitido.
- O editor não transmite nota: a transmissão é do adaptador de
  homologação (ou da biblioteca emissora), sempre em tpAmb=2.
