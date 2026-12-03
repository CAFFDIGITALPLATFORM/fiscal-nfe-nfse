# Layouts da empresa — como criar o seu

Os layouts ficam em `vault/layouts/` e definem **como a sua empresa
quer as notas**: razão social, fantasia, endereço, campos
personalizados, observação padrão, regime tributário e parâmetros
IBS/CBS. O formulador (`scripts/local/layout_formulator.py`) usa o
layout para montar o XML NF-e 4.00 (PL 010h) no lugar certo.

## Criar o layout da sua empresa

```bash
cp vault/layouts/empresa-padrao.json vault/layouts/minha-empresa.json
# Edite minha-empresa.json NO EDITOR LOCAL (nunca no chat):
#   - empresa.razao_social, nome_fantasia, cnpj, ie, endereco
#   - regime_tributario (CRT / CSOSN padrão)
#   - observacao_padrao (vai para infAdic/infCpl)
#   - campos_personalizados (abaixo)
```

## Campos personalizados — regras

Um campo personalizado tem:

| Campo | O que é |
|---|---|
| `chave` | Identificador, ex.: `pedido_interno` (letras, números, `_`) |
| `rotulo` | Texto que aparece na nota, ex.: `Pedido interno` |
| `valor_exemplo` | Valor de exemplo; a entrada da nota pode sobrescrevê-lo |
| `onde_no_xml` | **Só** `infAdic`, `infCpl`, `obsCont`, `obsFisco` ou `xPed` |

**Proibido:** campo personalizado NUNCA pode sobrescrever tag fiscal
obrigatória (`ide`, `emit`, `dest`, `det`, `total`, `transp`, `pag`,
`IBSCBS`, `CNPJ`, `CFOP`, `vProd`, `vNF` e demais). O formulador
**rejeita** o layout se você tentar — é a proteção do schema.

**Proibido também:** senha, token CSC, `.pfx`, chave privada ou
qualquer segredo no layout. Segredos vão em `vault.yaml`, lido só
pelos scripts locais. O MCP recusa layout com segredo.

## CNPJ/CPF no layout

O template traz `99999999000191` (placeholder). Ao preencher o CNPJ
real da empresa, faça isso **no editor local** (`editor/editor.html`)
ou direto no arquivo em `vault/layouts/` — nunca pelo chat nem por
uma tool do MCP: o MCP recusa salvar layout com CNPJ/CPF real.

## Usar o layout

```bash
# Gerar o XML (DRAFT) da nota com o layout:
python3 scripts/local/layout_formulator.py --layout minha-empresa.json \
    --entrada exemplo-nfe-layout-001.json

# Validar e transmitir em homologação (tpAmb=2, produção bloqueada):
python3 scripts/local/adapter_homologacao.py --emitir \
    --entrada exemplo-nfe-layout-001.json --layout minha-empresa.json

# Via MCP (tools novas v1.3.0): editor_listar_layouts,
# editor_carregar_layout, editor_gerar_xml, adaptador_homologacao_emitir.
```

## Observação sobre logo e cores

Logo e cores são do DANFE (o PDF que o cliente vê), não do XML da
NF-e: o XML não carrega imagem. No layout, informe só o caminho
local do logo (`danfe.logo_caminho_local`); a geração do DANFE usa
esse arquivo localmente.
