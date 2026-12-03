# Validação XSD oficial — PL 010h v1.03

> **Atualizado em 03/12/2026.** Os XSDs oficiais do PL 010h v1.03 foram
> enviados por Leonardo (`workspace/user/files/PL_010h_v1.03.zip`,
> sha256 `bcbf6b277f79a6983d69016dfe0430f09b8a191997a4706a24938acddc18dc81`,
> 52.038 bytes, 12 entradas: 9 XSDs + 3 diretórios). Cópia preservada em
> `data/schemas/PL_010h_v1.03/PL_010h_v1.03.zip` e árvore original em
> `data/schemas/PL_010h_v1.03/oficial/`.

## O que há em `data/schemas/PL_010h_v1.03/`

**31 arquivos XSD** — 9 oficiais do ZIP + 22 de espelho verificado.
A origem de cada arquivo está em `MANIFEST.json` (campo `origem` por
arquivo, com sha256) e a validação devolve `xsd_origem` em cada resposta.

### Oficiais do ZIP (`oficial_zip_PL_010h`)

| Arquivo | O que é |
|---|---|
| `leiauteNFe_v4.00.xsd` | Leiaute NF-e 4.00 **com o delta PL 010h**: `tpRegimeIBSCBS`, `vUnComLiq`, `vProdLiq`, `gTribSN` (via `DFeTiposBasicos`) |
| `nfe_v4.00.xsd` | Raiz `<NFe>` (inclui o leiaute) |
| `DFeTiposBasicos_v1.00.xsd` | Tipos IBS/CBS (`TTribNFe`, `TCIBS_NFe`, `TIBSCBSMonoTot`, `gTribSN`) |
| `tiposBasico_v4.00.xsd` | Tipos básicos v4.00 |
| `tiposBasico_v1.03.xsd` | Tipos básicos dos eventos v1.03 |
| `xmldsig-core-schema_v1.01.xsd` | Assinatura XMLDSig |
| `e110001_v1.00.xsd` | detEvento do evento **110001** |
| `e110300_v1.00.xsd` | detEvento do evento **110300** (Split Payment, NT 2026.006: `gPgto`, `tpMeioPgto`, `CNPJReceb`, `CNPJBasePSP`) |
| `e412140_v1.00.xsd` | detEvento do evento **412140** (Simples Nacional IBS/CBS, NT 2026.005: `gTribItemSN`, `gTotalSN`, `vRBSN`, `vIBSSN`, `vCBSSN`) |

### Espelho verificado (o ZIP oficial NÃO traz estes)

| Origem | Arquivos |
|---|---|
| `espelho_nfelib` (akretion/nfelib, HTTP 200) | `enviNFe`, `retEnviNFe`, `consSitNFe`, `retConsSitNFe`, `consReciNFe`, `retConsReciNFe`, `consStatServ`, `retConsStatServ`, `inutNFe`, `retInutNFe`, `leiauteInutNFe`, `leiauteConsSitNFe`, `leiauteConsStatServ`, `procNFe`, `procInutNFe` (v4.00) |
| `espelho_guaracai` (transparência pública de schemas SEFAZ, HTTP 200) | `envEvento`, `leiauteEvento`, `leiauteEventoCancNFe`, `retEnvEvento`, `procEventoNFe`, `CCe`, `leiauteCCe` (v1.00) |

**Espelho sped-nfe tentado e falhou:** `raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/schemas/` devolveu **404** para todos os XSDs testados (duas tentativas, 03/12/2026). Não foi usado.

**Não obtidos:** `tiposEvento_v1.00.xsd` (404 no espelho). `leiauteCCe_v1.00.xsd` existe no espelho mas **não carrega isolado no lxml** (simpleType `TCOrgaoIBGE` duplicado) — a validação de CC-e usa `envEvento`/`leiauteEvento`.

## Como validar

```bash
# XML em vault/saida/ ou vault/entrada/ (só o nome, sem caminho)
python3 scripts/local/validate_xsd.py --xml 1-layout.xml --json
python3 scripts/local/validate_xsd.py --xml 1-layout.xml --tipo evento --json
python3 scripts/local/validate_xsd.py --xml 1-layout.xml --dry-run   # só mostra o XSD que seria usado
```

Ou pelo MCP (tool `validar_xml_xsd`, v1.4.0):

```
validar_xml_xsd(arquivo="1-layout.xml")
validar_xml_xsd(arquivo="cancelar-0001.xml", tipo="evento")
```

Ou no editor visual (`editor/editor.html`, aba **4 · Validação XSD**): validação estrutural no navegador + instruções da validação completa.

## Saída (JSON redigido)

```json
{
  "status": "ok",
  "arquivo": "1-layout.xml",
  "valido": false,
  "xsd_usado": "nfe_v4.00.xsd",
  "xsd_status": "ok",
  "xsd_origem": "oficial_zip_PL_010h",
  "modo": "xsd+lxml+estrutural",
  "erros": [{ "linha": 2, "mensagem": "Element ... Missing child element(s). Expected is ( ... Signature )." }],
  "avisos": ["XML nao assinado (DRAFT) — assine ... antes de transmitir."],
  "estrutural": { "raiz": "NFe", "versao": "4.00", "tpAmb": "2", "chave_mascarada": "***0104", "soma_vProd": 100.0, "vNF": 100.0, "itens_com_ibscbs": 1, "assinado": false }
}
```

