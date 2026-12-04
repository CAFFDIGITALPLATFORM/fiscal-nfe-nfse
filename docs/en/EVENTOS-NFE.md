# NF-e events — cancellation, CC-e and inutilization

> **MCP v1.4.0 (03/12/2026).** Local script: `scripts/local/eventos_nfe.py`.
> Official PL 010h XSD validation before transmitting (see
> `docs/VALIDACAO-XSD.md`). Homologation by default; production blocked
> via MCP (see "Production" below).

## The three events

| Event | tpEvento | Service | XML | Deadline / limit |
|---|---|---|---|---|
| Cancellation | **110111** | `NFeRecepcaoEvento` | `envEvento` v1.00 | **24h** after authorization; `xJust` 15–255 characters; `nProt` mandatory |
| Correction Letter (CC-e) | **110110** | `NFeRecepcaoEvento` | `envEvento` v1.00 | `xCorrecao` 15–1000 characters; **max. 20 CC-e per NF-e**; does not correct tax base, rate, quantity, amount or recipient |
| Inutilization | — | `NFeInutilizacao` (its own service) | `inutNFe` v4.00 | **NOT an event**: `nSerie`, `nIni`, `nFin`, `xJust` 15–255, `ano` (2 digits) |

Other known events (see `data/endpoints.json → nfe.eventos`):
recipient manifestation 210200/210210/210220/210240, EPEC 110140,
Split Payment 110300 (NT 2026.006, official XSD `e110300_v1.00.xsd` in
the ZIP) and Simples IBS/CBS 412140 (NT 2026.005, official XSD
`e412140_v1.00.xsd`). This script implements cancel, CC-e and
inutilize; 110300/412140 have an official XSD, but no transmission
implemented here yet.

## Rules the script enforces (before transmitting)

1. **Validates the XML against the XSD** (`envEvento_v1.00.xsd` from a mirror for
   the envelope; `inutNFe_v4.00.xsd` from a mirror for inutilization;
   `detEvento` of 110001/110300/412140 against the official XSD from the ZIP).
   Invalid XML **does not transmit** — except for the missing `<Signature>`
   error at generation (DRAFT), which is expected before signing.
2. **Signs with `xmlsec1` if installed.** Without it, the XML comes out as DRAFT and
   **does not transmit** (honest error, no transmission).
3. **Homologation by default** (tpAmb=2). Production only in the local terminal
   with a production vault **and** the `--producao-confirmada` flag.
4. **Cancellation:** `xJust` 15–255, `nProt` mandatory. The 24h deadline
   belongs to SEFAZ — the script does not check the authorization date; check
   before cancelling (after the deadline, SEFAZ rejects).
5. **CC-e:** `xCorrecao` 15–1000, up to 20 per NF-e (the script does not count
   the CC-e already registered — check with `NFeConsultaProtocolo`).
   `xCondUso` is the fixed text from the layout. It does not correct tax base,
   rate, price difference, quantity, transaction amount,
   registration data that would change sender/recipient, nor issue/exit date.
6. **Inutilization:** `nIni ≤ nFim`; `ano` with 2 digits (`26`); the `Id`
   of `infInut` has 41 digits (`ID` + cUF 2 + ano 2 + CNPJ 14 + mod 2
   + serie 3 + nIni 9 + nFim 9). It is the `NFeInutilizacao` service, not
   an event — it does not use `envEvento`.

## Local use (terminal)

```bash
# Only generate + validate XSD, without transmitting (implementer role)
python3 scripts/local/eventos_nfe.py --gerar --tipo cancelar \
  --chave <44 digitos> --nprot <protocolo> \
  --justificativa "Cancelamento por erro de digitacao no valor" --json

python3 scripts/local/eventos_nfe.py --gerar --tipo cce \
  --chave <44 digitos> \
  --correcao "Correcao do endereco do destinatario, sem alterar valores fiscais." --json

python3 scripts/local/eventos_nfe.py --gerar --tipo inutilizar \
  --serie 1 --n-ini 10 --n-fim 12 --ano 2026 \
  --justificativa "Numeracao nao utilizada em homologacao, sem valor fiscal" --json

# Generate + validate + sign + transmit in HOMOLOGATION
python3 scripts/local/eventos_nfe.py --transmitir --tipo cancelar \
  --chave <44 digitos> --nprot <protocolo> \
  --justificativa "Cancelamento por erro de digitacao no valor" --json

# Production: ONLY in the local terminal, with vault.yaml in production
python3 scripts/local/eventos_nfe.py --transmitir --tipo cancelar \
  --chave <44 digitos> --nprot <protocolo> \
  --justificativa "..." --producao-confirmada --json
```

