# Janeiro/2027 — Reforma Tributaria (IBS/CBS) na NF-e / NFC-e / NFS-e

> Cronograma da Reforma Tributaria do Consumo (LC 214/2025). Datas e obrigacoes mudam por ato conjunto e nota tecnica: re-rodar --check-updates semanalmente. Nada aqui substitui a leitura do ato/nota tecnica aplicavel.

## Bases legais

- Lei Complementar 214/2025 (reforma tributaria do consumo; art. 60 obriga DF-e com IBS/CBS; art. 112 dos regulamentos)
- Ato Conjunto RFB/CGIBS 4/2026, de 30/07/2026 (cronograma original de obrigatoriedade)
- Ato Conjunto RFB/CGIBS 7/2026, de 11/11/2026, publicado no DOU de 13/11/2026 (altera o Ato 4/2026)
- Resolucao CGSN 190/2026 e Resolucao CGSN 191/2026 (Simples Nacional no Emissor Nacional)
- Ato Tecnico Conjunto RFB/CGIBS 10/2026 (NTs 2026.005 a 2026.008, pacote PL_010h)
- NT 2023.002 (fim da NF-e/NFC-e assincrona e fim da inutilizacao)

## Aliquotas

- Teste 2026: IBS 0,1% + CBS 0,9% — Aliquotas de teste em 2026 (LC 214/2025, arts. 343 e 346). Em 2026 nao ha recolhimento efetivo para quem cumpre as obrigacoes acessorias (art. 348, paragrafo 1).
- IBS 2027-2028: 0,1%
- **CBS 2027: a_confirmar** — ALIQUOTA DA CBS EM 2027 A FIXAR PELO SENADO ATE 15/12/2026. NAO TRAVAR VALOR NESTE PACOTE: campo 'cbs_2027' = 'a_confirmar'. Re-rodar --check-updates apos a definicao e atualizar este campo.

## Marcos

| Data | Marco | Detalhe |
|---|---|---|
| 03/08/2026 | NF-e/NFC-e com IBS/CBS (regime normal / Lucro Presumido e Real) | Destaque de IBS/CBS obrigatorio na NF-e e NFC-e desde 03/08/2026 (Ato 4/2026). |
| 01/09/2023 | MEI so pelo Emissor Nacional (NFS-e) | MEI emite NFS-e somente pelo Emissor Nacional desde 01/09/2023. |
| 01/10/2026 | NFS-e geral com IBS/CBS | NFS-e dos servicos em geral (lista LC 116/2003) com IBS/CBS desde 01/10/2026. |
| 01/11/2026 | ME/EPP do Simples so pelo Emissor Nacional (NFS-e) | ME e EPP do Simples Nacional emitem NFS-e somente pelo Emissor Nacional (Res. CGSN 191/2026). A competencia e a chave da NFS-e, nao a data de digitacao. |
| 16/11/2026 | Producao: NT 2025.002-RTC (v1.50/v1.52/v1.53) e NT 2026.007 | Aviso SVRS de 12/11/2026 manteve 16/11/2026 para a NT 2025.002-RTC e para a NT 2026.007 (NF-e mod. 55 sem IE, via SVRS). |
| 01/12/2026 | Restante dos documentos com IBS/CBS (regime normal) | Demais DF-e com IBS/CBS desde 01/12/2026, exceto os casos adiados pelo Ato 7/2026 para 01/01/2027 e 01/03/2027. |
| 14/12/2026 | Producao: NTs 2026.002 v1.11, 2026.005, 2026.006 e 2026.008 (PL_010h) | Aviso SVRS de 12/11/2026 adiou de 16/11 para 14/12/2026 a producao das NTs 2026.005, 2026.006 v1.01 e 2026.008 v1.00/v1.01. Na mesma data, a NT 2026.002 v1.11 ativa tres regras de validacao (I08-180, BA02-35, VC02-40; rejeicoes 375/679) que vedam NF-e de saida referenciando NFC-e, CF-e-SAT ou DANFE Simplificado Tipo 2, salvo complementar/devolucao. |
| 01/01/2027 | CBS passa a ser cobrada de verdade; PIS/Cofins acabam (Lucro Presumido/Real e Regime Normal) | A partir de 01/01/2027 a CBS e cobrada efetivamente e o PIS/Cofins se encerram para Lucro Presumido/Real e Regime Normal. IBS continua 0,1% em 2027-2028. |
| 01/01/2027 | NFS-e do Simples com IBS/CBS | NFS-e do Simples Nacional com IBS/CBS desde 01/01/2027 (hipoteses das alineas 'd' a 'h' do inciso III do Ato 7/2026). |
| 01/01/2027 | NFS-e: bens imateriais, condominios e locacoes | NFS-e de bens imateriais, cobranca condominial e locacoes/cessoes/arrendamentos de bens moveis e imoveis desde 01/01/2027. Tambem: pessoa fisica contribuinte de IBS/CBS, NFAg e NFGas. |
| 01/01/2027 | NFS-e: adequacao ao layout 1.02 (NT009) nos endpoints v2 | NT 009 da NFS-e Nacional (layout v1.02) em producao desde 08/12/2026 nos novos endpoints v2 da Sefin e do ADN, que aceitam so o layout 1.02. Endpoints atuais seguem em transicao com layout 1.01 (NT004+NT007), descontinuacao sem data; portal recomenda adequacao dos sistemas ate 01/01/2027. |
| 02/02/2027 | Imposto Seletivo comeca (so alguns produtos) | Inicio do Imposto Seletivo em 02/02/2027, restrito a alguns produtos. Escopo exato a confirmar no regulamento do IS. |
| 01/03/2027 | NF-e e NFC-e do Simples na venda de mercadorias com IBS/CBS | Adiado de 01/01/2027 para 01/03/2027 pelo Ato 7/2026. Inclui demais documentos e hipoteses das alineas 'a' a 'c' do Simples. |
| 01/03/2027 | NFS-e de plataformas digitais, software, streaming e transporte coletivo municipal | Plataformas digitais (art. 22, paragrafo 1, LC 214/2025), servicos dos subitens 1.03 (processamento/hospedagem), 1.05 (licenciamento de programas) e 1.09 (conteudo pela internet/streaming) da LC 116/2003, e transporte coletivo municipal (subitem 16.01). |
| 01/03/2027 | NF-e ABI e BP-e (metro/aereo) | NF-e de Alienacao de Bens Imoveis (modelo 77) e BP-e no transporte semiurbano/metropolitano e aereo desde 01/03/2027. |

