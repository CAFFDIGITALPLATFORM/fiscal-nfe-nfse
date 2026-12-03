# Eventos NF-e — cancelamento, CC-e e inutilização

> **MCP v1.4.0 (03/12/2026).** Script local: `scripts/local/eventos_nfe.py`.
> Validação XSD oficial do PL 010h antes de transmitir (ver
> `docs/VALIDACAO-XSD.md`). Homologação por padrão; produção bloqueada
> via MCP (ver "Produção" abaixo).

## Os três eventos

| Evento | tpEvento | Serviço | XML | Prazo / limite |
|---|---|---|---|---|
| Cancelamento | **110111** | `NFeRecepcaoEvento` | `envEvento` v1.00 | **24h** após a autorização; `xJust` 15–255 caracteres; `nProt` obrigatório |
| Carta de Correção (CC-e) | **110110** | `NFeRecepcaoEvento` | `envEvento` v1.00 | `xCorrecao` 15–1000 caracteres; **máx. 20 CC-e por NF-e**; não corrige base, alíquota, quantidade, valor ou destinatário |
| Inutilização | — | `NFeInutilizacao` (serviço próprio) | `inutNFe` v4.00 | **NÃO é evento**: `nSerie`, `nIni`, `nFin`, `xJust` 15–255, `ano` (2 dígitos) |

Outros eventos conhecidos (ver `data/endpoints.json → nfe.eventos`):
manifestação do destinatário 210200/210210/210220/210240, EPEC 110140,
Split Payment 110300 (NT 2026.006, XSD oficial `e110300_v1.00.xsd` no
ZIP) e Simples IBS/CBS 412140 (NT 2026.005, XSD oficial
`e412140_v1.00.xsd`). Este script implementa cancelar, CC-e e
inutilizar; 110300/412140 têm XSD oficial, mas ainda não têm
transmissão implementada aqui.

## Regras que o script impõe (antes de transmitir)

1. **Valida o XML contra o XSD** (`envEvento_v1.00.xsd` de espelho para
   o envelope; `inutNFe_v4.00.xsd` de espelho para inutilização;
   `detEvento` de 110001/110300/412140 contra o XSD oficial do ZIP).
   XML inválido **não transmite** — exceto o erro de `<Signature>`
   ausente na geração (DRAFT), que é esperado antes de assinar.
2. **Assina com `xmlsec1` se instalado.** Sem ele, o XML sai DRAFT e
   **não transmite** (erro honesto, sem transmissão).
3. **Homologação por padrão** (tpAmb=2). Produção só no terminal local
   com vault em produção **e** a flag `--producao-confirmada`.
4. **Cancelamento:** `xJust` 15–255, `nProt` obrigatório. Prazo de 24h
   é da SEFAZ — o script não verifica a data de autorização; confira
   antes de cancelar (após o prazo, a SEFAZ rejeita).
5. **CC-e:** `xCorrecao` 15–1000, até 20 por NF-e (o script não conta
   as CC-e já registradas — confira com `NFeConsultaProtocolo`).
   `xCondUso` é o texto fixo do leiaute. Não corrige base de cálculo,
   alíquota, diferença de preço, quantidade, valor da operação,
   dados cadastrais que mudem remetente/destinatário, nem data de
   emissão/saída.
6. **Inutilização:** `nIni ≤ nFim`; `ano` com 2 dígitos (`26`); o `Id`
   do `infInut` tem 41 dígitos (`ID` + cUF 2 + ano 2 + CNPJ 14 + mod 2
   + série 3 + nIni 9 + nFim 9). É o serviço `NFeInutilizacao`, não
   um evento — não usa `envEvento`.

## Uso local (terminal)

```bash
# Só gerar + validar XSD, sem transmitir (papel implementador)
python3 scripts/local/eventos_nfe.py --gerar --tipo cancelar \
  --chave <44 digitos> --nprot <protocolo> \
  --justificativa "Cancelamento por erro de digitacao no valor" --json

python3 scripts/local/eventos_nfe.py --gerar --tipo cce \
  --chave <44 digitos> \
  --correcao "Correcao do endereco do destinatario, sem alterar valores fiscais." --json

python3 scripts/local/eventos_nfe.py --gerar --tipo inutilizar \
  --serie 1 --n-ini 10 --n-fim 12 --ano 2026 \
  --justificativa "Numeracao nao utilizada em homologacao, sem valor fiscal" --json

# Gerar + validar + assinar + transmitir em HOMOLOGACAO
python3 scripts/local/eventos_nfe.py --transmitir --tipo cancelar \
  --chave <44 digitos> --nprot <protocolo> \
  --justificativa "Cancelamento por erro de digitacao no valor" --json

# Producao: SOMENTE no terminal local, com vault.yaml em producao
python3 scripts/local/eventos_nfe.py --transmitir --tipo cancelar \
  --chave <44 digitos> --nprot <protocolo> \
  --justificativa "..." --producao-confirmada --json
```

