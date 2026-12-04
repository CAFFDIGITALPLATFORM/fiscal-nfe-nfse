# Company layouts — how to create yours

Layouts live in `vault/layouts/` and define **how your company wants its notes**: legal name, trade name, address, custom fields, default note, tax regime and IBS/CBS parameters. The formulator (`scripts/local/layout_formulator.py`) uses the layout to build the NF-e 4.00 XML (PL 010h) in the right place.

## Create your company layout

```bash
cp vault/layouts/empresa-padrao.json vault/layouts/minha-empresa.json
# Edit minha-empresa.json IN THE LOCAL EDITOR (never in chat):
#   - empresa.razao_social, nome_fantasia, cnpj, ie, endereco
#   - regime_tributario (default CRT / CSOSN)
#   - observacao_padrao (goes to infAdic/infCpl)
#   - campos_personalizados (below)
```

## Custom fields — rules

A custom field has:

| Field | What it is |
|---|---|
| `chave` | Identifier, e.g.: `pedido_interno` (letters, numbers, `_`) |
| `rotulo` | Text that appears on the note, e.g.: `Pedido interno` |
| `valor_exemplo` | Example value; the note entry may override it |
| `onde_no_xml` | **Only** `infAdic`, `infCpl`, `obsCont`, `obsFisco` or `xPed` |

**Forbidden:** a custom field can NEVER override a required fiscal tag (`ide`, `emit`, `dest`, `det`, `total`, `transp`, `pag`, `IBSCBS`, `CNPJ`, `CFOP`, `vProd`, `vNF` and others). The formulator **rejects** the layout if you try — that is the schema protection.

**Also forbidden:** password, CSC token, `.pfx`, private key or any secret in the layout. Secrets go in `vault.yaml`, read only by the local scripts. The MCP refuses a layout with a secret.

## CNPJ/CPF in the layout

The template carries `99999999000191` (placeholder). When filling in the company's real CNPJ, do it **in the local editor** (`editor/editor.html`) or directly in the file in `vault/layouts/` — never via chat or an MCP tool: the MCP refuses to save a layout with a real CNPJ/CPF.

## Using the layout

```bash
# Generate the note XML (DRAFT) with the layout:
python3 scripts/local/layout_formulator.py --layout minha-empresa.json \
    --entrada exemplo-nfe-layout-001.json

# Validate and transmit in homologation (tpAmb=2, production blocked):
python3 scripts/local/adapter_homologacao.py --emitir \
    --entrada exemplo-nfe-layout-001.json --layout minha-empresa.json

# Via MCP (tools novas v1.3.0): editor_listar_layouts,
# editor_carregar_layout, editor_gerar_xml, adaptador_homologacao_emitir.
```

## Note on logo and colors

Logo and colors belong to the DANFE (the PDF the customer sees), not to the NF-e XML: the XML carries no image. In the layout, only inform the local logo path (`danfe.logo_caminho_local`); DANFE generation uses that file locally.