## NTs do PL 010h v1.03

- **NT 2026.002 v1.11** — Referenciamento vedado — producao 14/12/2026 — regras: I08-180 (rejeicao 375: NF-e com CFOP 5.929/6.929 referenciando NFC-e na refNFe), BA02-35 (rejeicao 679: NF-e de saida, salvo complementar/devolucao, referenciando NFC-e 65, CF-e-SAT 59 ou NF-e com DANFE Simplificado Tipo 2 tpImp=6) e VC02-40 (rejeicao 679: mesma vedacao no DFeReferenciado, salvo complementar, devolucao e nota de debito 03/04). Sem mudanca de leiaute/schema (o PL_010h v1.03 ja cobre refNFe/DFeReferenciado). Orientacao pratica: quem emitiu NFC-e e o cliente pede NF-e cancela a NFC-e no prazo e emite a NF-e sem referencia. Base: Ajuste SINIEF 32/2025, prazo pelo Ajuste SINIEF 29/2026.
- **NT 2026.005** — Simples Nacional na Reforma Tributaria — producao 14/12/2026 — campos: tpRegimeIBSCBS, cAtivSN, gTribSN — evento: 412140 — Evento 412140 conforme exigencia recebida; confirmar o codigo no texto da NT antes de implementar.
- **NT 2026.006** — Split Payment - vinculacao DF-e/pagamento — producao 14/12/2026 — campos: grupo YC — evento: 110300 Vinculacao Pagamento (conforme exigencia recebida; confirmar o codigo no texto da NT) — Esquema em producao em 14/12/2026, uso facultativo; vigencia efetiva do Split Payment em 2027. Nao ha retencao/exigencia operacional em 2026.
- **NT 2026.007** — NF-e modelo 55 sem IE (contribuinte exclusivo de IBS/CBS) — producao 16/11/2026 — campos: validacao LCC-RFB e CCC — Emissao exclusiva via SVRS. Nao se aplica a NFC-e. DIVERGENCIA: a exigencia recebida dizia 'producao 14/12/2026 (exceto 006 em 16/11/2026)'; o aviso SVRS de 12/11/2026 (confirmado em pesquisa) manteve 16/11/2026 para a NT 2026.007 e adiou 005/006/008 para 14/12/2026. Vale a data do aviso SVRS.
- **NT 2026.008** — Valor liquido do produto — producao 14/12/2026 — campos: vUnComLiq, vProdLiq, vProdLiqTot — Muda a composicao de vProd vs vItem. NT 2026.004 v1.01 leva o valor liquido a CT-e, BP-e, NF3e, NFAg, NFCom e NFGas (producao 14/12/2026).

## NFS-e Nacional — regras

- MEI so emite pelo Emissor Nacional desde 01/09/2023.
- ME/EPP do Simples Nacional so emitem pelo Emissor Nacional desde 01/11/2026 (Res. CGSN 191/2026).
- A competencia da NFS-e e a chave, nao a data de digitacao.
- NFS-e do Simples com IBS/CBS desde 01/01/2027; demais hipoteses do Simples desde 01/03/2027.

## Cronograma anterior (resumo)

- NF-e/NFC-e com IBS/CBS desde 03/08/2026 (regime normal)
- NFS-e geral com IBS/CBS desde 01/10/2026
- Restante dos DF-e desde 01/12/2026
- Aliquota de teste em 2026: IBS 0,1% + CBS 0,9%

## Divergencias de janeiro/2027 (conferir na fonte)

- NT 2026.006 vs 2026.007: a exigencia recebida atribuia 16/11/2026 a '006'; o aviso SVRS de 12/11/2026 (pesquisa de 03/12/2026) indica 16/11/2026 para a NT 2026.007 e 14/12/2026 para 005/006/008. Este pacote segue o aviso SVRS e marca a divergencia.
- Evento 110300 (NT 2026.006) e evento 412140 (NT 2026.005): codigos conforme a exigencia recebida; confirmar no texto oficial de cada NT antes de implementar.
- Imposto Seletivo em 02/02/2027 ('so alguns produtos'): data e escopo conforme a exigencia recebida; nao verificados de forma independente nesta sessao.
- Aliquota da CBS em 2027: a_confirmar (Senado ate 15/12/2026). Qualquer valor circulando antes disso e especulacao.

## Fontes de verificacao

- https://cgibs.gov.br/upload/arquivos/202611/13061456-ato-conjunto-7-rfb-cgibs-alteracao-ato-4.pdf
- https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w=
- https://dfe-portal.svrs.rs.gov.br/Nfe/Servicos
