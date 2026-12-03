#!/usr/bin/env python3
"""Coletor de endpoints NF-e / NFC-e / NFS-e Nacional.

Automatiza a coleta para economizar tokens: em vez de pesquisar os
endpoints a cada conversa, este script baixa as fontes oficiais, parseia
e gera data/endpoints.json + docs/ENDPOINTS.md.

Uso:
    python3 scripts/collect_endpoints.py --offline   # usa os dados embutidos (padrao recomendado)
    python3 scripts/collect_endpoints.py --online    # baixa wsnfe_*.xml, autorizadores.json e a pagina SVRS
    python3 scripts/collect_endpoints.py --check     # valida as URLs (HEAD) sem transmitir nenhuma nota
    python3 scripts/collect_endpoints.py --check-updates  # compara PL local com o portal; grava last_check.json + UPDATES.md

Somente stdlib. Sem credenciais, sem certificado digital no codigo.
Nunca transmite nota fiscal: apenas leitura de listas publicas de endpoints.

Fontes (ver data/endpoints.json -> fontes):
  - raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/wsnfe_4.00_mod55.xml
  - raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/wsnfe_4.00_mod65.xml
  - raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/autorizadores.json
  - dfe-portal.svrs.rs.gov.br/Nfe/Servicos
  - www.nfe.fazenda.gov.br/portal/webservices.aspx (so producao)
  - www.gov.br/nfse (documentacao tecnica da NFS-e Nacional)
"""

import argparse
import copy
import json
import sys
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"

WSNFE_55_URL = "https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/wsnfe_4.00_mod55.xml"
WSNFE_65_URL = "https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/wsnfe_4.00_mod65.xml"
AUTORIZADORES_URL = "https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/autorizadores.json"
SVRS_URL = "https://dfe-portal.svrs.rs.gov.br/Nfe/Servicos"

ALIASES = {"SVC-AN": "SVCAN", "SVC-RS": "SVCRS"}

