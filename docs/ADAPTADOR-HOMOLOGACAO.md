# Adaptador de homologação — NF-e SOMENTE em homologação (tpAmb=2)

`scripts/local/adapter_homologacao.py` — o adaptador que o emissor
usa para testar antes de qualquer nota valer. **Produção é bloqueada
neste adaptador**: se `vault.yaml`, a entrada ou qualquer argumento
pedir produção (tpAmb=1 / ambiente=producao), ele RECUSA com
`producao bloqueada neste adaptador` e não transmite nada.

## O que ele faz

1. Valida o bloqueio de produção + vault completo + entrada + layout.
2. Resolve o endpoint de **homologação** via `data/endpoints.json`
   (UF → autorizador → homologação, ex.: SP →
   `https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeautorizacao4.asmx`).
3. Gera o XML com o layout da empresa (`layout_formulator.py`).
4. Assina com `xmlsec1`, se instalado. Sem ele, para em DRAFT —
   DRAFT nunca é transmitido (honesto, não finge que assinou).
5. Transmite **somente em homologação** via `send_nfe.py` (SOAP + mTLS,
   certificado lido só pelo script local).
6. Grava `vault/saida/homologacao-<numero>.json` com só status, chave
   mascarada, protocolo e `ambiente=homologacao`.

## Uso (terminal, na máquina do usuário)

```bash
# Prontidão: vault, endpoint de homologação, xmlsec1, layouts
python3 scripts/local/adapter_homologacao.py --status --json

# Só valida (não grava XML nem transmite)
python3 scripts/local/adapter_homologacao.py --dry-run \
    --entrada exemplo-nfe-layout-001.json --json

# Emitir em homologação com o layout da empresa
python3 scripts/local/adapter_homologacao.py --emitir \
    --entrada exemplo-nfe-layout-001.json \
    --layout empresa-padrao.json --json
```

Sem vault completo, todos os modos devolvem `vault incompleto`
(listando o que falta, sem mostrar valores).

## Via MCP (v1.3.0)

| Tool | O que faz |
|---|---|
| `adaptador_homologacao_status` | Prontidão do adaptador (só leitura) |
| `adaptador_homologacao_emitir` | Emite em homologação. Só `uf`, `arquivo_entrada`, `layout`. `ambiente=producao` é recusado. |

O MCP chama o adaptador por subprocesso, sem passar segredo. A IA
nunca vê senha, `.pfx`, token CSC ou o XML assinado.

## O que é homologação (e o que não é)

- Nota em homologação **não tem valor fiscal** — serve para testar
  leiaute, assinatura, endpoint e retorno da SEFAZ.
- Homologação usa o mesmo leiaute (PL 010h v1.03) e as mesmas regras
  de validação da produção — é o teste real, sem consequência fiscal.
- Produção exige o fluxo de produção com o contador/biblioteca, fora
  deste adaptador. Nunca “force” produção editando o adaptador: o
  bloqueio existe para que um erro de argumento não crie nota fiscal
  real por acidente.

## Limites honestos

- O XML gerado pelo formulador é **estrutural**: valide contra o XSD
  do PL 010h com sped-nfe/NFeWizard antes de transmitir.
- A chave de acesso do XML gerado é estrutural (hash) — a chave real,
  com cDV correto, é gerada pela biblioteca emissora.
- Sem `xmlsec1`, o adaptador não transmite: assine com sped-nfe ou
  NFeWizard e transmita com `send_nfe.py`.
- A transmissão real nunca foi executada neste pacote sem vault
  completo do usuário — o primeiro teste real é em homologação,
  com o certificado do emitente.
