# Implementar um emissor com o layout `empresa-padrao.json`

Gerado por `scripts/local/layout_formulator.py --gerar-esqueleto`.
Layout da empresa: **EMPRESA EXEMPLO LTDA**
(EMPRESA EXEMPLO) — UF SP,
regime: Simples Nacional.
Schemas: PL 010h v1.03 (13/11/2026). Homologação primeiro, sempre (tpAmb=2).

> **Modo emissor localhost (recomendado):** este pacote já é um emissor
> completo — o MCP orquestra e os scripts locais assinam (com o seu A1)
> e transmitem via SEFAZ/SEFIN. O modo mais simples de emitir é pelo
> servidor localhost (`scripts/local/servidor_emissor.py`, porta 8765),
> que serve o editor em http://127.0.0.1:8765 — ver
> [`docs/EMISSOR-LOCALHOST.md`](EMISSOR-LOCALHOST.md). Os esqueletos
> PHP/TS abaixo são uma alternativa, para quem prefere implementar o
> emissor com sped-nfe ou NFeWizard.

## 1. Fluxo

1. `vault_setup.py` → copie `certificado.pfx` para `vault/` → preencha
   `vault.yaml` no editor local (nunca no chat).
2. Crie o layout da empresa copiando `vault/layouts/empresa-padrao.json`
   (ver `vault/layouts/README-LAYOUTS.md`).
3. Crie `vault/entrada/<nota>.json` (número, destinatário, itens).
4. `layout_formulator.py --layout empresa-padrao.json --entrada <nota>.json`
   → gera `vault/saida/<numero>-layout.xml` (DRAFT, não-assinado).
5. Valide o XML contra o XSD do PL_010h com sped-nfe / NFeWizard.
6. Assine (XMLDSig) e transmita em homologação com
   `adapter_homologacao.py --emitir --entrada <nota>.json`
   ou com a tool MCP `adaptador_homologacao_emitir`.
7. Guarde XML autorizado + protocolo; gere o DANFE localmente.

## 2. Campos personalizados do layout (só em infAdic)

| Chave | Rótulo | Onde no XML |
|---|---|---|
| `pedido_interno` | Pedido interno | infAdic |
| `vendedor` | Vendedor | infAdic |
| `contrato` | Contrato | obsCont |

> Campos personalizados NUNCA sobrescrevem tag fiscal obrigatória
> (ide, emit, dest, det, total, transp, pag, IBSCBS). O formulador
> rejeita qualquer tentativa.

## 3. Esqueleto PHP — sped-nfe

```php
<?php
// Esqueleto gerado por layout_formulator.py --gerar-esqueleto
// Emissor NF-e com o layout 'empresa-padrao.json' (empresa) + sped-nfe.
// Esqueleto: complete os dados, valide o XSD do PL_010h
// e rode SEMPRE em homologacao (tpAmb=2) primeiro.
// (O pacote também emite direto, sem este esqueleto: scripts locais
// ou emissor localhost — ver docs/EMISSOR-LOCALHOST.md.)
require 'vendor/autoload.php';
use NFePHP\Common\Certificate;
use NFePHP\NFe\Tools;
use NFePHP\NFe\Make;

// 1. Certificado A1 — lido LOCALMENTE, nunca no chat nem no MCP.
$cert = Certificate::readPfx(file_get_contents('vault/certificado.pfx'), 'SENHA-DO-CERTIFICADO');
$config = json_encode([
    'atualizacao' => date('Y-m-d H:i:s'),
    'tpAmb' => 2, // 2 = homologacao. Producao só depois de validar aqui.
    'razaosocial' => 'EMPRESA EXEMPLO LTDA',
    'siglaUF' => 'SP',
    'cnpj' => 'CNPJ-DA-EMPRESA', // preencher localmente
    'schemes' => 'PL_010h',
    'versao' => '4.00',
]);
$tools = new Tools($config, $cert);
$tools->model('55');
echo $tools->sefazStatus(); // status do servico antes de emitir
// 2. Monte o XML com Make (ou use o XML gerado por layout_formulator.py
//    em vault/saida/<numero>-layout.xml) e valide:
//    $tools->signNFe($xml); $tools->sefazEnviaLote([$xmlAssinado], '1', 1);
// 3. Guarde XML autorizado + protocolo. Eventos: sefazCancela / sefazCCe.

```

## 4. Esqueleto TypeScript — NFeWizard

```ts
// Esqueleto gerado por layout_formulator.py --gerar-esqueleto
// Emissor NF-e com o layout 'empresa-padrao.json' (empresa) + NFeWizard (TypeScript).
// Rode SEMPRE em homologacao (ambiente: 2) primeiro.
import NFeWizard from 'nfewizard-io';
const nfeWizard = new NFeWizard();
await nfeWizard.NFE_LoadEnvironment({
  config: {
    dfe: {
      pathCertificado: 'vault/certificado.pfx', // lido LOCALMENTE
      senhaCertificado: 'SENHA-DO-CERTIFICADO',
      UF: 'SP', CPFCNPJ: 'CNPJ-DA-EMPRESA',
    },
    nfe: { ambiente: 2, versaoDF: '4.00' },
  },
});
await nfeWizard.NFE_ConsultaStatusServico();
// Monte o objeto NFe com os campos do layout 'empresa-padrao.json' e:
//   const { xmlEnviNFe } = await nfeWizard.NFE_GerarXml(nfeObject);
//   await nfeWizard.NFE_SchemaValidate(xmlEnviNFe, 'NFEAutorizacao');
//   await nfeWizard.NFE_Autorizacao(xmlEnviNFe);
// Guarde o XML autorizado + protocolo.

```

## 5. Editor XML visual

O editor é a interface do emissor localhost: quando servido pelo
servidor emissor (`scripts/local/servidor_emissor.py`, porta 8765), ele
abre em http://127.0.0.1:8765 e o fluxo de emissão passa por ele —
exporte a entrada para `vault/entrada/` e emita por ali (ou pelo
adaptador/MCP). Como arquivo local (`editor/editor.html`, sem rede),
ele também funciona sozinho: aba Formulário para editar
emitente/destinatário/itens/totais/IBS-CBS, aba Árvore para navegar o
XML, aba Código para revisar e exportar, e aba Validação XSD
(estrutural no navegador + instruções da validação oficial via
`validar_xml_xsd`). O editor não carrega vault, .pfx ou senha.

## 6. Limites honestos

- O XML gerado segue o leiaute oficial do PL 010h (cNF, cEAN, gIBSCBS,
  ICMSTot completo) e já é validado contra o XSD pelo formulador; a
  chave de acesso é estrutural — a chave real, com cDV correto, é
  gerada pela biblioteca emissora. O XML sai DRAFT (sem <Signature>),
  que o XSD exige — assine antes de transmitir.
- Homologação não tem valor fiscal. Produção é bloqueada neste adaptador
  (por desenho); nos scripts de envio e nas tools de evento, produção
  exige confirmação explícita (`FISCAL_ALLOW_TRANSMISSION=1` +
  `ambiente=producao` + `--producao-confirmada`).
- IBS/CBS: alíquotas de teste 2026 (0,1% + 0,9%); CBS 2027 a confirmar.