# ---------------------------------------------------------------------------
# Dados embutidos (snapshot verificado em 03/12/2026).
# Gerado a partir dos arquivos wsnfe_4.00_mod55.xml / mod65.xml do sped-nfe,
# de autorizadores.json e das correcoes do navegador (portal NF-e + SVRS).
# O modo --offline usa exatamente este snapshot: zero requisicoes, zero tokens
# de pesquisa. O modo --online rebaixa as fontes e compara com o snapshot.
# ---------------------------------------------------------------------------
EMBEDDED = json.loads(r"""{
  "pacote": "fiscal-nfe-nfse",
  "versao_pacote": "1.0.0",
  "gerado_em": "2026-12-03",
  "nfe_versao": "4.00",
  "status_verificacao": "Dados NF-e/NFC-e extraidos dos arquivos wsnfe_4.00_mod55.xml e wsnfe_4.00_mod65.xml do sped-nfe (raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/) em 03/12/2026 e conferidos contra dfe-portal.svrs.rs.gov.br/Nfe/Servicos e portal.fazenda.sp.gov.br. Correcoes do navegador (Chrome, 03/12/2026, so leitura) incorporadas. Versoes de libs (sped-nfe 5.2.11, NFeWizard 2.0.0) sao as dos relatorios recebidos e NAO foram re-verificadas nesta sessao: checagem ao vivo divergiu (VERSION.txt = 5.0.x-dev; package.json na main = 0.1.2; npm.io indica 1.1.5/2.10.0). Comandos CLI do nfse-emissor-go a confirmar no repositorio (README na branch main retornou 404 nesta sessao).",
  "fontes": [
    {
      "nome": "Portal Nacional NF-e - Relacao de Servicos Web (webservices.aspx)",
      "url": "https://www.nfe.fazenda.gov.br/portal/webservices.aspx",
      "nota": "So producao, 15 autorizadores, 96 linhas, tudo 4.00 exceto AN DistribuicaoDFe 1.00 (correcao do navegador, 03/12/2026)."
    },
    {
      "nome": "Portal Nacional NF-e - submenu Outros DF-e",
      "url": "https://www.nfe.fazenda.gov.br/portal/listaSubMenu.aspx?Id=VOYEgBgD3iU=",
      "nota": "CORRECAO: NAO e lista de webservices. E o submenu 'Outros DF-e' (NF3e, NF-e ABI, NFAg, NFCom, NFGas)."
    },
    {
      "nome": "Portal Nacional NF-e - Manuais",
      "url": "https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE=",
      "nota": "CORRECAO: lista 'Manuais', 11 manuais. Principal: Manual de Orientacao do Contribuinte, 26/06/2025."
    },
    {
      "nome": "Portal Nacional NF-e - Schemas XML",
      "url": "https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w=",
      "nota": "134 pacotes de schemas. Pacote de Liberacao Nº 010h v1.03, 13/11/2026 (versao corrente confirmada). Download: https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo= . Anteriores: 010g v1.02 10/10/2026, 010f v1.01 04/09/2026. Em teste: 011a a 011k v1.00, 10/11/2026."
    },
    {
      "nome": "sped-nfe - wsnfe_4.00_mod55.xml",
      "url": "https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/wsnfe_4.00_mod55.xml",
      "nota": "Fonte primaria das URLs NF-e modelo 55."
    },
    {
      "nome": "sped-nfe - wsnfe_4.00_mod65.xml",
      "url": "https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/wsnfe_4.00_mod65.xml",
      "nota": "Fonte primaria das URLs NFC-e modelo 65."
    },
    {
      "nome": "sped-nfe - autorizadores.json",
      "url": "https://raw.githubusercontent.com/nfephp-org/sped-nfe/master/storage/autorizadores.json",
      "nota": "Mapa UF -> autorizador por modelo."
    },
    {
      "nome": "sped-nfe - repositorio",
      "url": "https://github.com/nfephp-org/sped-nfe",
      "nota": "Biblioteca PHP. Versao 5.2.11 segundo relatorio recebido (nao re-verificada)."
    },
    {
      "nome": "Portal SVRS - Servicos",
      "url": "https://dfe-portal.svrs.rs.gov.br/Nfe/Servicos",
      "nota": "Producao + homologacao, 12 autorizadores x 2 ambientes, 160 linhas. WSDL = URL + ?wsdl."
    },
    {
      "nome": "SEFAZ SP - URLs dos Web Services",
      "url": "https://portal.fazenda.sp.gov.br/servicos/nfe/Paginas/URL-WEBSERVICES.aspx",
      "nota": "URLs SP producao e homologacao, 4.00."
    },
    {
      "nome": "NFeWizard - repositorio",
      "url": "https://github.com/nfewizard-org/nfewizard-io",
      "nota": "Biblioteca Node.js/TypeScript. Versao 2.0.0 segundo relatorio recebido (nao re-verificada; package.json na main indicava 0.1.2 nesta sessao). Docs: https://nfewizard-org.github.io/"
    },
    {
      "nome": "nfse-emissor-go - repositorio",
      "url": "https://github.com/edusouza/nfse-emissor-go",
      "nota": "Emissor NFS-e em Go. Confirmado via pkg.go.dev/github.com/edusouza/nfse-emissor-go/internal/domain. README na main retornou 404 nesta sessao; comandos CLI a confirmar."
    },
    {
      "nome": "Portal gov.br NFS-e - Documentacao tecnica",
      "url": "https://www.gov.br/nfse/pt-br",
      "nota": "Documentacao Atual (Producao), Documentacao Tecnica (Homologacao/testes) e APIs - Prod. Restrita e Producao. Manual do Emissor Publico (API) v1.2, out/2025; Guia APIs do ADN v1.0, 12/02/2026."
    },
    {
      "nome": "SEFIN Nacional - Swagger producao",
      "url": "https://sefin.nfse.gov.br/SefinNacional/docs/index",
      "nota": "Swagger da API de emissao (SEFIN Nacional)."
    },
    {
      "nome": "SEFIN Nacional - Swagger producao restrita",
      "url": "https://sefin.producaorestrita.nfse.gov.br/API/SefinNacional/docs/index",
      "nota": "Swagger da API de emissao em ambiente de testes."
    },
    {
      "nome": "ADN Contribuintes - Swagger producao",
      "url": "https://adn.nfse.gov.br/contribuintes/docs/index.html",
      "nota": "Swagger da API de Distribuicao dos Contribuintes."
    },
    {
      "nome": "ADN Contribuintes - Swagger producao restrita",
      "url": "https://adn.producaorestrita.nfse.gov.br/contribuintes/docs/index.html",
      "nota": "Swagger da API de Distribuicao dos Contribuintes em testes."
    }
  ],
  "correcoes_navegador_2026_12_03": [
    "listaSubMenu.aspx?Id=VOYEgBgD3iU= NAO e lista de webservices: e o submenu 'Outros DF-e' (NF3e, NF-e ABI, NFAg, NFCom, NFGas).",
    "listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE= e lista 'Manuais' (11 manuais); principal: Manual de Orientacao do Contribuinte, 26/06/2025.",
    "Schemas XML (tipoConteudo=BMPFMBoln3w=): 134 pacotes. Versao corrente confirmada: Pacote de Liberacao Nº 010h v1.03, 13/11/2026, download https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo= . Anteriores: 010g v1.02 (10/10/2026), 010f v1.01 (04/09/2026). Em teste: 011a a 011k v1.00 (10/11/2026). PL_010h v1.03 NAO esta mais 'a confirmar'.",
    "webservices.aspx (Relacao de Servicos Web): so producao, 15 autorizadores, 96 linhas, tudo 4.00 exceto AN DistribuicaoDFe 1.00. 7 servicos padrao; excecoes: SVAN e SVC-AN com 6 (sem ConsultaCadastro), SVC-RS com 5 (sem Inutilizacao e sem ConsultaCadastro), AN com 2 (DistribuicaoDFe https://www1.nfe.fazenda.gov.br/NFeDistribuicaoDFe/NFeDistribuicaoDFe.asmx e RecepcaoEvento https://www.nfe.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx).",
    "dfe-portal.svrs.rs.gov.br/Nfe/Servicos: producao + homologacao, 12 autorizadores x 2 ambientes, 160 linhas. WSDL = URL + ?wsdl. ConsultaCadastro ausente para AM, MG e SVAN nos dois ambientes, e ausente para RS/SVRS em homologacao (presente em producao em https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx)."
  ],
  "schemas_pl": {
    "corrente": {
      "pacote": "010h",
      "versao": "1.03",
      "data": "13/11/2026",
      "download": "https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo=",
      "status": "confirmado via navegador 03/12/2026"
    },
    "anteriores": [
      {
        "pacote": "010g",
        "versao": "1.02",
        "data": "10/10/2026"
      },
      {
        "pacote": "010f",
        "versao": "1.01",
        "data": "04/09/2026"
      }
    ],
    "em_teste": [
      {
        "pacote": "011a a 011k",
        "versao": "1.00",
        "data": "10/11/2026",
        "status": "em teste, nao usar em producao"
      }
    ],
    "total_pacotes_listados": 134,
    "manual_principal": {
      "nome": "Manual de Orientacao do Contribuinte",
      "data": "26/06/2025",
      "lista": "https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE="
    }
  },
  "nfe": {
    "modelo": "55",
    "versao": "4.00",
    "protocolo": "SOAP 1.2 (WSDL, .asmx)",
    "servicos": [
      {
        "servico": "NFeAutorizacao",
        "tag": "NfeAutorizacao",
        "method": "nfeAutorizacaoLote",
        "operation": "NFeAutorizacao4",
        "versao": "4.00",
        "descricao": "Autorizacao de lote de NF-e/NFC-e (envio sincrono ou assincrono, indSinc)."
      },
      {
        "servico": "NFeRetAutorizacao",
        "tag": "NfeRetAutorizacao",
        "method": "nfeRetAutorizacaoLote",
        "operation": "NFeRetAutorizacao4",
        "versao": "4.00",
        "descricao": "Retorno da autorizacao de lote (consulta por recibo)."
      },
      {
        "servico": "NFeConsultaProtocolo",
        "tag": "NfeConsultaProtocolo",
        "method": "nfeConsultaNF",
        "operation": "NFeConsultaProtocolo4",
        "versao": "4.00",
        "descricao": "Consulta de NF-e/NFC-e por chave de acesso (protocolo)."
      },
      {
        "servico": "NFeInutilizacao",
        "tag": "NfeInutilizacao",
        "method": "nfeInutilizacaoNF",
        "operation": "NFeInutilizacao4",
        "versao": "4.00",
        "descricao": "Inutilizacao de numeracao de NF-e/NFC-e."
      },
      {
        "servico": "NFeStatusServico",
        "tag": "NfeStatusServico",
        "method": "nfeStatusServicoNF",
        "operation": "NFeStatusServico4",
        "versao": "4.00",
        "descricao": "Consulta do status do servico da SEFAZ autorizadora."
      },
      {
        "servico": "NFeConsultaCadastro",
        "tag": "NfeConsultaCadastro",
        "method": "consultaCadastro",
        "operation": "CadConsultaCadastro4",
        "versao": "2.00",
        "descricao": "Consulta de cadastro de contribuinte (CNPJ/CPF/IE). Nem todos os autorizadores oferecem."
      },
      {
        "servico": "NFeRecepcaoEvento",
        "tag": "RecepcaoEvento",
        "method": "nfeRecepcaoEvento",
        "operation": "NFeRecepcaoEvento4",
        "versao": "1.00",
        "descricao": "Recepcao de eventos (cancelamento, CC-e, manifestacao, EPEC)."
      }
    ],
    "servicos_extras_an": [
      {
        "servico": "NFeDistribuicaoDFe",
        "tag": "NfeDistribuicaoDFe",
        "method": "nfeDistDFeInteresse",
        "operation": "NFeDistribuicaoDFe",
        "versao": "1.01",
        "descricao": "Distribuicao de DF-e por NSU/chave (Ambiente Nacional). Versao 1.00 na lista webservices.aspx do portal; 1.01 no wsnfe do sped-nfe — divergencia anotada, conferir no WSDL."
      },
      {
        "servico": "NFeConsultaDest",
        "tag": "NfeConsultaDest",
        "method": "nfeConsultaNFDest",
        "operation": "NfeConsultaDest",
        "versao": "1.01",
        "descricao": "Consulta de NF-e destinadas (Ambiente Nacional)."
      },
      {
        "servico": "NFeDownloadNF",
        "tag": "NfeDownloadNF",
        "method": "nfeDownloadNF",
        "operation": "NfeDownloadNF",
        "versao": "4.00",
        "descricao": "Download de NF-e (Ambiente Nacional)."
      },
      {
        "servico": "RecepcaoEPEC",
        "tag": "RecepcaoEPEC",
        "method": "nfeRecepcaoEvento",
        "operation": "RecepcaoEvento",
        "versao": "4.00",
        "descricao": "Recepcao de EPEC - Evento Previo de Emissao em Contingencia (Ambiente Nacional)."
      }
    ],
    "excecoes_contagem_servicos": {
      "padrao": "7 servicos",
      "SVAN": "6 (sem NFeConsultaCadastro)",
      "SVC-AN": "6 (sem NFeConsultaCadastro)",
      "SVC-RS": "5 (sem NFeInutilizacao e sem NFeConsultaCadastro)",
      "AN": "2 na lista webservices.aspx do portal (NFeDistribuicaoDFe e NFeRecepcaoEvento); no wsnfe do sped-nfe o AN traz 5 entradas (inclui NFeConsultaDest, NFeDownloadNF e RecepcaoEPEC)"
    },
    "consulta_cadastro_ausente": {
      "nota": "Conforme portal SVRS (navegador, 03/12/2026): ConsultaCadastro ausente para AM, MG e SVAN nos dois ambientes, e ausente para RS/SVRS em homologacao (presente em producao). No wsnfe do sped-nfe essas entradas existem mas com URL vazia — tratadas aqui como null.",
      "am_ambientes": [
        "homologacao",
        "producao"
      ],
      "mg_ambientes": [
        "homologacao",
        "producao"
      ],
      "svan_ambientes": [
        "homologacao",
        "producao"
      ],
      "rs_svrs_ambientes": [
        "homologacao"
      ]
    },
    "uf_para_autorizador": {
      "AC": "SVRS",
      "AL": "SVRS",
      "AM": "AM",
      "AN": "AN",
      "AP": "SVRS",
      "BA": "BA",
      "CE": "SVRS",
      "DF": "SVRS",
      "ES": "SVRS",
      "GO": "GO",
      "MA": "SVAN",
      "MG": "MG",
      "MS": "MS",
      "MT": "MT",
      "PA": "SVRS",
      "PB": "SVRS",
      "PE": "PE",
      "PI": "SVRS",
      "PR": "PR",
      "RJ": "SVRS",
      "RN": "SVRS",
      "RO": "SVRS",
      "RR": "SVRS",
      "RS": "RS",
      "SC": "SVRS",
      "SE": "SVRS",
      "SP": "SP",
      "TO": "SVRS",
      "SVAN": "SVAN",
      "SVRS": "SVRS",
      "SVCAN": "SVCAN",
      "SVCRS": "SVCRS"
    },
    "autorizadores": {
      "AM": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://homnfe.sefaz.am.gov.br/services2/services/NfeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://homnfe.sefaz.am.gov.br/services2/services/NfeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://homnfe.sefaz.am.gov.br/services2/services/NfeConsulta4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://homnfe.sefaz.am.gov.br/services2/services/NfeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://homnfe.sefaz.am.gov.br/services2/services/NfeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://homnfe.sefaz.am.gov.br/services2/services/RecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": null
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.sefaz.am.gov.br/services2/services/NfeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.am.gov.br/services2/services/NfeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.sefaz.am.gov.br/services2/services/NfeConsulta4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.am.gov.br/services2/services/NfeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.am.gov.br/services2/services/NfeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.sefaz.am.gov.br/services2/services/RecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": null
          }
        }
      },
      "AN": {
        "homologacao": {
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://hom1.nfe.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx"
          },
          "NfeDistribuicaoDFe": {
            "method": "nfeDistDFeInteresse",
            "operation": "NFeDistribuicaoDFe",
            "version": "1.01",
            "url": "https://hom1.nfe.fazenda.gov.br/NFeDistribuicaoDFe/NFeDistribuicaoDFe.asmx"
          },
          "NfeConsultaDest": {
            "method": "nfeConsultaNFDest",
            "operation": "NfeConsultaDest",
            "version": "1.01",
            "url": "https://hom.nfe.fazenda.gov.br/NFeConsultaDest/NFeConsultaDest.asmx"
          },
          "NfeDownloadNF": {
            "method": "nfeDownloadNF",
            "operation": "NfeDownloadNF",
            "version": "4.00",
            "url": "https://hom.nfe.fazenda.gov.br/NfeDownloadNF/NfeDownloadNF.asmx"
          },
          "RecepcaoEPEC": {
            "method": "nfeRecepcaoEvento",
            "operation": "RecepcaoEvento",
            "version": "4.00",
            "url": "https://hom.nfe.fazenda.gov.br/RecepcaoEvento/RecepcaoEvento.asmx"
          }
        },
        "producao": {
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://www.nfe.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx"
          },
          "NfeDistribuicaoDFe": {
            "method": "nfeDistDFeInteresse",
            "operation": "NFeDistribuicaoDFe",
            "version": "1.01",
            "url": "https://www1.nfe.fazenda.gov.br/NFeDistribuicaoDFe/NFeDistribuicaoDFe.asmx"
          },
          "NfeConsultaDest": {
            "method": "nfeConsultaNFDest",
            "operation": "NfeConsultaDest",
            "version": "1.01",
            "url": "https://www.nfe.fazenda.gov.br/NFeConsultaDest/NFeConsultaDest.asmx"
          },
          "NfeDownloadNF": {
            "method": "nfeDownloadNF",
            "operation": "NfeDownloadNF",
            "version": "4.00",
            "url": "https://www.nfe.fazenda.gov.br/NfeDownloadNF/NfeDownloadNF.asmx"
          },
          "RecepcaoEPEC": {
            "method": "nfeRecepcaoEvento",
            "operation": "RecepcaoEvento",
            "version": "4.00",
            "url": "https://www.nfe.fazenda.gov.br/RecepcaoEvento/RecepcaoEvento.asmx"
          }
        }
      },
      "BA": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://hnfe.sefaz.ba.gov.br/webservices/NFeStatusServico4/NFeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://hnfe.sefaz.ba.gov.br/webservices/NFeAutorizacao4/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://hnfe.sefaz.ba.gov.br/webservices/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://hnfe.sefaz.ba.gov.br/webservices/NFeInutilizacao4/NFeInutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://hnfe.sefaz.ba.gov.br/webservices/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://hnfe.sefaz.ba.gov.br/webservices/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://hnfe.sefaz.ba.gov.br/webservices/CadConsultaCadastro4/CadConsultaCadastro4.asmx"
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.sefaz.ba.gov.br/webservices/NFeStatusServico4/NFeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.ba.gov.br/webservices/NFeAutorizacao4/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.sefaz.ba.gov.br/webservices/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.ba.gov.br/webservices/NFeInutilizacao4/NFeInutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.ba.gov.br/webservices/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.sefaz.ba.gov.br/webservices/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://nfe.sefaz.ba.gov.br/webservices/CadConsultaCadastro4/CadConsultaCadastro4.asmx"
          }
        }
      },
      "GO": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/CadConsultaCadastro4"
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/CadConsultaCadastro4"
          }
        }
      },
      "MG": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeConsultaProtocolo4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://hnfe.fazenda.mg.gov.br/nfe2/services/NFeRecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://hnfe.fazenda.mg.gov.br/nfe2/services/CadConsultaCadastro4"
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.fazenda.mg.gov.br/nfe2/services/NFeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.fazenda.mg.gov.br/nfe2/services/NFeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.fazenda.mg.gov.br/nfe2/services/NFeConsultaProtocolo4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.fazenda.mg.gov.br/nfe2/services/NFeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.fazenda.mg.gov.br/nfe2/services/NFeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.fazenda.mg.gov.br/nfe2/services/NFeRecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://nfe.fazenda.mg.gov.br/nfe2/services/CadConsultaCadastro4"
          }
        }
      },
      "MS": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://hom.nfe.sefaz.ms.gov.br/ws/NFeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://hom.nfe.sefaz.ms.gov.br/ws/NFeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://hom.nfe.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://hom.nfe.sefaz.ms.gov.br/ws/NFeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://hom.nfe.sefaz.ms.gov.br/ws/NFeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://hom.nfe.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://hom.nfe.sefaz.ms.gov.br/ws/CadConsultaCadastro4"
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.sefaz.ms.gov.br/ws/NFeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.ms.gov.br/ws/NFeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.ms.gov.br/ws/NFeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.ms.gov.br/ws/NFeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://nfe.sefaz.ms.gov.br/ws/CadConsultaCadastro4"
          }
        }
      },
      "MT": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeConsulta4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfews/v2/services/NfeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfews/v2/services/RecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfews/v2/services/CadConsultaCadastro4"
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeConsulta4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.mt.gov.br/nfews/v2/services/NfeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.sefaz.mt.gov.br/nfews/v2/services/RecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://nfe.sefaz.mt.gov.br/nfews/v2/services/CadConsultaCadastro4"
          }
        }
      },
      "PE": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeConsultaProtocolo4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/NFeRecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://nfehomolog.sefaz.pe.gov.br/nfe-service/services/CadConsultaCadastro4"
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeConsultaProtocolo4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.sefaz.pe.gov.br/nfe-service/services/NFeRecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://nfe.sefaz.pe.gov.br/nfe-service/services/CadConsultaCadastro4"
          }
        }
      },
      "PR": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeConsultaProtocolo4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacao",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://homologacao.nfe.sefa.pr.gov.br/nfe/NFeRecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://homologacao.nfe.sefa.pr.gov.br/nfe/CadConsultaCadastro4"
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.sefa.pr.gov.br/nfe/NFeStatusServico4"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefa.pr.gov.br/nfe/NFeAutorizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.sefa.pr.gov.br/nfe/NFeConsultaProtocolo4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.sefa.pr.gov.br/nfe/NFeInutilizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacao",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefa.pr.gov.br/nfe/NFeRetAutorizacao4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.sefa.pr.gov.br/nfe/NFeRecepcaoEvento4"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://nfe.sefa.pr.gov.br/nfe/CadConsultaCadastro4"
          }
        }
      },
      "RS": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe-homologacao.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx"
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx"
          }
        }
      },
      "SP": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://homologacao.nfe.fazenda.sp.gov.br/ws/nfestatusservico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeautorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeconsultaprotocolo4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfe.fazenda.sp.gov.br/ws/nfeinutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfe.fazenda.sp.gov.br/ws/nferetautorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://homologacao.nfe.fazenda.sp.gov.br/ws/nferecepcaoevento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://homologacao.nfe.fazenda.sp.gov.br/ws/cadconsultacadastro4.asmx"
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.fazenda.sp.gov.br/ws/nfestatusservico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.fazenda.sp.gov.br/ws/nfeautorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.fazenda.sp.gov.br/ws/nfeconsultaprotocolo4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.fazenda.sp.gov.br/ws/nfeinutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.fazenda.sp.gov.br/ws/nferetautorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.fazenda.sp.gov.br/ws/nferecepcaoevento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://nfe.fazenda.sp.gov.br/ws/cadconsultacadastro4.asmx"
          }
        }
      },
      "SVAN": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": null
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": null
          }
        }
      },
      "SVRS": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://cad-homologacao.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx"
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx"
          }
        }
      },
      "SVCAN": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": null
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": null
          }
        }
      },
      "SVCRS": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": null
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx"
          }
        }
      },
      "SVC-AN": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://hom.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": null
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeStatusServico4/NFeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeAutorizacao4/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeConsultaProtocolo4/NFeConsultaProtocolo4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeInutilizacao4/NFeInutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeRetAutorizacao4/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://www.sefazvirtual.fazenda.gov.br/NFeRecepcaoEvento4/NFeRecepcaoEvento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": null
          }
        }
      },
      "SVC-RS": {
        "homologacao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": null
          }
        },
        "producao": {
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfe.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          },
          "NfeConsultaCadastro": {
            "method": "consultaCadastro4",
            "operation": "CadConsultaCadastro4",
            "version": "2.00",
            "url": "https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx"
          }
        }
      }
    },
    "total_urls_modelo_55": 224,
    "eventos": [
      {
        "codigo": "110110",
        "nome": "Carta de Correcao Eletronica (CC-e)",
        "descricao": "Corrige dados da NF-e sem alterar valores fiscais."
      },
      {
        "codigo": "110111",
        "nome": "Cancelamento de NF-e",
        "descricao": "Cancela NF-e autorizada (prazo legal)."
      },
      {
        "codigo": "210200",
        "nome": "Manifestacao do Destinatario - Ciencia da Emissao",
        "descricao": "Destinatario declara ciencia da emissao."
      },
      {
        "codigo": "210210",
        "nome": "Manifestacao do Destinatario - Confirmacao da Operacao",
        "descricao": "Destinatario confirma a operacao."
      },
      {
        "codigo": "210220",
        "nome": "Manifestacao do Destinatario - Desconhecimento da Operacao",
        "descricao": "Destinatario desconhece a operacao."
      },
      {
        "codigo": "210240",
        "nome": "Manifestacao do Destinatario - Operacao nao Realizada",
        "descricao": "Destinatario declara operacao nao realizada."
      },
      {
        "codigo": "110140",
        "nome": "EPEC - Evento Previo de Emissao em Contingencia",
        "descricao": "Evento previo em contingencia (via AN/RecepcaoEPEC)."
      }
    ]
  },
  "nfce": {
    "modelo": "65",
    "versao": "4.00",
    "protocolo": "SOAP 1.2 (WSDL, .asmx)",
    "servicos": [
      {
        "servico": "NFeAutorizacao",
        "tag": "NfeAutorizacao",
        "method": "nfeAutorizacaoLote",
        "operation": "NFeAutorizacao4",
        "versao": "4.00",
        "descricao": "Autorizacao de lote de NF-e/NFC-e (envio sincrono ou assincrono, indSinc)."
      },
      {
        "servico": "NFeRetAutorizacao",
        "tag": "NfeRetAutorizacao",
        "method": "nfeRetAutorizacaoLote",
        "operation": "NFeRetAutorizacao4",
        "versao": "4.00",
        "descricao": "Retorno da autorizacao de lote (consulta por recibo)."
      },
      {
        "servico": "NFeConsultaProtocolo",
        "tag": "NfeConsultaProtocolo",
        "method": "nfeConsultaNF",
        "operation": "NFeConsultaProtocolo4",
        "versao": "4.00",
        "descricao": "Consulta de NF-e/NFC-e por chave de acesso (protocolo)."
      },
      {
        "servico": "NFeInutilizacao",
        "tag": "NfeInutilizacao",
        "method": "nfeInutilizacaoNF",
        "operation": "NFeInutilizacao4",
        "versao": "4.00",
        "descricao": "Inutilizacao de numeracao de NF-e/NFC-e."
      },
      {
        "servico": "NFeStatusServico",
        "tag": "NfeStatusServico",
        "method": "nfeStatusServicoNF",
        "operation": "NFeStatusServico4",
        "versao": "4.00",
        "descricao": "Consulta do status do servico da SEFAZ autorizadora."
      },
      {
        "servico": "NFeConsultaCadastro",
        "tag": "NfeConsultaCadastro",
        "method": "consultaCadastro",
        "operation": "CadConsultaCadastro4",
        "versao": "2.00",
        "descricao": "Consulta de cadastro de contribuinte (CNPJ/CPF/IE). Nem todos os autorizadores oferecem."
      },
      {
        "servico": "NFeRecepcaoEvento",
        "tag": "RecepcaoEvento",
        "method": "nfeRecepcaoEvento",
        "operation": "NFeRecepcaoEvento4",
        "versao": "1.00",
        "descricao": "Recepcao de eventos (cancelamento, CC-e, manifestacao, EPEC)."
      }
    ],
    "uf_para_autorizador": {
      "AC": "SVRS",
      "AL": "SVRS",
      "AM": "AM",
      "AP": "SVRS",
      "BA": "SVRS",
      "CE": "SVRS",
      "DF": "SVRS",
      "ES": "SVRS",
      "GO": "GO",
      "MA": "SVRS",
      "MG": "MG",
      "MS": "MS",
      "MT": "MT",
      "PA": "SVRS",
      "PB": "SVRS",
      "PE": "SVRS",
      "PI": "SVRS",
      "PR": "PR",
      "RJ": "SVRS",
      "RN": "SVRS",
      "RO": "SVRS",
      "RR": "SVRS",
      "RS": "RS",
      "SC": "SVRS",
      "SE": "SVRS",
      "SP": "SP",
      "TO": "SVRS",
      "SVRS": "SVRS"
    },
    "autorizadores": {
      "AC": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://www.hml.sefaznet.ac.gov.br/nfce/qrcode"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.sefaznet.ac.gov.br/nfce/qrcode"
          }
        }
      },
      "AL": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://nfce.sefaz.al.gov.br/QRCode/consultarNFCe.jsp"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://nfce.sefaz.al.gov.br/QRCode/consultarNFCe.jsp"
          }
        }
      },
      "AM": {
        "homologacao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeConsulta4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://homnfce.sefaz.am.gov.br/nfce-services/services/NfeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://homnfce.sefaz.am.gov.br/nfce-services/services/RecepcaoEvento4"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "https://sistemas.sefaz.am.gov.br/nfceweb-hom/consultarNFCe.jsp"
          },
          "CscNFCe": {
            "method": "admCscNFCe",
            "operation": "CscNFCe",
            "version": "1.00",
            "url": "https://homnfce.sefaz.am.gov.br/nfce-services/services/CscNFCe"
          }
        },
        "producao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.sefaz.am.gov.br/nfce-services/services/NfeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.sefaz.am.gov.br/nfce-services/services/NfeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfce.sefaz.am.gov.br/nfce-services/services/NfeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfce.sefaz.am.gov.br/nfce-services/services/NfeConsulta4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfce.sefaz.am.gov.br/nfce-services/services/NfeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfce.sefaz.am.gov.br/nfce-services/services/RecepcaoEvento4"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "https://sistemas.sefaz.am.gov.br/nfceweb/consultarNFCe.jsp"
          },
          "CscNFCe": {
            "method": "admCscNFCe",
            "operation": "CscNFCe",
            "version": "1.00",
            "url": "https://nfce.sefaz.am.gov.br/nfce-services/services/CscNFCe"
          }
        }
      },
      "AP": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "https://www.sefaz.ap.gov.br/nfcehml/nfce.php"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "https://www.sefaz.ap.gov.br/nfce/nfcep.php"
          }
        }
      },
      "BA": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://hnfe.sefaz.ba.gov.br/servicos/nfce/qrcode.aspx"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://nfe.sefaz.ba.gov.br/servicos/nfce/qrcode.aspx"
          }
        }
      },
      "CE": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://nfceh.sefaz.ce.gov.br/pages/ShowNFCe.html"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://nfce.sefaz.ce.gov.br/pages/ShowNFCe.html"
          }
        }
      },
      "ES": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://homologacao.sefaz.es.gov.br/ConsultaNFCe/qrcode.aspx"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://app.sefaz.es.gov.br/ConsultaNFCe/qrcode.aspx"
          }
        }
      },
      "DF": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://dec.fazenda.df.gov.br/ConsultarNFCe.aspx"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.fazenda.df.gov.br/nfce/qrcode"
          }
        }
      },
      "GO": {
        "homologacao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento",
            "version": "1.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4"
          },
          "CscNFCe": {
            "method": "admCscNFCe",
            "operation": "CscNFCe",
            "version": "1.00",
            "url": "https://homolog.sefaz.go.gov.br/nfe/services/v2/CscNFCe"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "https://nfewebhomolog.sefaz.go.gov.br/nfeweb/sites/nfce/danfeNFCe"
          }
        },
        "producao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeConsultaProtocolo4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento",
            "version": "1.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/NFeRecepcaoEvento4"
          },
          "CscNFCe": {
            "method": "admCscNFCe",
            "operation": "CscNFCe",
            "version": "1.00",
            "url": "https://nfe.sefaz.go.gov.br/nfe/services/v2/CscNFCe"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "https://nfeweb.sefaz.go.gov.br/nfeweb/sites/nfce/danfeNFCe"
          }
        }
      },
      "MA": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://www.hom.nfce.sefaz.ma.gov.br/portal/consultarNFCe.jsp"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.nfce.sefaz.ma.gov.br/portal/consultarNFCe.jsp"
          }
        }
      },
      "MG": {
        "homologacao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://hnfce.fazenda.mg.gov.br/nfce/services/NFeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://hnfce.fazenda.mg.gov.br/nfce/services/NFeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://hnfce.fazenda.mg.gov.br/nfce/services/NFeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://hnfce.fazenda.mg.gov.br/nfce/services/NFeConsultaProtocolo4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://hnfce.fazenda.mg.gov.br/nfce/services/NFeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://hnfce.fazenda.mg.gov.br/nfce/services/NFeRecepcaoEvento4"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "https://portalsped.fazenda.mg.gov.br/portalnfce/sistema/qrcode.xhtml"
          }
        },
        "producao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.fazenda.mg.gov.br/nfce/services/NFeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.fazenda.mg.gov.br/nfce/services/NFeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfce.fazenda.mg.gov.br/nfce/services/NFeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfce.fazenda.mg.gov.br/nfce/services/NFeConsultaProtocolo4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfce.fazenda.mg.gov.br/nfce/services/NFeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfce.fazenda.mg.gov.br/nfce/services/NFeRecepcaoEvento4"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "https://portalsped.fazenda.mg.gov.br/portalnfce/sistema/qrcode.xhtml"
          }
        }
      },
      "MT": {
        "homologacao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeConsulta4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfcews/services/NfeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://homologacao.sefaz.mt.gov.br/nfcews/services/RecepcaoEvento4"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://homologacao.sefaz.mt.gov.br/nfce/consultanfce"
          }
        },
        "producao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.sefaz.mt.gov.br/nfcews/services/NfeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.sefaz.mt.gov.br/nfcews/services/NfeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfce.sefaz.mt.gov.br/nfcews/services/NfeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfce.sefaz.mt.gov.br/nfcews/services/NfeConsulta4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfce.sefaz.mt.gov.br/nfcews/services/NfeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfce.sefaz.mt.gov.br/nfcews/services/RecepcaoEvento4"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.sefaz.mt.gov.br/nfce/consultanfce"
          }
        }
      },
      "MS": {
        "homologacao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://hom.nfce.sefaz.ms.gov.br/ws/NFeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://hom.nfce.sefaz.ms.gov.br/ws/NFeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://hom.nfce.sefaz.ms.gov.br/ws/NFeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://hom.nfce.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://hom.nfce.sefaz.ms.gov.br/ws/NFeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://hom.nfce.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://www.dfe.ms.gov.br/nfce/qrcode"
          }
        },
        "producao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.sefaz.ms.gov.br/ws/NFeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.sefaz.ms.gov.br/ws/NFeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfce.sefaz.ms.gov.br/ws/NFeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfce.sefaz.ms.gov.br/ws/NFeConsultaProtocolo4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfce.sefaz.ms.gov.br/ws/NFeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfce.sefaz.ms.gov.br/ws/NFeRecepcaoEvento4"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.dfe.ms.gov.br/nfce/qrcode"
          }
        }
      },
      "PA": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "https://appnfc.sefa.pa.gov.br/portal-homologacao/view/consultas/nfce/nfceForm.seam"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "https://appnfc.sefa.pa.gov.br/portal/view/consultas/nfce/nfceForm.seam"
          }
        }
      },
      "PB": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://www.sefaz.pb.gov.br/nfcehom"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.sefaz.pb.gov.br/nfce"
          }
        }
      },
      "PE": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://nfcehomolog.sefaz.pe.gov.br/nfce/consulta"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://nfce.sefaz.pe.gov.br/nfce/consulta"
          }
        }
      },
      "PI": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://www.sefaz.pi.gov.br/nfce/qrcode"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.sefaz.pi.gov.br/nfce/qrcode"
          }
        }
      },
      "PR": {
        "homologacao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeConsultaProtocolo4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento",
            "version": "1.00",
            "url": "https://homologacao.nfce.sefa.pr.gov.br/nfce/NFeRecepcaoEvento4"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://www.fazenda.pr.gov.br/nfce/qrcode"
          }
        },
        "producao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.sefa.pr.gov.br/nfce/NFeAutorizacao4"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacao",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.sefa.pr.gov.br/nfce/NFeRetAutorizacao4"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfce.sefa.pr.gov.br/nfce/NFeInutilizacao4"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfce.sefa.pr.gov.br/nfce/NFeConsultaProtocolo4"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfce.sefa.pr.gov.br/nfce/NFeStatusServico4"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento",
            "version": "1.00",
            "url": "https://nfce.sefa.pr.gov.br/nfce/NFeRecepcaoEvento4"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.fazenda.pr.gov.br/nfce/qrcode"
          }
        }
      },
      "RJ": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://www4.fazenda.rj.gov.br/consultaNFCe/QRCode"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "https://consultadfe.fazenda.rj.gov.br/consultaNFCe/QRCode"
          }
        }
      },
      "RN": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://hom.nfce.set.rn.gov.br/consultarNFCe.aspx"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://nfce.set.rn.gov.br/consultarNFCe.aspx"
          }
        }
      },
      "RO": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://www.nfce.sefin.ro.gov.br/consultanfce/consulta.jsp"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.nfce.sefin.ro.gov.br/consultanfce/consulta.jsp"
          }
        }
      },
      "RR": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://200.174.88.103:8080/nfce/servlet/qrcode"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "https://www.sefaz.rr.gov.br/servlet/qrcode"
          }
        }
      },
      "RS": {
        "homologacao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfce-homologacao.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfce-homologacao.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfce-homologacao.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "https://www.sefaz.rs.gov.br/NFCE/NFCE-COM.aspx"
          }
        },
        "producao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.sefazrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.sefazrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfce.sefazrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfce.sefazrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfce.sefazrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfce.sefazrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "https://www.sefaz.rs.gov.br/NFCE/NFCE-COM.aspx"
          }
        }
      },
      "SC": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "https://hom.sat.sef.sc.gov.br/nfce/consulta"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "https://sat.sef.sc.gov.br/nfce/consulta"
          }
        }
      },
      "SE": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://www.hom.nfe.se.gov.br/nfce/qrcode"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.nfce.se.gov.br/nfce/qrcode"
          }
        }
      },
      "SP": {
        "homologacao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeAutorizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeRetAutorizacao4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeInutilizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeConsultaProtocolo4.asmx"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeStatusServico4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://homologacao.nfce.fazenda.sp.gov.br/ws/NFeRecepcaoEvento4.asmx"
          },
          "RecepcaoEPEC": {
            "method": "nfeRecepcaoEvento",
            "operation": "RecepcaoEvento",
            "version": "4.00",
            "url": "https://homologacao.nfce.epec.fazenda.sp.gov.br/EPECws/RecepcaoEPEC.asmx"
          },
          "EPECStatusServico": {
            "method": "nfeStatusServicoNF2",
            "operation": "NfeStatusServico2",
            "version": "4.00",
            "url": "https://homologacao.nfce.epec.fazenda.sp.gov.br/EPECws/EPECStatusServico.asmx"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "https://www.homologacao.nfce.fazenda.sp.gov.br/qrcode"
          }
        },
        "producao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.fazenda.sp.gov.br/ws/NFeAutorizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.fazenda.sp.gov.br/ws/NFeRetAutorizacao4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfce.fazenda.sp.gov.br/ws/NFeInutilizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfce.fazenda.sp.gov.br/ws/NFeConsultaProtocolo4.asmx"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfce.fazenda.sp.gov.br/ws/NFeStatusServico4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfce.fazenda.sp.gov.br/ws/NFeRecepcaoEvento4.asmx"
          },
          "RecepcaoEPEC": {
            "method": "nfeRecepcaoEvento",
            "operation": "RecepcaoEvento",
            "version": "1.00",
            "url": "https://nfce.epec.fazenda.sp.gov.br/EPECws/RecepcaoEPEC.asmx"
          },
          "EPECStatusServico": {
            "method": "nfeStatusServicoNF2",
            "operation": "NfeStatusServico2",
            "version": "4.00",
            "url": "https://nfce.epec.fazenda.sp.gov.br/EPECws/EPECStatusServico.asmx"
          },
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "https://www.nfce.fazenda.sp.gov.br/qrcode"
          }
        }
      },
      "TO": {
        "homologacao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "300",
            "url": "http://homologacao.sefaz.to.gov.br/nfce/qrcode"
          }
        },
        "producao": {
          "NfeConsultaQR": {
            "method": "QR-CODE",
            "operation": "NfeConsultaQR",
            "version": "200",
            "url": "http://www.sefaz.to.gov.br/nfce/qrcode"
          }
        }
      },
      "SVRS": {
        "homologacao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfce-homologacao.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfce-homologacao.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfce-homologacao.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfce-homologacao.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfce-homologacao.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfce-homologacao.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          }
        },
        "producao": {
          "NfeAutorizacao": {
            "method": "nfeAutorizacaoLote",
            "operation": "NFeAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.svrs.rs.gov.br/ws/NfeAutorizacao/NFeAutorizacao4.asmx"
          },
          "NfeRetAutorizacao": {
            "method": "nfeRetAutorizacaoLote",
            "operation": "NFeRetAutorizacao4",
            "version": "4.00",
            "url": "https://nfce.svrs.rs.gov.br/ws/NfeRetAutorizacao/NFeRetAutorizacao4.asmx"
          },
          "NfeInutilizacao": {
            "method": "nfeInutilizacaoNF",
            "operation": "NFeInutilizacao4",
            "version": "4.00",
            "url": "https://nfce.svrs.rs.gov.br/ws/nfeinutilizacao/nfeinutilizacao4.asmx"
          },
          "NfeConsultaProtocolo": {
            "method": "nfeConsultaNF",
            "operation": "NFeConsultaProtocolo4",
            "version": "4.00",
            "url": "https://nfce.svrs.rs.gov.br/ws/NfeConsulta/NfeConsulta4.asmx"
          },
          "NfeStatusServico": {
            "method": "nfeStatusServicoNF",
            "operation": "NFeStatusServico4",
            "version": "4.00",
            "url": "https://nfce.svrs.rs.gov.br/ws/NfeStatusServico/NfeStatusServico4.asmx"
          },
          "RecepcaoEvento": {
            "method": "nfeRecepcaoEvento",
            "operation": "NFeRecepcaoEvento4",
            "version": "1.00",
            "url": "https://nfce.svrs.rs.gov.br/ws/recepcaoevento/recepcaoevento4.asmx"
          }
        }
      }
    },
    "total_urls_modelo_65": 170,
    "observacao": "NFC-e usa os mesmos 7 servicos; inclui ainda NfeConsultaQR (consulta por QR Code) e CscNFCe (administracao do CSC/token) em alguns autorizadores, presentes no wsnfe do sped-nfe."
  },
  "nfse_nacional": {
    "protocolo": "REST + mTLS (certificado ICP-Brasil A1 ou A3), DPS em XML assinado (XMLDSig), compactado em GZip e codificado em Base64; envelopes de mensagem em JSON",
    "sefin": {
      "nome": "SEFIN Nacional (emissao)",
      "producao": "https://sefin.nfse.gov.br/SefinNacional",
      "producao_restrita": "https://sefin.producaorestrita.nfse.gov.br/SefinNacional",
      "swagger_producao": "https://sefin.nfse.gov.br/SefinNacional/docs/index",
      "swagger_producao_restrita": "https://sefin.producaorestrita.nfse.gov.br/API/SefinNacional/docs/index"
    },
    "adn": {
      "nome": "ADN - Ambiente de Dados Nacional (distribuicao, parametros, DANFSe)",
      "producao": "https://adn.nfse.gov.br",
      "producao_restrita": "https://adn.producaorestrita.nfse.gov.br",
      "contribuintes_producao": "https://adn.nfse.gov.br/contribuintes",
      "contribuintes_producao_restrita": "https://adn.producaorestrita.nfse.gov.br/contribuintes",
      "swagger_contribuintes_producao": "https://adn.nfse.gov.br/contribuintes/docs/index.html",
      "swagger_contribuintes_producao_restrita": "https://adn.producaorestrita.nfse.gov.br/contribuintes/docs/index.html",
      "parametrizacao_base": "https://adn.nfse.gov.br/parametrizacao",
      "danfse_base": "https://adn.nfse.gov.br/danfse"
    },
    "endpoints": [
      {
        "metodo": "POST",
        "path": "/nfse",
        "base": "sefin",
        "descricao": "Geracao sincrona de NFS-e a partir da DPS (recepciona DPS, valida regras de negocio, devolve NFS-e ou rejeicao).",
        "manual": "Manual do Emissor Publico (API) v1.2, out/2025"
      },
      {
        "metodo": "GET",
        "path": "/nfse/{chaveAcesso}",
        "base": "sefin",
        "descricao": "Consulta NFS-e pela chave de acesso (50 posicoes)."
      },
      {
        "metodo": "GET",
        "path": "/dps/{id}",
        "base": "sefin",
        "descricao": "Recupera a chave de acesso da NFS-e a partir do identificador da DPS (IBGE municipio 7 + tipo inscricao 1 + inscricao 14 + serie 5 + numero 15). So vale para DPS emitida pelo Sistema Nacional."
      },
      {
        "metodo": "HEAD",
        "path": "/dps/{id}",
        "base": "sefin",
        "descricao": "Informa se ja existe nota gerada para aquela DPS (sem devolver a chave)."
      },
      {
        "metodo": "POST",
        "path": "/nfse/{chaveAcesso}/eventos",
        "base": "sefin",
        "descricao": "Registra um evento vinculado a NFS-e (cancelamento, analise fiscal, etc.)."
      },
      {
        "metodo": "GET",
        "path": "/nfse/{chaveAcesso}/eventos",
        "base": "sefin",
        "descricao": "Lista eventos vinculados a NFS-e pela chave de acesso."
      },
      {
        "metodo": "GET",
        "path": "/nfse/{chaveAcesso}/eventos/{tipoEvento}",
        "base": "sefin",
        "descricao": "Lista eventos de um tipo vinculados a NFS-e."
      },
      {
        "metodo": "GET",
        "path": "/nfse/{chaveAcesso}/eventos/{tipoEvento}/{numSeqEvento}",
        "base": "sefin",
        "descricao": "Consulta um evento especifico por tipo e sequencial."
      },
      {
        "metodo": "GET",
        "path": "/parametros_municipais/{codigoMunicipio}/convenio",
        "base": "sefin/adn",
        "descricao": "Consulta os parametros do convenio de um municipio. (Parametros municipais migraram da SEFIN para o ADN: adn.nfse.gov.br/parametrizacao — conferir no Swagger.)"
      },
      {
        "metodo": "GET",
        "path": "/parametros_municipais/{codigoMunicipio}/{codigoServico}",
        "base": "sefin/adn",
        "descricao": "Parametros/aliquota de um municipio por codigo de servico."
      },
      {
        "metodo": "GET",
        "path": "/parametros_municipais/{codigoMunicipio}/{cpfCnpj}",
        "base": "sefin/adn",
        "descricao": "Parametros/beneficios de um municipio por contribuinte (CPF/CNPJ)."
      },
      {
        "metodo": "GET",
        "path": "/contribuintes/DFe/{NSU}",
        "base": "adn_contribuintes",
        "descricao": "Distribuicao de DF-e por NSU (emitente, tomador ou intermediario). Guia APIs do ADN v1.0, 12/02/2026. Forma equivalente no Swagger: GET /DFe/{NSU} sob a base /contribuintes."
      },
      {
        "metodo": "GET",
        "path": "/contribuintes/NFSe/{chaveAcesso}/Eventos",
        "base": "adn_contribuintes",
        "descricao": "Eventos vinculados a uma NFS-e pela chave de acesso (ADN)."
      }
    ],
    "eventos": [
      {
        "codigo": "101101",
        "nome": "Cancelamento de NFS-e",
        "descricao": "Cancela NFS-e emitida."
      },
      {
        "codigo": "101103",
        "nome": "Analise fiscal de NFS-e",
        "descricao": "Evento de analise fiscal."
      },
      {
        "codigo": "outros (ex.: 105102 e seguintes)",
        "nome": "Eventos de credito/debito/apuracao",
        "descricao": "Nao confirmados nesta sessao; conferir no Swagger da SEFIN (inf_ped_reg: e101101, e105102, e101103, e105104, e105105, e202201...)."
      }
    ],
    "danfse": {
      "status": "API de geracao de DANFSe suspensa em 03/08/2026 (NT 008/2026 v1.02, 14/07/2026). O DANFSe passou a ser gerado localmente pelo sistema emissor, no leiaute nacional da NT 008."
    }
  },
  "auth": {
    "nfe_nfce": {
      "tipo": "SOAP 1.2 + mTLS",
      "certificado": "Certificado digital ICP-Brasil A1 (arquivo .pfx/.p12 com senha). A3 (token/cartao) nao e suportado diretamente pelas libs (sped-nfe, NFeWizard) — exige middleware do fornecedor do token.",
      "oauth": null,
      "api_key": null,
      "observacao": "Nao ha OAuth nem API key na NF-e/NFC-e. A autenticacao e o certificado digital na conexao TLS mutua + assinatura XMLDSig do XML."
    },
    "nfse_nacional": {
      "tipo": "REST + mTLS",
      "certificado": "Certificado ICP-Brasil A1 ou A3, com CNPJ ou CPF do titular.",
      "oauth": null,
      "api_key": null,
      "observacao": "DPS em XML assinado, compactado em GZip e codificado em Base64. Sem OAuth/API key."
    }
  },
  "alertas": [
    {
      "id": "SVC-AN-descontinuada",
      "texto": "SVC-AN (SVCAN) em producao descontinuada em 11/02/2025; usar SVAN como contingencia. URLs SVC-AN mantidas neste pacote apenas para homologacao/referencia historica — NAO usar em producao.",
      "severidade": "alta"
    },
    {
      "id": "DANFSe-suspenso",
      "texto": "API de DANFSe suspensa em 03/08/2026 (NT 008/2026). Gerar o DANFSe localmente.",
      "severidade": "alta"
    },
    {
      "id": "NT-2023-002-fim-servicos",
      "texto": "NT 2023.002 anuncia o fim de NFeRetAutorizacao e NFeInutilizacao (migracao para autorizacao sincrona e novos fluxos). Acompanhar o cronograma da NT antes de remover o uso desses servicos.",
      "severidade": "media"
    },
    {
      "id": "PL-010h-confirmado",
      "texto": "Pacote de Liberacao Nº 010h v1.03 (13/11/2026) e a versao corrente de schemas, confirmada via navegador em 03/12/2026. O alerta anterior ('PL_010h a confirmar') esta RESOLVIDO.",
      "severidade": "info"
    },
    {
      "id": "homologacao-primeiro",
      "texto": "Sempre testar em homologacao (tpAmb=2) antes de producao (tpAmb=1). Nota em homologacao nao tem valor fiscal.",
      "severidade": "alta"
    },
    {
      "id": "consulta-cadastro-ausente",
      "texto": "NFeConsultaCadastro nao existe para AM, MG e SVAN (ambos os ambientes) nem para RS/SVRS em homologacao. Nao chamar esse servico nesses casos.",
      "severidade": "media"
    },
    {
      "id": "simples-nacional-nfse",
      "texto": "Desde 01/11/2026, ME e EPP do Simples Nacional emitem NFS-e pelo Emissor Nacional (Res. CGSN 191/2026).",
      "severidade": "info"
    }
  ],
  "divergencias": [
    "Versoes de libs: sped-nfe 5.2.11 e NFeWizard 2.0.0 (relatorios recebidos) vs. checagem ao vivo em 03/12/2026 (VERSION.txt 5.0.x-dev; package.json na main 0.1.2; npm.io 1.1.5 / metricas 2.10.0). Usar a versao instalada via composer/npm e conferir o changelog; nao fixar versao sem verificar.",
    "NFeDistribuicaoDFe: versao 1.00 na lista webservices.aspx do portal vs. 1.01 no wsnfe do sped-nfe. Conferir no WSDL.",
    "AN na lista do portal: 2 servicos; no wsnfe do sped-nfe: 5 entradas. A lista do portal (webservices.aspx) e so producao e pode omitir servicos do AN.",
    "ADN contribuintes: GET /contribuintes/DFe/{NSU} (forma da missao) vs. GET /DFe/{NSU} sob base /contribuintes (forma do Guia ADN). Sao a mesma rota; conferir no Swagger.",
    "Comandos CLI do nfse-emissor-go (emitir/consultar/cancelar): constam do relatorio recebido, mas o README na branch main retornou 404 nesta sessao — a confirmar no repositorio.",
    "ConsultaCadastro em SVRS-homologacao: o wsnfe do sped-nfe traz URL (https://cad-homologacao.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx), mas o portal SVRS (navegador, 03/12/2026) indica o servico como ausente em homologacao. O MCP resolve_endpoint devolve a URL do wsnfe COM aviso de divergencia — conferir no portal SVRS antes de usar.",
    "Schemas PL_010h v1.03: pendencia RESOLVIDA pelo navegador em 03/12/2026 (confirmado). Resta pendente apenas a leitura dos schemas em si (arquivo .zip do pacote), que exige download via navegador — o script baixa apenas os indices/listas, nao o conteudo do pacote."
  ],
  "pendencias_navegador": [
    "Download e leitura do conteudo do Pacote de Liberacao 010h v1.03 (schemas XSD) — o navegador confirmou a existencia e o link, mas o conteudo do .zip nao foi inspecionado nesta sessao. Para completar: baixar https://www.nfe.fazenda.gov.br/portal/exibirArquivo.aspx?conteudo=YhWikFoTxUo= e re-rodar scripts/collect_endpoints.py com os XSDs."
  ]
}""")



