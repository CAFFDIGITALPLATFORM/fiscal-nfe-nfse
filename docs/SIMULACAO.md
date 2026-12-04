# Simulação do wizard — ponta a ponta, sem A1 real

> O pacote é **100% simulável sem o certificado A1 real**. O A1 é do
> usuário, colocado seguindo o wizard da Skill. A simulação prova que,
> depois do A1, nada quebra: o único passo que depende do A1 real é
> assinar/transmitir de verdade na SEFAZ/SEFIN.
>
> O wizard simulado é o do **emissor completo**: o MCP orquestra e os
> scripts locais geram o XML, assinam e transmitem — na simulação, com
> mock no lugar da SEFAZ/SEFIN real e com certificado de teste.

## Como rodar

```bash
python3 scripts/local/simular_wizard.py --modo all
# --modo local : só o wizard nos scripts locais
# --modo mcp   : só as 25 tools do MCP via stdio
# --modo all   : ambos (padrão)
```

Saída: resumo humano no stdout + `simulacao/resultado.json`
(redigido — a senha de teste aparece só como `senha_teste: ***`).

## O que a simulação faz

1. Copia o pacote para `simulacao/staging/` (exclui `vault/` real) e
   cria lá um **vault SIMULADO** (700) com certificado de TESTE
   claramente falso — gerado com openssl, `CN=SIMULACAO-TESTE`,
   CNPJ `99999999000191`, senha de teste aleatória por rodada.
   Nunca um `.pfx` real, nunca senha real.
2. Percorre o wizard passo a passo **dentro do staging**:
   `vault_setup` (openssl verifica o cert. de teste), layout
   empresa-padrao, gerar XML com o layout, validar contra o XSD
   oficial do PL_010h, gerar os 3 eventos (cancelar/CC-e/inutilizar),
   adaptador de homologação (status + dry-run), `send_nfe` dry-run,
   editor visual, endpoints SP homologação + SEFIN.
3. Simula assinatura/transmissão com **MOCK** (resposta SEFAZ
   simulada, `cStat 100 SIMULADO`) — sem chamar a SEFAZ real e sem
   exigir `xmlsec1`; se `xmlsec1` existir, ele assina o XML de teste
   de verdade, senão registra `assinatura simulada`.
4. No modo MCP, exercita as **25 tools via stdio** dentro do staging
   (`initialize` 2025-11-25, `tools/list`, `tools/call` em cada tool,
   `resources/read`, `prompts/get`) e verifica que nenhuma quebra.
   Erro esperado e honesto (`vault incompleto` / DRAFT) conta como
   PASS; crash/timeout conta como FAIL. Também testa que um argumento
   `senha` é recusado (-32602) sem logar o valor.
5. Compara um snapshot do `vault/` real antes/depois e reprova se
   qualquer arquivo real mudou.

## O que a simulação NÃO prova

- Assinatura com o **A1 real** do usuário (só o A1 real + `xmlsec1`/
  sped-nfe/NFeWizard provam isso).
- Resposta **real** da SEFAZ/SEFIN (o `cStat 100` da simulação é mock).
- DANFE/DANFSe gerado a partir do XML autorizado.
- Regras tributárias do caso concreto (CST, cClassTrib, NBS, IBS/CBS
  de janeiro/2027) — ver `docs/JANEIRO-2027.md` e conferir com o contador.

## Resultado da primeira rodada — 03/12/2026, 19/19 PASS, APROVADO

| Passo | O que foi testado | Resultado |
|---|---|---|
| 00-staging | Copiar pacote p/ staging + vault simulado (cert. de teste) | PASS |
| 01-vault-setup | `vault_setup` verifica o cert. de teste com openssl | PASS |
| 02-layout | Listar/carregar layout empresa-padrao | PASS |
| 03-gerar-xml | Gerar XML NF-e com o layout (DRAFT, vNF 100.0) | PASS |
| 04-validar-xsd | Validar XML contra XSD oficial PL_010h | PASS — só falta `<Signature>` |
| 05-sign-nfe | `sign_nfe` gera XML válido (só falta Signature) | PASS |
| 06-eventos | Gerar os 3 eventos + validar XSD | PASS |
| 07-adaptador | Adaptador homologação: status + dry-run | PASS — tpAmb=2, endpoint SP homologação |
| 08-mock-transmissao | Assinatura/transmissão SIMULADA (mock cStat 100) | PASS — assinatura simulada (xmlsec1 ausente) |
| 09-send-dry-run | `send_nfe` dry-run resolve endpoint sem transmitir | PASS |
| 10-editor | Editor visual: 4 abas, arquivo local sem rede | PASS |
| 11-endpoints | Endpoints SP homologação + SEFIN resolvidos | PASS |
| MCP-00-handshake | `initialize` negocia 2025-11-25 | PASS |
| MCP-01-tools-list | `tools/list` = 25 tools | PASS |
| MCP-02-resources-prompts | 3 resources (inclui `fiscal://doacao`) + prompt `emitir_checklist` | PASS |
| MCP-03-tools-call | `tools/call` nas 25 tools sem crash | PASS — 25/25 |
| MCP-04-segredo-recusado | Argumento `senha` recusado (-32602), valor não logado | PASS |
| MCP-05-resource-prompt | `resources/read` + `prompts/get` | PASS |
| 99-vault-real-intacto | `vault/` real intacto (snapshot antes/depois) | PASS |

## Bugs que a simulação encontrou e que foram corrigidos no pacote

1. **`sign_nfe.py` gerava XML inválido contra o XSD oficial** (o caminho
   do `emitir_nfe_local`): faltavam `cNF`, `cEAN`, `imposto`, `transp`,
   `pag`, `ICMSTot` completo; `IBSCBS` estava no lugar errado e o
   `dhEmi` tinha microssegundos. Depois do A1 + `xmlsec1`, esse XML
   seria assinado e **rejeitado pela SEFAZ**. Corrigido: `sign_nfe.py`
   agora delega para `layout_formulator.build_xml` (o mesmo código do
   editor/adaptador) — o XML gerado só falha pela `<Signature>` (DRAFT).
2. **`layout_formulator.py` omitia `<NCM>` quando o item não tinha NCM**,
   e o XSD oficial exige NCM antes do CFOP. Corrigido: sem NCM
   informado, usa `99999999`.
3. **`validate_xsd.py --dry-run` dizia que o ZIP oficial não tinha sido
   obtido** (mensagem desatualizada da v1.3). Corrigido: agora informa
   os XSDs do PL_010h presentes (9 oficiais + 22 de espelho).

Bugs da própria simulação (não do pacote), também corrigidos:
`notifications/initialized` não tem resposta (a simulação travava
esperando uma), limpeza do staging com XSDs só-leitura (444) e a chave
`NfeAutorizacao` (não `NFeAutorizacao`) no `endpoints.json`.

## O que continua dependendo do A1 real do usuário

Só duas coisas, e só elas:

1. **Assinar o XML** com XMLDSig (`xmlsec1`, sped-nfe ou NFeWizard,
   com o `.pfx` + senha no `vault/` local).
2. **Transmitir de verdade** na SEFAZ (NF-e/NFC-e) ou SEFIN (NFS-e),
   em homologação primeiro, depois em produção.

Todo o resto — endpoints, layout, XSD, eventos, homologação, wizard,
MCP — já foi exercitado pela simulação e passa sem o A1.