Sem vault completo, o script devolve `vault incompleto` (e nada transmite).
Sem `xmlsec1`, devolve `XML nao assinado (DRAFT)` (e nada transmite).

## Uso pelo MCP (v1.4.0)

| Tool | Papel | Transmite? |
|---|---|---|
| `evento_gerar_xml` | implementador: gera + valida XSD | **Não** |
| `evento_cancelar_nfe` | emissor: gera, valida, assina, transmite | Sim, homologação |
| `evento_cce_nfe` | emissor: gera, valida, assina, transmite | Sim, homologação |
| `evento_inutilizar_nfe` | emissor: gera, valida, assina, transmite | Sim, homologação |
| `evento_codigo_exemplo` | esqueleto sped-nfe (PHP) ou NFeWizard (TS) | Não (só texto) |

```
evento_gerar_xml(tipo="cancelar", chave="...", nProt="...", justificativa="...")
evento_gerar_xml(tipo="cce", chave="...", correcao="...")
evento_gerar_xml(tipo="inutilizar", serie="1", n_ini="10", n_fim="12", ano="2026", justificativa="...")
evento_cancelar_nfe(chave="...", nProt="...", justificativa="...")
evento_cce_nfe(chave="...", correcao="...")
evento_inutilizar_nfe(serie="1", n_ini="10", n_fim="12", ano="2026", justificativa="...")
evento_codigo_exemplo(tipo="cancelar", linguagem="php")   # ou "ts"
```

**Produção via MCP é bloqueada por desenho:** o MCP nunca passa
`--producao-confirmada`; se o vault estiver em produção, a transmissão
é recusada com erro. Para produzir, use o terminal local com a flag.

## Saída

XML em `vault/saida/eventos/<tipo>-<ultimos-4-da-chave>.xml` (ou
`inutilizar-<serie>-<nIni>-<nFim>.xml`) + `.json` redigido com
protocolo/`cStat` quando houver transmissão. **Nunca** imprime
CNPJ/senha — a chave aparece só mascarada (`***0104`).

## Esqueletos de código (sped-nfe / NFeWizard)

A tool `evento_codigo_exemplo` devolve esqueletos prontos:

- **Cancelamento (PHP):** `$tools->sefazCancela($chNFe, $nProt, $xJust)`
- **CC-e (PHP):** `$tools->sefazCCe($chNFe, $xCorrecao)`
- **Inutilização (PHP):** `$tools->sefazInutiliza($serie, $nIni, $nFim, $xJust, $ano)`
- **TypeScript (NFeWizard):** `NFE_RecepcaoEvento({ chNFe, tpEvento, ... })`
  para cancelar/CC-e. Inutilização não é exposta pelo NFeWizard até a
  2.0.0 — use o serviço `NFeInutilizacao` via SOAP ou sped-nfe.

Confira `cStat=135` (evento registrado) ou `cStat=102` (inutilização
homologada) no retorno.

## Limites honestos

- O script **não conta** as CC-e já registradas de uma NF-e (máx. 20) nem
  verifica o prazo de 24h do cancelamento — confira com
  `NFeConsultaProtocolo` antes.
- `dhEvento` é gerado no fuso `-03:00`, sem microssegundos (o XSD exige
  esse formato).
- `xmlsec1` não está instalado neste ambiente: sem ele, nada é assinado
  nem transmitido. Instale `xmlsec1` ou use sped-nfe/NFeWizard para
  assinar.
- Os XSDs de envelope (`envEvento`, `inutNFe`) são de **espelho
  verificado**, não do ZIP oficial (o ZIP só traz `leiauteNFe` e os
  eventos 110001/110300/412140). Ver `docs/VALIDACAO-XSD.md`.