JANEIRO_2027 = {
  "aviso": "Cronograma da Reforma Tributaria do Consumo (LC 214/2025). Datas e obrigacoes mudam por ato conjunto e nota tecnica: re-rodar --check-updates semanalmente. Nada aqui substitui a leitura do ato/nota tecnica aplicavel.",
  "bases_legais": [
    "Lei Complementar 214/2025 (reforma tributaria do consumo; art. 60 obriga DF-e com IBS/CBS; art. 112 dos regulamentos)",
    "Ato Conjunto RFB/CGIBS 4/2026, de 30/07/2026 (cronograma original de obrigatoriedade)",
    "Ato Conjunto RFB/CGIBS 7/2026, de 11/11/2026, publicado no DOU de 13/11/2026 (altera o Ato 4/2026)",
    "Resolucao CGSN 190/2026 e Resolucao CGSN 191/2026 (Simples Nacional no Emissor Nacional)",
    "Ato Tecnico Conjunto RFB/CGIBS 10/2026 (NTs 2026.005 a 2026.008, pacote PL_010h)",
    "NT 2023.002 (fim da NF-e/NFC-e assincrona e fim da inutilizacao)"
  ],
  "fontes_verificacao": [
    "https://cgibs.gov.br/upload/arquivos/202611/13061456-ato-conjunto-7-rfb-cgibs-alteracao-ato-4.pdf",
    "https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w=",
    "https://dfe-portal.svrs.rs.gov.br/Nfe/Servicos"
  ],
  "aliquotas": {
    "teste_2026": {
      "ibs": "0,1%",
      "cbs": "0,9%",
      "nota": "Aliquotas de teste em 2026 (LC 214/2025, arts. 343 e 346). Em 2026 nao ha recolhimento efetivo para quem cumpre as obrigacoes acessorias (art. 348, paragrafo 1)."
    },
    "ibs_2027_2028": "0,1%",
    "cbs_2027": "a_confirmar",
    "cbs_2027_aviso": "ALIQUOTA DA CBS EM 2027 A FIXAR PELO SENADO ATE 15/12/2026. NAO TRAVAR VALOR NESTE PACOTE: campo 'cbs_2027' = 'a_confirmar'. Re-rodar --check-updates apos a definicao e atualizar este campo."
  },
  "marcos": [
    {
      "data": "03/08/2026",
      "titulo": "NF-e/NFC-e com IBS/CBS (regime normal / Lucro Presumido e Real)",
      "detalhe": "Destaque de IBS/CBS obrigatorio na NF-e e NFC-e desde 03/08/2026 (Ato 4/2026)."
    },
    {
      "data": "01/09/2023",
      "titulo": "MEI so pelo Emissor Nacional (NFS-e)",
      "detalhe": "MEI emite NFS-e somente pelo Emissor Nacional desde 01/09/2023."
    },
    {
      "data": "01/10/2026",
      "titulo": "NFS-e geral com IBS/CBS",
      "detalhe": "NFS-e dos servicos em geral (lista LC 116/2003) com IBS/CBS desde 01/10/2026."
    },
    {
      "data": "01/11/2026",
      "titulo": "ME/EPP do Simples so pelo Emissor Nacional (NFS-e)",
      "detalhe": "ME e EPP do Simples Nacional emitem NFS-e somente pelo Emissor Nacional (Res. CGSN 191/2026). A competencia e a chave da NFS-e, nao a data de digitacao."
    },
    {
      "data": "16/11/2026",
      "titulo": "Producao: NT 2025.002-RTC (v1.50/v1.52/v1.53) e NT 2026.007",
      "detalhe": "Aviso SVRS de 12/11/2026 manteve 16/11/2026 para a NT 2025.002-RTC e para a NT 2026.007 (NF-e mod. 55 sem IE, via SVRS)."
    },
    {
      "data": "01/12/2026",
      "titulo": "Restante dos documentos com IBS/CBS (regime normal)",
      "detalhe": "Demais DF-e com IBS/CBS desde 01/12/2026, exceto os casos adiados pelo Ato 7/2026 para 01/01/2027 e 01/03/2027."
    },
    {
      "data": "14/12/2026",
      "titulo": "Producao: NTs 2026.005, 2026.006 e 2026.008 (PL_010h)",
      "detalhe": "Aviso SVRS de 12/11/2026 adiou de 16/11 para 14/12/2026 a producao das NTs 2026.005, 2026.006 v1.01 e 2026.008 v1.00/v1.01."
    },
    {
      "data": "01/01/2027",
      "titulo": "CBS passa a ser cobrada de verdade; PIS/Cofins acabam (Lucro Presumido/Real e Regime Normal)",
      "detalhe": "A partir de 01/01/2027 a CBS e cobrada efetivamente e o PIS/Cofins se encerram para Lucro Presumido/Real e Regime Normal. IBS continua 0,1% em 2027-2028."
    },
    {
      "data": "01/01/2027",
      "titulo": "NFS-e do Simples com IBS/CBS",
      "detalhe": "NFS-e do Simples Nacional com IBS/CBS desde 01/01/2027 (hipoteses das alineas 'd' a 'h' do inciso III do Ato 7/2026)."
    },
    {
      "data": "01/01/2027",
      "titulo": "NFS-e: bens imateriais, condominios e locacoes",
      "detalhe": "NFS-e de bens imateriais, cobranca condominial e locacoes/cessoes/arrendamentos de bens moveis e imoveis desde 01/01/2027. Tambem: pessoa fisica contribuinte de IBS/CBS, NFAg e NFGas."
    },
    {
      "data": "02/02/2027",
      "titulo": "Imposto Seletivo comeca (so alguns produtos)",
      "detalhe": "Inicio do Imposto Seletivo em 02/02/2027, restrito a alguns produtos. Escopo exato a confirmar no regulamento do IS."
    },
    {
      "data": "01/03/2027",
      "titulo": "NF-e e NFC-e do Simples na venda de mercadorias com IBS/CBS",
      "detalhe": "Adiado de 01/01/2027 para 01/03/2027 pelo Ato 7/2026. Inclui demais documentos e hipoteses das alineas 'a' a 'c' do Simples."
    },
    {
      "data": "01/03/2027",
      "titulo": "NFS-e de plataformas digitais, software, streaming e transporte coletivo municipal",
      "detalhe": "Plataformas digitais (art. 22, paragrafo 1, LC 214/2025), servicos dos subitens 1.03 (processamento/hospedagem), 1.05 (licenciamento de programas) e 1.09 (conteudo pela internet/streaming) da LC 116/2003, e transporte coletivo municipal (subitem 16.01)."
    },
    {
      "data": "01/03/2027",
      "titulo": "NF-e ABI e BP-e (metro/aereo)",
      "detalhe": "NF-e de Alienacao de Bens Imoveis (modelo 77) e BP-e no transporte semiurbano/metropolitano e aereo desde 01/03/2027."
    }
  ],
  "cronograma_anterior_resumo": [
    "NF-e/NFC-e com IBS/CBS desde 03/08/2026 (regime normal)",
    "NFS-e geral com IBS/CBS desde 01/10/2026",
    "Restante dos DF-e desde 01/12/2026",
    "Aliquota de teste em 2026: IBS 0,1% + CBS 0,9%"
  ],
  "nts_pl_010h": [
    {
      "nt": "2026.005",
      "titulo": "Simples Nacional na Reforma Tributaria",
      "campos": [
        "tpRegimeIBSCBS",
        "cAtivSN",
        "gTribSN"
      ],
      "evento": "412140",
      "producao": "14/12/2026",
      "nota": "Evento 412140 conforme exigencia recebida; confirmar o codigo no texto da NT antes de implementar."
    },
    {
      "nt": "2026.006",
      "titulo": "Split Payment - vinculacao DF-e/pagamento",
      "campos": [
        "grupo YC"
      ],
      "evento": "110300 Vinculacao Pagamento (conforme exigencia recebida; confirmar o codigo no texto da NT)",
      "producao": "14/12/2026",
      "nota": "Esquema em producao em 14/12/2026, uso facultativo; vigencia efetiva do Split Payment em 2027. Nao ha retencao/exigencia operacional em 2026."
    },
    {
      "nt": "2026.007",
      "titulo": "NF-e modelo 55 sem IE (contribuinte exclusivo de IBS/CBS)",
      "campos": [
        "validacao LCC-RFB e CCC"
      ],
      "evento": None,
      "producao": "16/11/2026",
      "nota": "Emissao exclusiva via SVRS. Nao se aplica a NFC-e. DIVERGENCIA: a exigencia recebida dizia 'producao 14/12/2026 (exceto 006 em 16/11/2026)'; o aviso SVRS de 12/11/2026 (confirmado em pesquisa) manteve 16/11/2026 para a NT 2026.007 e adiou 005/006/008 para 14/12/2026. Vale a data do aviso SVRS."
    },
    {
      "nt": "2026.008",
      "titulo": "Valor liquido do produto",
      "campos": [
        "vUnComLiq",
        "vProdLiq",
        "vProdLiqTot"
      ],
      "evento": None,
      "producao": "14/12/2026",
      "nota": "Muda a composicao de vProd vs vItem. NT 2026.004 v1.01 leva o valor liquido a CT-e, BP-e, NF3e, NFAg, NFCom e NFGas (producao 14/12/2026)."
    }
  ],
  "nfse_nacional_regras": [
    "MEI so emite pelo Emissor Nacional desde 01/09/2023.",
    "ME/EPP do Simples Nacional so emitem pelo Emissor Nacional desde 01/11/2026 (Res. CGSN 191/2026).",
    "A competencia da NFS-e e a chave, nao a data de digitacao.",
    "NFS-e do Simples com IBS/CBS desde 01/01/2027; demais hipoteses do Simples desde 01/03/2027."
  ],
  "divergencias_janeiro_2027": [
    "NT 2026.006 vs 2026.007: a exigencia recebida atribuia 16/11/2026 a '006'; o aviso SVRS de 12/11/2026 (pesquisa de 03/12/2026) indica 16/11/2026 para a NT 2026.007 e 14/12/2026 para 005/006/008. Este pacote segue o aviso SVRS e marca a divergencia.",
    "Evento 110300 (NT 2026.006) e evento 412140 (NT 2026.005): codigos conforme a exigencia recebida; confirmar no texto oficial de cada NT antes de implementar.",
    "Imposto Seletivo em 02/02/2027 ('so alguns produtos'): data e escopo conforme a exigencia recebida; nao verificados de forma independente nesta sessao.",
    "Aliquota da CBS em 2027: a_confirmar (Senado ate 15/12/2026). Qualquer valor circulando antes disso e especulacao."
  ]
}

