# Endpoints NF-e / NFC-e / NFS-e Nacional

Gerado em: 2026-12-03 | Pacote fiscal-nfe-nfse v1.0.0 | NF-e versao 4.00

> Somente leitura/informacao. Nenhum endpoint aqui transmite nota fiscal.
> Sempre testar em homologacao (tpAmb=2) antes de producao (tpAmb=1).

## Status de verificacao

Dados NF-e/NFC-e extraidos dos arquivos wsnfe_4.00_mod55.xml e wsnfe_4.00_mod65.xml do sped-nfe (raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/) em 03/12/2026 e conferidos contra dfe-portal.svrs.rs.gov.br/Nfe/Servicos e portal.fazenda.sp.gov.br. Correcoes do navegador (Chrome, 03/12/2026, so leitura) incorporadas. Versoes de libs (sped-nfe 5.2.11, NFeWizard 2.0.0) sao as dos relatorios recebidos e NAO foram re-verificadas nesta sessao: checagem ao vivo divergiu (VERSION.txt = 5.0.x-dev; package.json na main = 0.1.2; npm.io indica 1.1.5/2.10.0). Comandos CLI do nfse-emissor-go a confirmar no repositorio (README na branch main retornou 404 nesta sessao).

## Correcoes do navegador (03/12/2026, Chrome, so leitura)