Without a complete vault, the script returns `vault incompleto` (and transmits nothing).
Without `xmlsec1`, it returns `XML nao assinado (DRAFT)` (and transmits nothing).

## Use via MCP (v1.4.0)

| Tool | Role | Transmits? |
|---|---|---|
| `evento_gerar_xml` | implementer: generates + validates XSD | **No** |
| `evento_cancelar_nfe` | issuer: generates, validates, signs, transmits | Yes, homologation |
| `evento_cce_nfe` | issuer: generates, validates, signs, transmits | Yes, homologation |
| `evento_inutilizar_nfe` | issuer: generates, validates, signs, transmits | Yes, homologation |
| `evento_codigo_exemplo` | sped-nfe (PHP) or NFeWizard (TS) skeleton | No (text only) |

```
evento_gerar_xml(tipo="cancelar", chave="...", nProt="...", justificativa="...")
evento_gerar_xml(tipo="cce", chave="...", correcao="...")
evento_gerar_xml(tipo="inutilizar", serie="1", n_ini="10", n_fim="12", ano="2026", justificativa="...")
evento_cancelar_nfe(chave="...", nProt="...", justificativa="...")
evento_cce_nfe(chave="...", correcao="...")
evento_inutilizar_nfe(serie="1", n_ini="10", n_fim="12", ano="2026", justificativa="...")
evento_codigo_exemplo(tipo="cancelar", linguagem="php")   # or "ts"
```

**Production via MCP is blocked by design:** the MCP never passes
`--producao-confirmada`; if the vault is in production, transmission
is refused with an error. To produce, use the local terminal with the flag.

## Output

XML in `vault/saida/eventos/<tipo>-<ultimos-4-da-chave>.xml` (or
`inutilizar-<serie>-<nIni>-<nFim>.xml`) + redacted `.json` with
protocol/`cStat` when there was a transmission. **Never** prints
CNPJ/password — the key appears only masked (`***0104`).

## Code skeletons (sped-nfe / NFeWizard)

The `evento_codigo_exemplo` tool returns ready-made skeletons:

- **Cancellation (PHP):** `$tools->sefazCancela($chNFe, $nProt, $xJust)`
- **CC-e (PHP):** `$tools->sefazCCe($chNFe, $xCorrecao)`
- **Inutilization (PHP):** `$tools->sefazInutiliza($serie, $nIni, $nFim, $xJust, $ano)`
- **TypeScript (NFeWizard):** `NFE_RecepcaoEvento({ chNFe, tpEvento, ... })`
  for cancel/CC-e. Inutilization is not exposed by NFeWizard until
  2.0.0 — use the `NFeInutilizacao` service via SOAP or sped-nfe.

Check `cStat=135` (event registered) or `cStat=102` (inutilization
approved) in the response.

## Honest limits

- The script **does not count** the CC-e already registered for an NF-e (max. 20) nor
  check the 24h cancellation deadline — check with
  `NFeConsultaProtocolo` first.
- `dhEvento` is generated in the `-03:00` timezone, without microseconds (the XSD requires
  this format).
- `xmlsec1` is not installed in this environment: without it, nothing is signed
  or transmitted. Install `xmlsec1` or use sped-nfe/NFeWizard to
  sign.
- The envelope XSDs (`envEvento`, `inutNFe`) are from a **verified
  mirror**, not the official ZIP (the ZIP only includes `leiauteNFe` and
  events 110001/110300/412140). See `docs/VALIDACAO-XSD.md`.