COBERTURA_NACIONAL = {
  "autorizadores_obrigatorios": [
    "AM",
    "BA",
    "GO",
    "MG",
    "MS",
    "MT",
    "PE",
    "PR",
    "RS",
    "SP",
    "SVAN",
    "SVRS",
    "SVC-AN",
    "SVC-RS",
    "AN"
  ],
  "ambientes": [
    "producao",
    "homologacao"
  ],
  "portal_webservices_producao_linhas": 96,
  "portal_webservices_autorizadores": 15,
  "svrs_portal_linhas": 160,
  "svrs_portal_descricao": "12 autorizadores x 2 ambientes (producao + homologacao)",
  "wsnfe_modelo_55_urls": 224,
  "wsnfe_modelo_65_urls": 170,
  "wsnfe_modelo_55_urls_unicas": 323,
  "nota_contagem": "O portal webservices.aspx lista 96 linhas em producao. O wsnfe do sped-nfe traz 224 entradas no modelo 55 (producao + homologacao), porque inclui aliases SVC-AN/SVC-RS, servicos extras do AN (DistribuicaoDFe, ConsultaDest, DownloadNF, RecepcaoEPEC) e os dois ambientes. URLs unicas (55 + 65, sem duplicar alias): 323.",
  "excecoes": {
    "NFeConsultaCadastro_ausente": [
      "AM (ambos os ambientes)",
      "MG (ambos os ambientes)",
      "SVAN (ambos os ambientes)",
      "RS/SVRS (somente homologacao; presente em producao)"
    ],
    "NFeInutilizacao_ausente": [
      "SVC-RS (ambos os ambientes)"
    ],
    "servicos_por_autorizador": {
      "padrao": 7,
      "SVAN": 6,
      "SVC-AN": 6,
      "SVC-RS": 5,
      "AN_portal": 2
    }
  },
  "nfse_nacional": {
    "sefin_endpoints": 8,
    "adn_endpoints": 2,
    "parametrizacao_endpoints": 3,
    "total_endpoints_rest": 13,
    "bases": [
      "sefin_producao",
      "sefin_producao_restrita",
      "adn_producao",
      "adn_producao_restrita"
    ]
  }
}