- `valido` só é `true` quando o XSD **e** a checagem estrutural passam.
- `xsd_origem` diz se o XSD é **oficial do ZIP** ou **espelho**.
- `modo: "estrutural_apenas"` aparece quando o XSD está ausente, com o aviso `"XSD ausente, validação estrutural apenas"`. **Nunca é inventado XSD.**
- Eventos 110001/110300/412140: além do envelope (`envEvento`, espelho), o `detEvento` é validado contra o XSD oficial correspondente (`e110001/e110300/e412140`), devolvido em `det_evento`.
- **Nunca** imprime CNPJ/senha — a chave aparece só mascarada (`***0104`).

## Checagem estrutural (além do XSD)

Quando o XSD existe, a checagem estrutural roda **junto**; quando falta, ela é a única validação:

- tags obrigatórias (`ide`, `emit`, `dest`, `det`, `total`, `transp`, `pag`);
- `infNFe/@versao = 4.00`, `tpAmb` 1 ou 2;
- chave de acesso: 44 dígitos + **DV mod-11**;
- totais: `vNF = soma de vProd`;
- `IBSCBS` presente (aviso jan/2027);
- assinatura presente (aviso DRAFT se ausente);
- eventos: `tpEvento` na lista conhecida; inutilização: campos `infInut` obrigatórios.

## Resultado do XML de exemplo (03/12/2026)

`vault/saida/1-layout.xml` (gerado pelo formulador corrigido para o leiaute oficial):

- **Antes da correção do formulador:** 11 erros contra o XSD (ordem de `ide`/`dest`/`prod`, `IBSCBS` no formato plano antigo, `ICMSTot` incompleto, `obsCont` sem `<xTexto>`, `infCpl` fora de ordem).
- **Depois da correção:** **1 erro apenas** — falta `<Signature>`.
- O XML é DRAFT (não-assinado): **o XSD oficial exige `<Signature>`**, então `valido: false` até assinar. Isso é o comportamento correto, não um defeito do validador. Assine com `xmlsec1`, sped-nfe ou NFeWizard e valide de novo.

## Armadilhas do leiaute oficial (aprendidas validando)

| Erro comum | Correto (PL 010h) |
|---|---|
| `natOp` antes de `cNF` em `ide` | `cUF`, **`cNF` (8 dígitos, dígitos 36–43 da chave)**, `natOp`… |
| `IE` do destinatário antes de `enderDest` | `xNome`, `enderDest`, `indIEDest`, `IE` |
| `xProd` sem `cEAN` | `cProd`, **`cEAN` ("SEM GTIN" sem código de barras)**, `xProd`… e `cEANTrib`, `uTrib`, `qTrib`, `vUnTrib` depois de `vProd` |
| `PISOutr` só com `CST` | `CST`, `vBC`, `pPIS`, `vPIS` (idem `COFINSOutr`: `vBC`, `pCOFINS`, `vCOFINS`) |
| `IBSCBS` plano (`vBC`, `pIBS`, `vIBS`, `pCBS`, `vCBS`) | `CST`, `cClassTrib`, `gIBSCBS` { `vBC`, `gIBSUF` { `pIBSUF`, `vIBSUF` }, `gIBSMun` { `pIBSMun`, `vIBSMun` }, **`vIBS`**, `gCBS` { `pCBS`, `vCBS` } } |
| `ICMSTot` só com `vBC`, `vICMS`, `vProd`, `vNF` | sequência completa: `vBC`, `vICMS`, `vICMSDeson`, `vFCP`, `vBCST`, `vST`, `vFCPST`, `vFCPSTRet`, `vProd`, `vFrete`, `vSeg`, `vDesc`, `vII`, `vIPI`, `vIPIDevol`, `vPIS`, `vCOFINS`, `vOutro`, `vNF` — e `vIBS`/`vCBS` **não** ficam aqui, e sim em `IBSCBSTot` |
| `IBSCBSTot` sem `vCredPres` | `gIBS` { `gIBSUF` { `vDif`, `vDevTrib`, `vIBSUF` }, `gIBSMun` { `vDif`, `vDevTrib`, `vIBSMun` }, `vIBS`, `vCredPres`, `vCredPresCondSus` }, `gCBS` { `vDif`, `vDevTrib`, `vCBS`, `vCredPres`, `vCredPresCondSus` } |
| `obsCont` com texto solto | `obsCont` (com `xCampo`) > `<xTexto>` |
| `infCpl` depois de `obsCont` em `infAdic` | ordem: `infAdFisco`, **`infCpl`**, `obsCont`, `obsFisco`, `procRef` |
| `dhEmi` com microssegundos (`…T18:31:26.331504+00:00`) | `TDateTimeUTC`: `YYYY-MM-DDTHH:MM:SS-03:00`, sem fração de segundo |
| `verProc` com mais de 20 caracteres | máximo 20 |
| `infCpl` com travessão `—` | `TString` só aceita até U+00FF: use `-` |
| `ano` da inutilização com 4 dígitos | `ano` tem 2 dígitos (`26`) e o `Id` tem 41 dígitos |

## Limites honestos

- Os 22 XSDs de espelho são **base v4.00 sem o delta PL 010h** — campos novos das NTs 2026.005–008 podem não ser reconhecidos por eles. Só `leiauteNFe`/`nfe`/`DFeTiposBasicos` e os eventos 110001/110300/412140 são oficiais do ZIP.
- A validação não substitui o teste em homologação na SEFAZ: um XML válido no XSD ainda pode ser rejeitado por regra de negócio (ex.: CST incompatível com o regime).
- `xmlsec1` não está instalado neste ambiente: a assinatura (e, portanto, a transmissão) depende de instalá-lo ou usar sped-nfe/NFeWizard.