- listaSubMenu.aspx?Id=VOYEgBgD3iU= NAO e lista de webservices: e o submenu 'Outros DF-e' (NF3e, NF-e ABI, NFAg, NFCom, NFGas).
- listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE= e lista 'Manuais' (11 manuais); principal: Manual de Orientacao do Contribuinte, 26/06/2025.
- Schemas XML (tipoConteudo=BMPFMBoln3w=): 134 pacotes. Versao corrente confirmada: Pacote de Liberacao Nº 010h v1.03, 13/11/2026, download https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo= . Anteriores: 010g v1.02 (10/10/2026), 010f v1.01 (04/09/2026). Em teste: 011a a 011k v1.00 (10/11/2026). PL_010h v1.03 NAO esta mais 'a confirmar'.
- webservices.aspx (Relacao de Servicos Web): so producao, 15 autorizadores, 96 linhas, tudo 4.00 exceto AN DistribuicaoDFe 1.00. 7 servicos padrao; excecoes: SVAN e SVC-AN com 6 (sem ConsultaCadastro), SVC-RS com 5 (sem Inutilizacao e sem ConsultaCadastro), AN com 2 (DistribuicaoDFe https://www1.nfe.fazenda.gov.br/NFeDistribuicaoDFe/NFeDistribuicaoDFe.asmx e RecepcaoEvento https://www.nfe.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx).
- dfe-portal.svrs.rs.gov.br/Nfe/Servicos: producao + homologacao, 12 autorizadores x 2 ambientes, 160 linhas. WSDL = URL + ?wsdl. ConsultaCadastro ausente para AM, MG e SVAN nos dois ambientes, e ausente para RS/SVRS em homologacao (presente em producao em https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx).

## Schemas XML (PL)

- **Corrente (confirmada): Pacote de Liberacao Nº 010h v1.03, 13/11/2026** — download: https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo=
- Anterior: 010g v1.02, 10/10/2026
- Anterior: 010f v1.01, 04/09/2026
- Em teste: 011a a 011k v1.00, 10/11/2026 — em teste, nao usar em producao
- Total de pacotes listados no portal: 134
- Manual principal: Manual de Orientacao do Contribuinte, 26/06/2025

## Alertas

- **[alta] SVC-AN-descontinuada**: SVC-AN (SVCAN) em producao descontinuada em 11/02/2025; usar SVAN como contingencia. URLs SVC-AN mantidas neste pacote apenas para homologacao/referencia historica — NAO usar em producao.
- **[alta] DANFSe-suspenso**: API de DANFSe suspensa em 03/08/2026 (NT 008/2026). Gerar o DANFSe localmente.
- **[media] NT-2023-002-fim-servicos**: NT 2023.002 anuncia o fim de NFeRetAutorizacao e NFeInutilizacao (migracao para autorizacao sincrona e novos fluxos). Acompanhar o cronograma da NT antes de remover o uso desses servicos.
- **[info] PL-010h-confirmado**: Pacote de Liberacao Nº 010h v1.03 (13/11/2026) e a versao corrente de schemas, confirmada via navegador em 03/12/2026. O alerta anterior ('PL_010h a confirmar') esta RESOLVIDO.
- **[alta] homologacao-primeiro**: Sempre testar em homologacao (tpAmb=2) antes de producao (tpAmb=1). Nota em homologacao nao tem valor fiscal.
- **[media] consulta-cadastro-ausente**: NFeConsultaCadastro nao existe para AM, MG e SVAN (ambos os ambientes) nem para RS/SVRS em homologacao. Nao chamar esse servico nesses casos.
- **[info] simples-nacional-nfse**: Desde 01/11/2026, ME e EPP do Simples Nacional emitem NFS-e pelo Emissor Nacional (Res. CGSN 191/2026).

## NF-e modelo 55 — servicos (7)

| Servico | Metodo SOAP | Operacao | Versao | Descricao |
|---|---|---|---|---|
| NFeAutorizacao | nfeAutorizacaoLote | NFeAutorizacao4 | 4.00 | Autorizacao de lote de NF-e/NFC-e (envio sincrono ou assincrono, indSinc). |
| NFeRetAutorizacao | nfeRetAutorizacaoLote | NFeRetAutorizacao4 | 4.00 | Retorno da autorizacao de lote (consulta por recibo). |
| NFeConsultaProtocolo | nfeConsultaNF | NFeConsultaProtocolo4 | 4.00 | Consulta de NF-e/NFC-e por chave de acesso (protocolo). |
| NFeInutilizacao | nfeInutilizacaoNF | NFeInutilizacao4 | 4.00 | Inutilizacao de numeracao de NF-e/NFC-e. |
| NFeStatusServico | nfeStatusServicoNF | NFeStatusServico4 | 4.00 | Consulta do status do servico da SEFAZ autorizadora. |
| NFeConsultaCadastro | consultaCadastro | CadConsultaCadastro4 | 2.00 | Consulta de cadastro de contribuinte (CNPJ/CPF/IE). Nem todos os autorizadores oferecem. |
| NFeRecepcaoEvento | nfeRecepcaoEvento | NFeRecepcaoEvento4 | 1.00 | Recepcao de eventos (cancelamento, CC-e, manifestacao, EPEC). |

Servicos extras do Ambiente Nacional (AN): DistribuicaoDFe (1.01 no wsnfe / 1.00 no portal — divergencia anotada), ConsultaDest, DownloadNF, RecepcaoEPEC (EPEC, evento 110140).

Contagem de servicos por autorizador (portal webservices.aspx): padrao 7; SVAN e SVC-AN 6 (sem ConsultaCadastro); SVC-RS 5 (sem Inutilizacao e sem ConsultaCadastro); AN 2 na lista do portal (DistribuicaoDFe e RecepcaoEvento).

ConsultaCadastro ausente para AM, MG e SVAN (ambos os ambientes) e para RS/SVRS em homologacao (presente em producao em https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx). No wsnfe essas entradas existem com URL vazia (null neste pacote).

## NF-e modelo 55 — URLs por autorizador

WSDL = URL + `?wsdl`. `null` = servico nao oferecido por esse autorizador/ambiente.

### AM

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.am.gov.br/services2/services/NfeAutorizacao4 |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.am.gov.br/services2/services/NfeConsulta4 |
| NfeInutilizacao (4.00) | https://nfe.sefaz.am.gov.br/services2/services/NfeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.am.gov.br/services2/services/NfeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefaz.am.gov.br/services2/services/NfeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefaz.am.gov.br/services2/services/RecepcaoEvento4 |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://homnfe.sefaz.am.gov.br/services2/services/NfeAutorizacao4 |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://homnfe.sefaz.am.gov.br/services2/services/NfeConsulta4 |
| NfeInutilizacao (4.00) | https://homnfe.sefaz.am.gov.br/services2/services/NfeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://homnfe.sefaz.am.gov.br/services2/services/NfeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://homnfe.sefaz.am.gov.br/services2/services/NfeStatusServico4 |
| RecepcaoEvento (1.00) | https://homnfe.sefaz.am.gov.br/services2/services/RecepcaoEvento4 |

### AN

**producao**

| Servico | URL |
|---|---|
| NfeConsultaDest (1.01) | https://www.nfe.fazenda.gov.br/NFeConsultaDest/NFeConsultaDest.asmx |
| NfeDistribuicaoDFe (1.01) | https://www1.nfe.fazenda.gov.br/NFeDistribuicaoDFe/NFeDistribuicaoDFe.asmx |
| NfeDownloadNF (4.00) | https://www.nfe.fazenda.gov.br/NfeDownloadNF/NfeDownloadNF.asmx |
| RecepcaoEPEC (4.00) | https://www.nfe.fazenda.gov.br/RecepcaoEvento/RecepcaoEvento.asmx |
| RecepcaoEvento (1.00) | https://www.nfe.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

**homologacao**

| Servico | URL |
|---|---|
| NfeConsultaDest (1.01) | https://hom.nfe.fazenda.gov.br/NFeConsultaDest/NFeConsultaDest.asmx |
| NfeDistribuicaoDFe (1.01) | https://hom1.nfe.fazenda.gov.br/NFeDistribuicaoDFe/NFeDistribuicaoDFe.asmx |
| NfeDownloadNF (4.00) | https://hom.nfe.fazenda.gov.br/NfeDownloadNF/NfeDownloadNF.asmx |
| RecepcaoEPEC (4.00) | https://hom.nfe.fazenda.gov.br/RecepcaoEvento/RecepcaoEvento.asmx |
| RecepcaoEvento (1.00) | https://hom1.nfe.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

### BA

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://nfe.sefaz.ba.gov.br/webservices/CadConsultaCadastro4/CadConsultaCadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.sefaz.ba.gov.br/webservices/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://hnfe.sefaz.ba.gov.br/webservices/CadConsultaCadastro4/CadConsultaCadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://hnfe.sefaz.ba.gov.br/webservices/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

### GO

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.sefaz.go.gov.br/nfe/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4 |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://homolog.sefaz.go.gov.br/nfe/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://homolog.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4 |

### MG

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.fazenda.mg.gov.br/nfe2/services/NFeRecepcaoEvento4 |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeRecepcaoEvento4 |

### MS

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.ms.gov.br/ws/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.sefaz.ms.gov.br/ws/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfe.sefaz.ms.gov.br/ws/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.ms.gov.br/ws/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefaz.ms.gov.br/ws/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4 |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://hom.nfe.sefaz.ms.gov.br/ws/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://hom.nfe.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4 |

### MT

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeConsulta4 |
| NfeInutilizacao (4.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefaz.mt.gov.br/nfews/v2/services/RecepcaoEvento4 |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeConsulta4 |
| NfeInutilizacao (4.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeStatusServico4 |
| RecepcaoEvento (1.00) | https://homologacao.sefaz.mt.gov.br/nfews/v2/services/RecepcaoEvento4 |

### PE

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeRecepcaoEvento4 |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeRecepcaoEvento4 |

### PR

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefa.pr.gov.br/nfe/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://nfe.sefa.pr.gov.br/nfe/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://nfe.sefa.pr.gov.br/nfe/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://nfe.sefa.pr.gov.br/nfe/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://nfe.sefa.pr.gov.br/nfe/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://nfe.sefa.pr.gov.br/nfe/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://nfe.sefa.pr.gov.br/nfe/NFeRecepcaoEvento4 |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeAutorizacao4 |
| NfeConsultaCadastro (2.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/CadConsultaCadastro4 |
| NfeConsultaProtocolo (4.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeConsultaProtocolo4 |
| NfeInutilizacao (4.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeInutilizacao4 |
| NfeRetAutorizacao (4.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeRetAutorizacao4 |
| NfeStatusServico (4.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeStatusServico4 |
| RecepcaoEvento (1.00) | https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeRecepcaoEvento4 |

### RS

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe-homologacao.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

### SP

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.fazenda.sp.gov.br/ws/nfeautorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://nfe.fazenda.sp.gov.br/ws/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.fazenda.sp.gov.br/ws/nfeconsultaprotocolo4.asmx |
| NfeInutilizacao (4.00) | https://nfe.fazenda.sp.gov.br/ws/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.fazenda.sp.gov.br/ws/nferetautorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.fazenda.sp.gov.br/ws/nfestatusservico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.fazenda.sp.gov.br/ws/nferecepcaoevento4.asmx |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeautorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeconsultaprotocolo4.asmx |
| NfeInutilizacao (4.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nferetautorizacao4.asmx |
| NfeStatusServico (4.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nfestatusservico4.asmx |
| RecepcaoEvento (1.00) | https://homologacao.nfe.fazenda.sp.gov.br/ws/nferecepcaoevento4.asmx |

### SVAN

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

### SVC-AN

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

### SVC-RS

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

### SVCAN

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://www.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://www.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx |
| NfeInutilizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://hom.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx |

### SVCRS

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | null |
| NfeConsultaProtocolo (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

### SVRS

**producao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

**homologacao**

| Servico | URL |
|---|---|
| NfeAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx |
| NfeConsultaCadastro (2.00) | https://cad-homologacao.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx |
| NfeConsultaProtocolo (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx |
| NfeInutilizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx |
| NfeRetAutorizacao (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx |
| NfeStatusServico (4.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx |
| RecepcaoEvento (1.00) | https://nfe-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx |

## NFC-e modelo 65 — URLs por autorizador

Mesmos 7 servicos da NF-e. Total de URLs (mod65): 170. Alguns autorizadores trazem ainda NfeConsultaQR e CscNFCe (ver data/endpoints.json).

### AC

**producao**: NfeConsultaQR=http://www.sefaznet.ac.gov.br/nfce/qrcode

**homologacao**: NfeConsultaQR=http://www.hml.sefaznet.ac.gov.br/nfce/qrcode

### AL

**producao**: NfeConsultaQR=http://nfce.sefaz.al.gov.br/QRCode/consultarNFCe.jsp

**homologacao**: NfeConsultaQR=http://nfce.sefaz.al.gov.br/QRCode/consultarNFCe.jsp

### AM

**producao**: CscNFCe=https://nfce.sefaz.am.gov.br/nfce-services/services/CscNFCe; NfeAutorizacao=https://nfce.sefaz.am.gov.br/nfce-services/services/NfeAutorizacao4; NfeConsultaProtocolo=https://nfce.sefaz.am.gov.br/nfce-services/services/NfeConsulta4; NfeConsultaQR=https://sistemas.sefaz.am.gov.br/nfceweb/consultarNFCe.jsp; NfeInutilizacao=https://nfce.sefaz.am.gov.br/nfce-services/services/NfeInutilizacao4; NfeRetAutorizacao=https://nfce.sefaz.am.gov.br/nfce-services/services/NfeRetAutorizacao4; NfeStatusServico=https://nfce.sefaz.am.gov.br/nfce-services/services/NfeStatusServico4; RecepcaoEvento=https://nfce.sefaz.am.gov.br/nfce-services/services/RecepcaoEvento4

**homologacao**: CscNFCe=https://homnfce.sefaz.am.gov.br/nfce-services/services/CscNFCe; NfeAutorizacao=https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeAutorizacao4; NfeConsultaProtocolo=https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeConsulta4; NfeConsultaQR=https://sistemas.sefaz.am.gov.br/nfceweb-hom/consultarNFCe.jsp; NfeInutilizacao=https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeInutilizacao4; NfeRetAutorizacao=https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeRetAutorizacao4; NfeStatusServico=https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeStatusServico4; RecepcaoEvento=https://homnfce.sefaz.am.gov.br/nfce-services/services/RecepcaoEvento4

### AP

**producao**: NfeConsultaQR=https://www.sefaz.ap.gov.br/nfce/nfcep.php

**homologacao**: NfeConsultaQR=https://www.sefaz.ap.gov.br/nfcehml/nfce.php

### BA

**producao**: NfeConsultaQR=http://nfe.sefaz.ba.gov.br/servicos/nfce/qrcode.aspx

**homologacao**: NfeConsultaQR=http://hnfe.sefaz.ba.gov.br/servicos/nfce/qrcode.aspx

### CE

**producao**: NfeConsultaQR=http://nfce.sefaz.ce.gov.br/pages/ShowNFCe.html

**homologacao**: NfeConsultaQR=http://nfceh.sefaz.ce.gov.br/pages/ShowNFCe.html

### DF

**producao**: NfeConsultaQR=http://www.fazenda.df.gov.br/nfce/qrcode

**homologacao**: NfeConsultaQR=http://dec.fazenda.df.gov.br/ConsultarNFCe.aspx

### ES

**producao**: NfeConsultaQR=http://app.sefaz.es.gov.br/ConsultaNFCe/qrcode.aspx

**homologacao**: NfeConsultaQR=http://homologacao.sefaz.es.gov.br/ConsultaNFCe/qrcode.aspx

### GO

**producao**: CscNFCe=https://nfe.sefaz.go.gov.br/nfe/services/v2/CscNFCe; NfeAutorizacao=https://nfe.sefaz.go.gov.br/nfe/services/NFeAutorizacao4; NfeConsultaProtocolo=https://nfe.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4; NfeConsultaQR=https://nfeweb.sefaz.go.gov.br/nfeweb/sites/nfce/danfeNFCe; NfeInutilizacao=https://nfe.sefaz.go.gov.br/nfe/services/NFeInutilizacao4; NfeRetAutorizacao=https://nfe.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4; NfeStatusServico=https://nfe.sefaz.go.gov.br/nfe/services/NFeStatusServico4; RecepcaoEvento=https://nfe.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4

**homologacao**: CscNFCe=https://homolog.sefaz.go.gov.br/nfe/services/v2/CscNFCe; NfeAutorizacao=https://homolog.sefaz.go.gov.br/nfe/services/NFeAutorizacao4; NfeConsultaProtocolo=https://homolog.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4; NfeConsultaQR=https://nfewebhomolog.sefaz.go.gov.br/nfeweb/sites/nfce/danfeNFCe; NfeInutilizacao=https://homolog.sefaz.go.gov.br/nfe/services/NFeInutilizacao4; NfeRetAutorizacao=https://homolog.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4; NfeStatusServico=https://homolog.sefaz.go.gov.br/nfe/services/NFeStatusServico4; RecepcaoEvento=https://homolog.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4

### MA

**producao**: NfeConsultaQR=http://www.nfce.sefaz.ma.gov.br/portal/consultarNFCe.jsp

**homologacao**: NfeConsultaQR=http://www.hom.nfce.sefaz.ma.gov.br/portal/consultarNFCe.jsp

### MG

**producao**: NfeAutorizacao=https://nfce.fazenda.mg.gov.br/nfce/services/NFeAutorizacao4; NfeConsultaProtocolo=https://nfce.fazenda.mg.gov.br/nfce/services/NFeConsultaProtocolo4; NfeConsultaQR=https://portalsped.fazenda.mg.gov.br/portalnfce/sistema/qrcode.xhtml; NfeInutilizacao=https://nfce.fazenda.mg.gov.br/nfce/services/NFeInutilizacao4; NfeRetAutorizacao=https://nfce.fazenda.mg.gov.br/nfce/services/NFeRetAutorizacao4; NfeStatusServico=https://nfce.fazenda.mg.gov.br/nfce/services/NFeStatusServico4; RecepcaoEvento=https://nfce.fazenda.mg.gov.br/nfce/services/NFeRecepcaoEvento4

**homologacao**: NfeAutorizacao=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeAutorizacao4; NfeConsultaProtocolo=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeConsultaProtocolo4; NfeConsultaQR=https://portalsped.fazenda.mg.gov.br/portalnfce/sistema/qrcode.xhtml; NfeInutilizacao=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeInutilizacao4; NfeRetAutorizacao=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeRetAutorizacao4; NfeStatusServico=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeStatusServico4; RecepcaoEvento=https://hnfce.fazenda.mg.gov.br/nfce/services/NFeRecepcaoEvento4

### MS

**producao**: NfeAutorizacao=https://nfce.sefaz.ms.gov.br/ws/NFeAutorizacao4; NfeConsultaProtocolo=https://nfce.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4; NfeConsultaQR=http://www.dfe.ms.gov.br/nfce/qrcode; NfeInutilizacao=https://nfce.sefaz.ms.gov.br/ws/NFeInutilizacao4; NfeRetAutorizacao=https://nfce.sefaz.ms.gov.br/ws/NFeRetAutorizacao4; NfeStatusServico=https://nfce.sefaz.ms.gov.br/ws/NFeStatusServico4; RecepcaoEvento=https://nfce.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4

**homologacao**: NfeAutorizacao=https://hom.nfce.sefaz.ms.gov.br/ws/NFeAutorizacao4; NfeConsultaProtocolo=https://hom.nfce.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4; NfeConsultaQR=http://www.dfe.ms.gov.br/nfce/qrcode; NfeInutilizacao=https://hom.nfce.sefaz.ms.gov.br/ws/NFeInutilizacao4; NfeRetAutorizacao=https://hom.nfce.sefaz.ms.gov.br/ws/NFeRetAutorizacao4; NfeStatusServico=https://hom.nfce.sefaz.ms.gov.br/ws/NFeStatusServico4; RecepcaoEvento=https://hom.nfce.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4

### MT

**producao**: NfeAutorizacao=https://nfce.sefaz.mt.gov.br/nfcews/services/NfeAutorizacao4; NfeConsultaProtocolo=https://nfce.sefaz.mt.gov.br/nfcews/services/NfeConsulta4; NfeConsultaQR=http://www.sefaz.mt.gov.br/nfce/consultanfce; NfeInutilizacao=https://nfce.sefaz.mt.gov.br/nfcews/services/NfeInutilizacao4; NfeRetAutorizacao=https://nfce.sefaz.mt.gov.br/nfcews/services/NfeRetAutorizacao4; NfeStatusServico=https://nfce.sefaz.mt.gov.br/nfcews/services/NfeStatusServico4; RecepcaoEvento=https://nfce.sefaz.mt.gov.br/nfcews/services/RecepcaoEvento4

**homologacao**: NfeAutorizacao=https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeAutorizacao4; NfeConsultaProtocolo=https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeConsulta4; NfeConsultaQR=http://homologacao.sefaz.mt.gov.br/nfce/consultanfce; NfeInutilizacao=https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeInutilizacao4; NfeRetAutorizacao=https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeRetAutorizacao4; NfeStatusServico=https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeStatusServico4; RecepcaoEvento=https://homologacao.sefaz.mt.gov.br/nfcews/services/RecepcaoEvento4

### PA

**producao**: NfeConsultaQR=https://appnfc.sefa.pa.gov.br/portal/view/consultas/nfce/nfceForm.seam

**homologacao**: NfeConsultaQR=https://appnfc.sefa.pa.gov.br/portal-homologacao/view/consultas/nfce/nfceForm.seam

### PB

**producao**: NfeConsultaQR=http://www.sefaz.pb.gov.br/nfce

**homologacao**: NfeConsultaQR=http://www.sefaz.pb.gov.br/nfcehom

### PE

**producao**: NfeConsultaQR=http://nfce.sefaz.pe.gov.br/nfce/consulta

**homologacao**: NfeConsultaQR=http://nfcehomolog.sefaz.pe.gov.br/nfce/consulta

### PI

**producao**: NfeConsultaQR=http://www.sefaz.pi.gov.br/nfce/qrcode

**homologacao**: NfeConsultaQR=http://www.sefaz.pi.gov.br/nfce/qrcode

### PR

**producao**: NfeAutorizacao=https://nfce.sefa.pr.gov.br/nfce/NFeAutorizacao4; NfeConsultaProtocolo=https://nfce.sefa.pr.gov.br/nfce/NFeConsultaProtocolo4; NfeConsultaQR=http://www.fazenda.pr.gov.br/nfce/qrcode; NfeInutilizacao=https://nfce.sefa.pr.gov.br/nfce/NFeInutilizacao4; NfeRetAutorizacao=https://nfce.sefa.pr.gov.br/nfce/NFeRetAutorizacao4; NfeStatusServico=https://nfce.sefa.pr.gov.br/nfce/NFeStatusServico4; RecepcaoEvento=https://nfce.sefa.pr.gov.br/nfce/NFeRecepcaoEvento4

**homologacao**: NfeAutorizacao=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeAutorizacao4; NfeConsultaProtocolo=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeConsultaProtocolo4; NfeConsultaQR=http://www.fazenda.pr.gov.br/nfce/qrcode; NfeInutilizacao=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeInutilizacao4; NfeRetAutorizacao=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeRetAutorizacao4; NfeStatusServico=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeStatusServico4; RecepcaoEvento=https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeRecepcaoEvento4

### RJ

**producao**: NfeConsultaQR=https://consultadfe.fazenda.rj.gov.br/consultaNFCe/QRCode

**homologacao**: NfeConsultaQR=http://www4.fazenda.rj.gov.br/consultaNFCe/QRCode

### RN

**producao**: NfeConsultaQR=http://nfce.set.rn.gov.br/consultarNFCe.aspx

**homologacao**: NfeConsultaQR=http://hom.nfce.set.rn.gov.br/consultarNFCe.aspx

### RO

**producao**: NfeConsultaQR=http://www.nfce.sefin.ro.gov.br/consultanfce/consulta.jsp

**homologacao**: NfeConsultaQR=http://www.nfce.sefin.ro.gov.br/consultanfce/consulta.jsp

### RR

**producao**: NfeConsultaQR=https://www.sefaz.rr.gov.br/servlet/qrcode

**homologacao**: NfeConsultaQR=http://200.174.88.103:8080/nfce/servlet/qrcode

### RS

**producao**: NfeAutorizacao=https://nfce.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://nfce.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx; NfeConsultaQR=https://www.sefaz.rs.gov.br/NFCE/NFCE-COM.aspx; NfeInutilizacao=https://nfce.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx; NfeRetAutorizacao=https://nfce.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx; NfeStatusServico=https://nfce.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx; RecepcaoEvento=https://nfce.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx

**homologacao**: NfeAutorizacao=https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx; NfeConsultaQR=https://www.sefaz.rs.gov.br/NFCE/NFCE-COM.aspx; NfeInutilizacao=https://nfce-homologacao.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx; NfeRetAutorizacao=https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx; NfeStatusServico=https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx; RecepcaoEvento=https://nfce-homologacao.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx

### SC

**producao**: NfeConsultaQR=https://sat.sef.sc.gov.br/nfce/consulta

**homologacao**: NfeConsultaQR=https://hom.sat.sef.sc.gov.br/nfce/consulta

### SE

**producao**: NfeConsultaQR=http://www.nfce.se.gov.br/nfce/qrcode

**homologacao**: NfeConsultaQR=http://www.hom.nfe.se.gov.br/nfce/qrcode

### SP

**producao**: EPECStatusServico=https://nfce.epec.fazenda.sp.gov.br/EPECws/EPECStatusServico.asmx; NfeAutorizacao=https://nfce.fazenda.sp.gov.br/ws/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://nfce.fazenda.sp.gov.br/ws/NFeConsultaProtocolo4.asmx; NfeConsultaQR=https://www.nfce.fazenda.sp.gov.br/qrcode; NfeInutilizacao=https://nfce.fazenda.sp.gov.br/ws/NFeInutilizacao4.asmx; NfeRetAutorizacao=https://nfce.fazenda.sp.gov.br/ws/NFeRetAutorizacao4.asmx; NfeStatusServico=https://nfce.fazenda.sp.gov.br/ws/NFeStatusServico4.asmx; RecepcaoEPEC=https://nfce.epec.fazenda.sp.gov.br/EPECws/RecepcaoEPEC.asmx; RecepcaoEvento=https://nfce.fazenda.sp.gov.br/ws/NFeRecepcaoEvento4.asmx

**homologacao**: EPECStatusServico=https://homologacao.nfce.epec.fazenda.sp.gov.br/EPECws/EPECStatusServico.asmx; NfeAutorizacao=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeConsultaProtocolo4.asmx; NfeConsultaQR=https://www.homologacao.nfce.fazenda.sp.gov.br/qrcode; NfeInutilizacao=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeInutilizacao4.asmx; NfeRetAutorizacao=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeRetAutorizacao4.asmx; NfeStatusServico=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeStatusServico4.asmx; RecepcaoEPEC=https://homologacao.nfce.epec.fazenda.sp.gov.br/EPECws/RecepcaoEPEC.asmx; RecepcaoEvento=https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeRecepcaoEvento4.asmx

### SVRS

**producao**: NfeAutorizacao=https://nfce.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://nfce.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx; NfeInutilizacao=https://nfce.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx; NfeRetAutorizacao=https://nfce.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx; NfeStatusServico=https://nfce.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx; RecepcaoEvento=https://nfce.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx

**homologacao**: NfeAutorizacao=https://nfce-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx; NfeConsultaProtocolo=https://nfce-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx; NfeInutilizacao=https://nfce-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx; NfeRetAutorizacao=https://nfce-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx; NfeStatusServico=https://nfce-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx; RecepcaoEvento=https://nfce-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx

### TO

**producao**: NfeConsultaQR=http://www.sefaz.to.gov.br/nfce/qrcode

**homologacao**: NfeConsultaQR=http://homologacao.sefaz.to.gov.br/nfce/qrcode

## Eventos NF-e

- **110110** Carta de Correcao Eletronica (CC-e): Corrige dados da NF-e sem alterar valores fiscais.
- **110111** Cancelamento de NF-e: Cancela NF-e autorizada (prazo legal).
- **210200** Manifestacao do Destinatario - Ciencia da Emissao: Destinatario declara ciencia da emissao.
- **210210** Manifestacao do Destinatario - Confirmacao da Operacao: Destinatario confirma a operacao.
- **210220** Manifestacao do Destinatario - Desconhecimento da Operacao: Destinatario desconhece a operacao.
- **210240** Manifestacao do Destinatario - Operacao nao Realizada: Destinatario declara operacao nao realizada.
- **110140** EPEC - Evento Previo de Emissao em Contingencia: Evento previo em contingencia (via AN/RecepcaoEPEC).

## NFS-e Nacional — API REST

- SEFIN producao: https://sefin.nfse.gov.br/SefinNacional
- SEFIN producao restrita (testes): https://sefin.producaorestrita.nfse.gov.br/SefinNacional
- ADN producao: https://adn.nfse.gov.br
- ADN producao restrita: https://adn.producaorestrita.nfse.gov.br
- ADN contribuintes producao: https://adn.nfse.gov.br/contribuintes
- NT009/layout 1.02 (producao desde 08/12/2026): endpoints v2 aceitam SO o layout 1.02 — docs Sefin https://sefin.nfse.gov.br/v2/docs/index e ADN https://adn.nfse.gov.br/v2/docs/index.html. Endpoints acima seguem em transicao com layout 1.01 (NT004+NT007), descontinuacao sem data; adequacao recomendada ate 01/01/2027. URLs base v2 de producao restrita nao confirmadas (docs v2 bloquearam acesso direto em 14/12/2026) — confirmar no Swagger v2.

| Metodo | Path | Base | Descricao |
|---|---|---|---|
| POST | `/nfse` | sefin | Geracao sincrona de NFS-e a partir da DPS (recepciona DPS, valida regras de negocio, devolve NFS-e ou rejeicao). |
| GET | `/nfse/{chaveAcesso}` | sefin | Consulta NFS-e pela chave de acesso (50 posicoes). |
| GET | `/dps/{id}` | sefin | Recupera a chave de acesso da NFS-e a partir do identificador da DPS (IBGE municipio 7 + tipo inscricao 1 + inscricao 14 + serie 5 + numero 15). So vale para DPS emitida pelo Sistema Nacional. |
| HEAD | `/dps/{id}` | sefin | Informa se ja existe nota gerada para aquela DPS (sem devolver a chave). |
| POST | `/nfse/{chaveAcesso}/eventos` | sefin | Registra um evento vinculado a NFS-e (cancelamento, analise fiscal, etc.). |
| GET | `/nfse/{chaveAcesso}/eventos` | sefin | Lista eventos vinculados a NFS-e pela chave de acesso. |
| GET | `/nfse/{chaveAcesso}/eventos/{tipoEvento}` | sefin | Lista eventos de um tipo vinculados a NFS-e. |
| GET | `/nfse/{chaveAcesso}/eventos/{tipoEvento}/{numSeqEvento}` | sefin | Consulta um evento especifico por tipo e sequencial. |
| GET | `/parametros_municipais/{codigoMunicipio}/convenio` | sefin/adn | Consulta os parametros do convenio de um municipio. (Parametros municipais migraram da SEFIN para o ADN: adn.nfse.gov.br/parametrizacao — conferir no Swagger.) |
| GET | `/parametros_municipais/{codigoMunicipio}/{codigoServico}` | sefin/adn | Parametros/aliquota de um municipio por codigo de servico. |
| GET | `/parametros_municipais/{codigoMunicipio}/{cpfCnpj}` | sefin/adn | Parametros/beneficios de um municipio por contribuinte (CPF/CNPJ). |
| GET | `/contribuintes/DFe/{NSU}` | adn_contribuintes | Distribuicao de DF-e por NSU (emitente, tomador ou intermediario). Guia APIs do ADN v1.0, 12/02/2026. Forma equivalente no Swagger: GET /DFe/{NSU} sob a base /contribuintes. |
| GET | `/contribuintes/NFSe/{chaveAcesso}/Eventos` | adn_contribuintes | Eventos vinculados a uma NFS-e pela chave de acesso (ADN). |

Eventos NFS-e: 101101 cancelamento; 101103 analise fiscal. Outros (105102 e seguintes) a confirmar no Swagger da SEFIN.

DANFSe: API de geracao de DANFSe suspensa em 03/08/2026 (NT 008/2026 v1.02, 14/07/2026). O DANFSe passou a ser gerado localmente pelo sistema emissor, no leiaute nacional da NT 008.

## Autenticacao

- NF-e/NFC-e: SOAP 1.2 + mTLS — Certificado digital ICP-Brasil A1 (arquivo .pfx/.p12 com senha). A3 (token/cartao) nao e suportado diretamente pelas libs (sped-nfe, NFeWizard) — exige middleware do fornecedor do token. OAuth: nao ha. API key: nao ha.
- NFS-e Nacional: REST + mTLS — Certificado ICP-Brasil A1 ou A3, com CNPJ ou CPF do titular. OAuth: nao ha. API key: nao ha.

## Divergencias (nao inventar: conferir na fonte antes de usar)

- Versoes de libs: sped-nfe 5.2.11 e NFeWizard 2.0.0 (relatorios recebidos) vs. checagem ao vivo em 03/12/2026 (VERSION.txt 5.0.x-dev; package.json na main 0.1.2; npm.io 1.1.5 / metricas 2.10.0). Usar a versao instalada via composer/npm e conferir o changelog; nao fixar versao sem verificar.
- NFeDistribuicaoDFe: versao 1.00 na lista webservices.aspx do portal vs. 1.01 no wsnfe do sped-nfe. Conferir no WSDL.
- AN na lista do portal: 2 servicos; no wsnfe do sped-nfe: 5 entradas. A lista do portal (webservices.aspx) e so producao e pode omitir servicos do AN.
- ADN contribuintes: GET /contribuintes/DFe/{NSU} (forma da missao) vs. GET /DFe/{NSU} sob base /contribuintes (forma do Guia ADN). Sao a mesma rota; conferir no Swagger.
- Comandos CLI do nfse-emissor-go (emitir/consultar/cancelar): constam do relatorio recebido, mas o README na branch main retornou 404 nesta sessao — a confirmar no repositorio.
- ConsultaCadastro em SVRS-homologacao: o wsnfe do sped-nfe traz URL (https://cad-homologacao.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx), mas o portal SVRS (navegador, 03/12/2026) indica o servico como ausente em homologacao. O MCP resolve_endpoint devolve a URL do wsnfe COM aviso de divergencia — conferir no portal SVRS antes de usar.
- Schemas PL_010h v1.03: pendencia RESOLVIDA pelo navegador em 03/12/2026 (confirmado). Resta pendente apenas a leitura dos schemas em si (arquivo .zip do pacote), que exige download via navegador — o script baixa apenas os indices/listas, nao o conteudo do pacote.

## Pendencias (navegador)

- Download e leitura do conteudo do Pacote de Liberacao 010h v1.03 (schemas XSD) — o navegador confirmou a existencia e o link, mas o conteudo do .zip nao foi inspecionado nesta sessao. Para completar: baixar https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo= e re-rodar scripts/collect_endpoints.py com os XSDs.

## Fontes (URLs verbatim)

- **Portal Nacional NF-e - Relacao de Servicos Web (webservices.aspx)** — https://www.nfe.fazenda.gov.br/portal/webservices.aspx — So producao, 15 autorizadores, 96 linhas, tudo 4.00 exceto AN DistribuicaoDFe 1.00 (correcao do navegador, 03/12/2026).
- **Portal Nacional NF-e - submenu Outros DF-e** — https://www.nfe.fazenda.gov.br/portal/listaSubMenu.aspx?Id=VOYEgBgD3iU= — CORRECAO: NAO e lista de webservices. E o submenu 'Outros DF-e' (NF3e, NF-e ABI, NFAg, NFCom, NFGas).
- **Portal Nacional NF-e - Manuais** — https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE= — CORRECAO: lista 'Manuais', 11 manuais. Principal: Manual de Orientacao do Contribuinte, 26/06/2025.
- **Portal Nacional NF-e - Schemas XML** — https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w= — 134 pacotes de schemas. Pacote de Liberacao Nº 010h v1.03, 13/11/2026 (versao corrente confirmada). Download: https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo= . Anteriores: 010g v1.02 10/10/2026, 010f v1.01 04/09/2026. Em teste: 011a a 011k v1.00, 10/11/2026.
- **sped-nfe - wsnfe_4.00_mod55.xml** — https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/wsnfe_4.00_mod55.xml — Fonte primaria das URLs NF-e modelo 55.
- **sped-nfe - wsnfe_4.00_mod65.xml** — https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/wsnfe_4.00_mod65.xml — Fonte primaria das URLs NFC-e modelo 65.
- **sped-nfe - autorizadores.json** — https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/autorizadores.json — Mapa UF -> autorizador por modelo.
- **sped-nfe - repositorio** — https://github.com/nfephp-org/sped-nfe — Biblioteca PHP. Versao 5.2.11 segundo relatorio recebido (nao re-verificada).
- **Portal SVRS - Servicos** — https://dfe-portal.svrs.rs.gov.br/Nfe/Servicos — Producao + homologacao, 12 autorizadores x 2 ambientes, 160 linhas. WSDL = URL + ?wsdl.
- **SEFAZ SP - URLs dos Web Services** — https://portal.fazenda.sp.gov.br/servicos/nfe/Paginas/URL-WEBSERVICES.aspx — URLs SP producao e homologacao, 4.00.
- **NFeWizard - repositorio** — https://github.com/nfewizard-org/nfewizard-io — Biblioteca Node.js/TypeScript. Versao 2.0.0 segundo relatorio recebido (nao re-verificada; package.json na main indicava 0.1.2 nesta sessao). Docs: https://nfewizard-org.github.io/
- **nfse-emissor-go - repositorio** — https://github.com/edusouza/nfse-emissor-go — Emissor NFS-e em Go. Confirmado via pkg.go.dev/github.com/edusouza/nfse-emissor-go/internal/domain. README na main retornou 404 nesta sessao; comandos CLI a confirmar.
- **Portal gov.br NFS-e - Documentacao tecnica** — https://www.gov.br/nfse/pt-br — Documentacao Atual (Producao), Documentacao Tecnica (Homologacao/testes) e APIs - Prod. Restrita e Producao. Manual do Emissor Publico (API) v1.2, out/2025; Guia APIs do ADN v1.0, 12/02/2026.
- **SEFIN Nacional - Swagger producao** — https://sefin.nfse.gov.br/SefinNacional/docs/index — Swagger da API de emissao (SEFIN Nacional).
- **SEFIN Nacional - Swagger producao restrita** — https://sefin.producaorestrita.nfse.gov.br/API/SefinNacional/docs/index — Swagger da API de emissao em ambiente de testes.
- **ADN Contribuintes - Swagger producao** — https://adn.nfse.gov.br/contribuintes/docs/index.html — Swagger da API de Distribuicao dos Contribuintes.
- **ADN Contribuintes - Swagger producao restrita** — https://adn.producaorestrita.nfse.gov.br/contribuintes/docs/index.html — Swagger da API de Distribuicao dos Contribuintes em testes.