SCHEMAS_PAGE_URL = "https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w="
PL_LOCAL = {"pacote": "010h", "versao": "1.03", "data": "13/11/2026"}

def parse_wsnfe(xml_text):
    """Parseia um wsnfe_*.xml -> {autorizador: {ambiente: {tag: {...}}}}."""
    root = ET.fromstring(xml_text)
    out = {}
    for uf in root.findall("UF"):
        sigla = uf.findtext("sigla")
        out[sigla] = {}
        for env in ("homologacao", "producao"):
            el = uf.find(env)
            if el is None:
                continue
            out[sigla][env] = {}
            for svc in el:
                out[sigla][env][svc.tag] = {
                    "method": svc.get("method"),
                    "operation": svc.get("operation"),
                    "version": svc.get("version"),
                    "url": (svc.text or "").strip() or None,
                }
    return out


def with_aliases(d):
    out = dict(d)
    for alias, sigla in ALIASES.items():
        if sigla in d:
            out[alias] = d[sigla]
    return out


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "fiscal-nfe-nfse-collector/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def build_online():
    """Baixa as fontes e reconstrói o consolidado sobre o snapshot embutido."""
    data = copy.deepcopy(EMBEDDED)
    mod55 = with_aliases(parse_wsnfe(fetch(WSNFE_55_URL)))
    mod65 = with_aliases(parse_wsnfe(fetch(WSNFE_65_URL)))
    uf_map = json.loads(fetch(AUTORIZADORES_URL))
    data["nfe"]["autorizadores"] = mod55
    data["nfe"]["uf_para_autorizador"] = uf_map["55"]
    data["nfce"]["autorizadores"] = mod65
    data["nfce"]["uf_para_autorizador"] = uf_map["65"]

    def count_urls(d):
        return sum(1 for v in d.values() for env in v.values()
                   for s in env.values() if s.get("url"))
    data["nfe"]["total_urls_modelo_55"] = count_urls(mod55)
    data["nfce"]["total_urls_modelo_65"] = count_urls(mod65)
    data["gerado_em"] = date.today().isoformat()
    data["status_verificacao"] = (
        "Regenerado em modo --online a partir das fontes oficiais "
        "(wsnfe_4.00_mod55.xml, wsnfe_4.00_mod65.xml, autorizadores.json). "
        "Demais secoes (NFS-e, alertas, correcoes do navegador) mantidas do snapshot embutido."
    )
    # Tentativa best-effort na pagina SVRS (HTML, so para registro de disponibilidade)
    try:
        html = fetch(SVRS_URL)
        data.setdefault("checagem_online", {})["svrs_pagina_bytes"] = len(html)
        data["checagem_online"]["svrs_pagina_ok"] = "svrs.rs.gov.br" in html
    except Exception as exc:  # noqa: BLE001 - rede pode falhar; nao aborta a geracao
        data.setdefault("checagem_online", {})["svrs_pagina_ok"] = False
        data["checagem_online"]["svrs_pagina_erro"] = str(exc)
    return data


def render_endpoints_md(data):
    """Gera docs/ENDPOINTS.md a partir do consolidado."""
    lines = []
    lines.append("# Endpoints NF-e / NFC-e / NFS-e Nacional")
    lines.append("")
    lines.append(f"Gerado em: {data.get('gerado_em')} | Pacote fiscal-nfe-nfse v{data.get('versao_pacote')} | NF-e versao {data.get('nfe_versao')}")
    lines.append("")
    lines.append("> Somente leitura/informacao. Nenhum endpoint aqui transmite nota fiscal.")
    lines.append("> Sempre testar em homologacao (tpAmb=2) antes de producao (tpAmb=1).")
    lines.append("")
    lines.append("## Status de verificacao")
    lines.append("")
    lines.append(data.get("status_verificacao", ""))
    lines.append("")
    lines.append("## Correcoes do navegador (03/12/2026, Chrome, so leitura)")
    lines.append("")
    for c in data.get("correcoes_navegador_2026_12_03", []):
        lines.append(f"- {c}")
    lines.append("")
    lines.append("## Schemas XML (PL)")
    lines.append("")
    pl = data.get("schemas_pl", {})
    corrente = pl.get("corrente", {})
    lines.append(f"- **Corrente (confirmada): Pacote de Liberacao Nº {corrente.get('pacote')} v{corrente.get('versao')}, {corrente.get('data')}** — download: {corrente.get('download')}")
    for ant in pl.get("anteriores", []):
        lines.append(f"- Anterior: {ant.get('pacote')} v{ant.get('versao')}, {ant.get('data')}")
    for t in pl.get("em_teste", []):
        lines.append(f"- Em teste: {t.get('pacote')} v{t.get('versao')}, {t.get('data')} — {t.get('status')}")
    lines.append(f"- Total de pacotes listados no portal: {pl.get('total_pacotes_listados')}")
    lines.append(f"- Manual principal: {pl.get('manual_principal', {}).get('nome')}, {pl.get('manual_principal', {}).get('data')}")
    lines.append("")
    lines.append("## Alertas")
    lines.append("")
    for a in data.get("alertas", []):
        lines.append(f"- **[{a.get('severidade')}] {a.get('id')}**: {a.get('texto')}")
    lines.append("")
    lines.append("## NF-e modelo 55 — servicos (7)")
    lines.append("")
    lines.append("| Servico | Metodo SOAP | Operacao | Versao | Descricao |")
    lines.append("|---|---|---|---|---|")
    for s in data["nfe"]["servicos"]:
        lines.append(f"| {s['servico']} | {s['method']} | {s['operation']} | {s['versao']} | {s['descricao']} |")
    lines.append("")
    lines.append("Servicos extras do Ambiente Nacional (AN): DistribuicaoDFe (1.01 no wsnfe / 1.00 no portal — divergencia anotada), ConsultaDest, DownloadNF, RecepcaoEPEC (EPEC, evento 110140).")
    lines.append("")
    lines.append("Contagem de servicos por autorizador (portal webservices.aspx): padrao 7; SVAN e SVC-AN 6 (sem ConsultaCadastro); SVC-RS 5 (sem Inutilizacao e sem ConsultaCadastro); AN 2 na lista do portal (DistribuicaoDFe e RecepcaoEvento).")
    lines.append("")
    lines.append("ConsultaCadastro ausente para AM, MG e SVAN (ambos os ambientes) e para RS/SVRS em homologacao (presente em producao em https://cad.svrs.rs.gov.br/ws/cadconsultacadastro/cadconsultacadastro4.asmx). No wsnfe essas entradas existem com URL vazia (null neste pacote).")
    lines.append("")
    lines.append("## NF-e modelo 55 — URLs por autorizador")
    lines.append("")
    lines.append("WSDL = URL + `?wsdl`. `null` = servico nao oferecido por esse autorizador/ambiente.")
    lines.append("")
    for auth in sorted(data["nfe"]["autorizadores"]):
        lines.append(f"### {auth}")
        lines.append("")
        for env in ("producao", "homologacao"):
            lines.append(f"**{env}**")
            lines.append("")
            lines.append("| Servico | URL |")
            lines.append("|---|---|")
            for tag, info in sorted(data["nfe"]["autorizadores"][auth].get(env, {}).items()):
                lines.append(f"| {tag} ({info.get('version')}) | {info.get('url') or 'null'} |")
            lines.append("")
    lines.append("## NFC-e modelo 65 — URLs por autorizador")
    lines.append("")
    lines.append("Mesmos 7 servicos da NF-e. Total de URLs (mod65): "
                 f"{data['nfce'].get('total_urls_modelo_65')}. "
                 "Alguns autorizadores trazem ainda NfeConsultaQR e CscNFCe (ver data/endpoints.json).")
    lines.append("")
    for auth in sorted(data["nfce"]["autorizadores"]):
        lines.append(f"### {auth}")
        lines.append("")
        for env in ("producao", "homologacao"):
            lines.append(f"**{env}**: " + "; ".join(
                f"{tag}={info.get('url') or 'null'}"
                for tag, info in sorted(data["nfce"]["autorizadores"][auth].get(env, {}).items())))
            lines.append("")
    lines.append("## Eventos NF-e")
    lines.append("")
    for ev in data["nfe"]["eventos"]:
        lines.append(f"- **{ev['codigo']}** {ev['nome']}: {ev['descricao']}")
    lines.append("")
    lines.append("## NFS-e Nacional — API REST")
    lines.append("")
    nfse = data["nfse_nacional"]
    lines.append(f"- SEFIN producao: {nfse['sefin']['producao']}")
    lines.append(f"- SEFIN producao restrita (testes): {nfse['sefin']['producao_restrita']}")
    lines.append(f"- ADN producao: {nfse['adn']['producao']}")
    lines.append(f"- ADN producao restrita: {nfse['adn']['producao_restrita']}")
    lines.append(f"- ADN contribuintes producao: {nfse['adn']['contribuintes_producao']}")
    lines.append("")
    lines.append("| Metodo | Path | Base | Descricao |")
    lines.append("|---|---|---|---|")
    for ep in nfse["endpoints"]:
        lines.append(f"| {ep['metodo']} | `{ep['path']}` | {ep['base']} | {ep['descricao']} |")
    lines.append("")
    lines.append("Eventos NFS-e: 101101 cancelamento; 101103 analise fiscal. Outros (105102 e seguintes) a confirmar no Swagger da SEFIN.")
    lines.append("")
    lines.append(f"DANFSe: {nfse['danfse']['status']}")
    lines.append("")
    lines.append("## Autenticacao")
    lines.append("")
    lines.append(f"- NF-e/NFC-e: {data['auth']['nfe_nfce']['tipo']} — {data['auth']['nfe_nfce']['certificado']} OAuth: nao ha. API key: nao ha.")
    lines.append(f"- NFS-e Nacional: {data['auth']['nfse_nacional']['tipo']} — {data['auth']['nfse_nacional']['certificado']} OAuth: nao ha. API key: nao ha.")
    lines.append("")
    lines.append("## Divergencias (nao inventar: conferir na fonte antes de usar)")
    lines.append("")
    for d in data.get("divergencias", []):
        lines.append(f"- {d}")
    lines.append("")
    lines.append("## Pendencias (navegador)")
    lines.append("")
    for p in data.get("pendencias_navegador", []):
        lines.append(f"- {p}")
    lines.append("")
    lines.append("## Fontes (URLs verbatim)")
    lines.append("")
    for f in data.get("fontes", []):
        lines.append(f"- **{f['nome']}** — {f['url']} — {f.get('nota', '')}")
    lines.append("")
    return "\n".join(lines)


def check_urls(data, timeout=10):
    """HEAD em cada URL (sem certificado, sem transmitir nota). Retorna lista de resultados."""
    urls = set()
    for modelo in ("nfe", "nfce"):
        for auth, envs in data[modelo]["autorizadores"].items():
            for env, svcs in envs.items():
                for tag, info in svcs.items():
                    if info.get("url"):
                        urls.add(info["url"])
    for base in (data["nfse_nacional"]["sefin"]["producao"],
                 data["nfse_nacional"]["sefin"]["producao_restrita"],
                 data["nfse_nacional"]["adn"]["producao"],
                 data["nfse_nacional"]["adn"]["producao_restrita"]):
        urls.add(base)
    results = []
    for url in sorted(urls):
        try:
            req = urllib.request.Request(url, method="HEAD",
                                         headers={"User-Agent": "fiscal-nfe-nfse-check/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                results.append({"url": url, "status": resp.status, "ok": 200 <= resp.status < 400})
        except urllib.error.HTTPError as exc:
            # 4xx/5xx em HEAD sem certificado e esperado em muitos endpoints SOAP/mTLS;
            # registra o codigo em vez de tratar como 'URL inexistente'.
            results.append({"url": url, "status": exc.code, "ok": False,
                            "nota": "HTTPError em HEAD sem certificado — nao prova que a URL esta errada"})
        except Exception as exc:  # noqa: BLE001
            results.append({"url": url, "status": None, "ok": False, "nota": str(exc)})
    return results



def render_janeiro_md(data):
    """Gera docs/JANEIRO-2027.md a partir do consolidado."""
    j = data["janeiro_2027"]
    lines = []
    lines.append("# Janeiro/2027 — Reforma Tributaria (IBS/CBS) na NF-e / NFC-e / NFS-e")
    lines.append("")
    lines.append("> " + j["aviso"])
    lines.append("")
    lines.append("## Bases legais")
    lines.append("")
    for b in j["bases_legais"]:
        lines.append(f"- {b}")
    lines.append("")
    lines.append("## Aliquotas")
    lines.append("")
    lines.append(f"- Teste 2026: IBS {j['aliquotas']['teste_2026']['ibs']} + CBS {j['aliquotas']['teste_2026']['cbs']} — {j['aliquotas']['teste_2026']['nota']}")
    lines.append(f"- IBS 2027-2028: {j['aliquotas']['ibs_2027_2028']}")
    lines.append(f"- **CBS 2027: {j['aliquotas']['cbs_2027']}** — {j['aliquotas']['cbs_2027_aviso']}")
    lines.append("")
    lines.append("## Marcos")
    lines.append("")
    lines.append("| Data | Marco | Detalhe |")
    lines.append("|---|---|---|")
    for m in j["marcos"]:
        lines.append(f"| {m['data']} | {m['titulo']} | {m['detalhe']} |")
    lines.append("")
    lines.append("## NTs do PL 010h v1.03")
    lines.append("")
    for nt in j["nts_pl_010h"]:
        lines.append(f"- **NT {nt['nt']}** — {nt['titulo']} — producao {nt['producao']} — campos: {', '.join(nt['campos'])}"
                     + (f" — evento: {nt['evento']}" if nt.get("evento") else "") + f" — {nt['nota']}")
    lines.append("")
    lines.append("## NFS-e Nacional — regras")
    lines.append("")
    for r in j["nfse_nacional_regras"]:
        lines.append(f"- {r}")
    lines.append("")
    lines.append("## Cronograma anterior (resumo)")
    lines.append("")
    for c in j["cronograma_anterior_resumo"]:
        lines.append(f"- {c}")
    lines.append("")
    lines.append("## Divergencias de janeiro/2027 (conferir na fonte)")
    lines.append("")
    for d in j["divergencias_janeiro_2027"]:
        lines.append(f"- {d}")
    lines.append("")
    lines.append("## Fontes de verificacao")
    lines.append("")
    for f in j["fontes_verificacao"]:
        lines.append(f"- {f}")
    lines.append("")
    return "\n".join(lines)


def render_updates_md(check):
    lines = []
    lines.append("# Atualizacoes — ultimo check")
    lines.append("")
    lines.append(f"Data do check: {check.get('data')}")
    lines.append(f"Status: **{check.get('nivel', 'UNKNOWN')}**")
    lines.append(f"PL local: {check.get('pl_local', {}).get('pacote')} v{check.get('pl_local', {}).get('versao')} ({check.get('pl_local', {}).get('data')})")
    lines.append(f"PL visto no portal: {check.get('pl_visto') or 'nao detectado'}")
    lines.append("")
    for s in check.get("sinais", []):
        lines.append(f"- {s}")
    lines.append("")
    lines.append("## Como funciona")
    lines.append("")
    lines.append("O check compara a versao local (PL_010h v1.03, 13/11/2026) com a pagina de "
                 "Schemas XML do portal e com o portal SVRS. Retorna WARNING quando houver PL novo "
                 "(010i+, ou 011a-011k saindo de 'em teste'), NT nova, ou mudanca de URL. "
                 "Nao transmite nota fiscal nenhuma.")
    lines.append("")
    lines.append("Rode semanalmente (ver README.md, secao 'Vigiar atualizacoes'):")
    lines.append("")
    lines.append("    python3 scripts/collect_endpoints.py --check-updates")
    lines.append("")
    return "\n".join(lines)


def check_updates(live=True):
    """Compara o PL local com o portal. Retorna dict serializavel (e grava last_check).

    Delega para scripts/local/monitorar.py (P1, hash SHA-256 de 29 fontes
    oficiais, snapshots.json + changes.json). Mantido aqui para compatibilidade
    com scripts/collect_endpoints.py --check-updates e com a Skill.
    """
    sys.path.insert(0, str(ROOT / "scripts" / "local"))
    from monitorar import rodar as _rodar_monitor  # noqa: E402
    return _rodar_monitor(online=live)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Coletor de endpoints NF-e/NFC-e/NFS-e Nacional")
    ap.add_argument("--offline", action="store_true", help="Gera a partir dos dados embutidos (padrao)")
    ap.add_argument("--online", action="store_true", help="Baixa as fontes oficiais e regenera")
    ap.add_argument("--check", action="store_true", help="Valida URLs com HEAD (sem transmitir nota)")
    ap.add_argument("--check-updates", action="store_true", help="Compara PL local com o portal e grava data/last_check.json + docs/UPDATES.md")
    ap.add_argument("--out", default=None, help="Diretorio de saida (padrao: raiz do pacote)")
    args = ap.parse_args(argv)
    out_root = Path(args.out) if args.out else ROOT
    (out_root / "data").mkdir(parents=True, exist_ok=True)
    (out_root / "docs").mkdir(parents=True, exist_ok=True)

    if args.online:
        data = build_online()
    else:
        data = copy.deepcopy(EMBEDDED)

    json_path = out_root / "data" / "endpoints.json"
    md_path = out_root / "docs" / "ENDPOINTS.md"
    data["janeiro_2027"] = JANEIRO_2027
    data["cobertura_nacional"] = COBERTURA_NACIONAL
    json_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path.write_text(render_endpoints_md(data), encoding="utf-8")
    jan_path = out_root / "docs" / "JANEIRO-2027.md"
    jan_path.write_text(render_janeiro_md(data), encoding="utf-8")
    print(f"OK: {jan_path}")

    n55 = data["nfe"].get("total_urls_modelo_55")
    n65 = data["nfce"].get("total_urls_modelo_65")
    print(f"OK: {json_path} ({n55} URLs modelo 55 + {n65} URLs modelo 65)")
    print(f"OK: {md_path}")

    if args.check_updates:
        check = check_updates(live=True)
        print(f"CHECK-UPDATES: nivel={check['nivel']} pl_visto={check.get('pl_visto')}")
        for s in check["sinais"]:
            print(f"  - {s}")
        print(f"OK: {out_root / 'data' / 'last_check.json'}")
        print(f"OK: {out_root / 'docs' / 'UPDATES.md'}")

    if args.check:
        results = check_urls(data)
        ok = sum(1 for r in results if r["ok"])
        print(f"CHECK: {ok}/{len(results)} URLs responderam 2xx/3xx ao HEAD sem certificado.")
        print("CHECK: HEAD sem certificado/mTLS nao valida endpoint SOAP/REST — "
              "401/403/405/500 sao esperados; o objetivo e detectar URL morta/DNS.")
        for r in results:
            if not r["ok"]:
                print(f"  [{r.get('status')}] {r['url']} {r.get('nota', '')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
