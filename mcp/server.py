#!/usr/bin/env python3
"""Servidor MCP (Model Context Protocol) — NF-e / NFC-e / NFS-e Nacional.

FRONTEIRA DE SEGREDOS (v1.4.0): a IA / o MCP NUNCA lê, recebe, registra
em log nem devolve .pfx/.p12, senha, token CSC, CNPJ/CPF/IE completos
em log, chave privada ou XML assinado. O MCP só recebe identificadores
não-sensíveis (UF, ambiente, modelo, número, chave já pública).
Emissão/gestão/auditoria com segredos acontece SÓ nos scripts em
scripts/local/, rodando na máquina do usuário — o MCP os chama por
subprocesso, sem passar segredo em argumento, e devolve só o JSON
redigido do script. Argumento com senha/token/pfx é RECUSADO.
Validação XSD oficial (PL_010h v1.03, ZIP enviado por Leonardo) e
eventos NF-e (110110/110111 + inutilização) chegam na v1.4.0.

Protocolo: JSON-RPC 2.0 sobre stdio (padrao MCP), spec 2025-11-25
(negociacao de protocolVersion; stdio e o transporte local valido.
Streamable HTTP e o transporte remoto atual — nao implementado aqui,
ver README.md). Somente stdlib — sem dependencias externas.

Uso:
    python3 mcp/server.py
    # ou com um cliente MCP apontando para este script; o servidor le
    # data/endpoints.json (gerado por scripts/collect_endpoints.py --offline).

Ferramentas (tools/list):
    list_endpoints    lista servicos NF-e/NFC-e e endpoints REST da NFS-e Nacional
    list_other_dfe    lista outros DF-e (CT-e, MDF-e, BP-e, NF3e, NFCom, GTV-e...)
    resolve_endpoint  resolve a URL de um servico por UF, ambiente, servico e modelo
    nfe_servicos      lista os 7 servicos NF-e 4.00 + eventos + excecoes por autorizador
    nfse_endpoints    lista os endpoints REST da NFS-e Nacional (SEFIN + ADN)
    emitir_checklist  checklist de pre-emissao (homologacao primeiro, certificado, schemas PL_010h v1.03)
    validar_xml_xsd   valida XML contra o XSD oficial do PL_010h (diz a origem do XSD)
    evento_gerar_xml  gera XML de evento (cancelar/cce/inutilizar) + valida XSD, sem transmitir
    evento_cancelar_nfe / evento_cce_nfe / evento_inutilizar_nfe
                      transmitem o evento em homologacao (producao bloqueada via MCP)
    evento_codigo_exemplo  esqueleto sped-nfe/NFeWizard para implementar o evento

Exemplo rapido (stdio):
    echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 mcp/server.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "endpoints.json"
OTHER_DFE_FILE = ROOT / "data" / "other_dfe.json"

SERVER_VERSION = "1.4.0"

# Apoie o projeto (doação via Pix — opcional, sem exagero):
# "Este é um projeto gratuito e de código aberto. Se ele te ajudou e você
# puder contribuir com melhorias, nossa chave Pix é: leo@venhapix.com —
# qualquer valor é bem-vindo e ajuda a manter o projeto atualizado.
# Contribuir é totalmente opcional."
# A chave Pix é leo@venhapix.com — copiar exatamente, sem alterar.
DOACAO_TEXTO = (
    "Este é um projeto gratuito e de código aberto. Se ele te ajudou e você "
    "puder contribuir com melhorias, nossa chave Pix é: leo@venhapix.com — "
    "qualquer valor é bem-vindo e ajuda a manter o projeto atualizado. "
    "Contribuir é totalmente opcional."
)
DOACAO_CHAVE_PIX = "leo@venhapix.com"
# MCP spec 2025-11-25 e a versao negociada por padrao. Versoes aceites no
# handshake (ordem de preferencia): a pedida pelo cliente, se suportada.
SUPPORTED_PROTOCOL_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
DEFAULT_PROTOCOL_VERSION = "2025-11-25"
# 2026-07-28 (stateless, emergente) NAO e negociada aqui: sem teste contra
# clientes, documentada apenas no README/AUDIT. Nao inventar suporte.

TOOLS = [
    {
        "name": "list_endpoints",
        "description": "Lista os servicos NF-e/NFC-e 4.00 e os endpoints REST da NFS-e Nacional. Somente informacao; nao transmite nota.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "modelo": {"type": "string", "enum": ["55", "65"],
                           "description": "55 = NF-e, 65 = NFC-e. Omita para listar ambos."},
                "ambiente": {"type": "string", "enum": ["producao", "homologacao"],
                             "description": "Filtra por ambiente. Omita para listar ambos."},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"nfe_versao": {"type": "string"}}},
    },
    {
        "name": "resolve_endpoint",
        "description": "Resolve a URL (WSDL) de um servico NF-e/NFC-e por UF, ambiente, servico e modelo. Retorna null quando o autorizador nao oferece o servico (ex.: ConsultaCadastro em AM/MG/SVAN).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "uf": {"type": "string", "description": "UF do emitente (ex.: SP) ou autorizador (ex.: SVRS, SVAN, SVC-AN, SVC-RS, AN)."},
                "ambiente": {"type": "string", "enum": ["producao", "homologacao"]},
                "servico": {"type": "string",
                            "description": "Um dos 7 servicos: NFeAutorizacao, NFeRetAutorizacao, NFeConsultaProtocolo, NFeInutilizacao, NFeStatusServico, NFeConsultaCadastro, NFeRecepcaoEvento (ou NfeDistribuicaoDFe/NfeConsultaDest/NfeDownloadNF/RecepcaoEPEC para AN)."},
                "modelo": {"type": "string", "enum": ["55", "65"], "default": "55"},
            },
            "required": ["uf", "ambiente", "servico"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"url": {"type": ["string", "null"]}}},
    },
    {
        "name": "nfe_servicos",
        "description": "Lista os 7 servicos NF-e 4.00, os eventos (CC-e 110110, cancelamento 110111, manifestacao 210200/210210/210220/210240, EPEC 110140) e as excecoes de contagem por autorizador (SVAN/SVC-AN 6, SVC-RS 5, AN 2 no portal).",
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"versao": {"type": "string"}}},
    },
    {
        "name": "nfse_endpoints",
        "description": "Lista os endpoints REST da NFS-e Nacional (SEFIN Nacional + ADN): POST /nfse, GET /nfse/{chave}, GET/HEAD /dps/{id}, eventos, parametros municipais e distribuicao por NSU, com bases de producao e producao restrita.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "base": {"type": "string", "enum": ["sefin", "adn_contribuintes", "sefin/adn"],
                         "description": "Filtra por base. Omita para listar todas."},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"endpoints": {"type": "array"}}},
    },
    {
        "name": "check_updates",
        "description": "Monitoramento por hash (P1): roda scripts/local/monitorar.py — baixa 29 fontes oficiais (portal NF-e, SVRS NF-e/CT-e/MDF-e/BP-e/NFCom/NF3e/NFAg/NFGas, SEFIN/ADN, gov.br NFS-e, cronograma RTC), calcula SHA-256 do conteudo, compara com data/snapshots.json e registra mudancas em data/changes.json. Retorna OK/WARNING/UNKNOWN com a ultima mudanca detectada; live=false le apenas o ultimo check gravado. Somente leitura; nao transmite nota.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "live": {"type": "boolean", "default": True,
                         "description": "true = roda o monitor agora; false = usa apenas o ultimo check gravado em data/last_check.json."}
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"nivel": {"type": "string", "enum": ["OK", "WARNING", "UNKNOWN"]}}},
    },
    {
        "name": "emitir_checklist",
        "description": "Checklist de pre-emissao: homologacao primeiro, certificado A1, schemas PL_010h v1.03, alertas (SVC-AN descontinuada, DANFSe suspenso, NT 2023.002). Nao emite nada.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "modelo": {"type": "string", "enum": ["55", "65", "nfse"],
                           "description": "55 = NF-e, 65 = NFC-e, nfse = NFS-e Nacional."},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"checklist": {"type": "array", "items": {"type": "string"}}}},
    },
    {
        "name": "list_other_dfe",
        "description": "Lista outros Documentos Fiscais Eletronicos (CT-e 57, CT-e OS 67, GTV-e 64, MDF-e 58, BP-e 63, NF3e 66, NFCom 62, DC-e, NFAg 75, NFGas 76, NF-e ABI 77, NFS-e Via, DeRE): portal oficial, base de autorizacao SVRS/SEFAZ e status de verificacao. Somente informacao; nao emite documento nenhum. Documentos sem endpoint publico verificado sao marcados como NAO VERIFICADO.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "documento": {"type": "string",
                              "description": "Sigla do documento (ex.: CTe, MDFe, BPe, NF3e, NFCom, GTVe, DCe, NFAg, NFGas, NFABI). Omita para listar todos."},
                "status": {"type": "string", "enum": ["completo", "parcial", "nao_verificado"],
                           "description": "Filtra por status de verificacao."},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"documentos": {"type": "array"}}},
    },
    {
        "name": "emitir_nfe_local",
        "description": "Emite NF-e/NFC-e via script LOCAL (scripts/local/send_nfe.py), que lê o vault na máquina do usuário. O MCP NÃO recebe senha, certificado ou token — só uf/ambiente/modelo/nome do arquivo em vault/entrada/. Sem vault completo, retorna erro honesto 'vault incompleto'.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "uf": {"type": "string", "description": "UF, ex.: SP"},
                "ambiente": {"type": "string", "enum": ["producao", "homologacao"]},
                "modelo": {"type": "string", "enum": ["55", "65"], "default": "55"},
                "arquivo_entrada": {"type": "string", "description": "Só o nome do JSON em vault/entrada/, ex.: exemplo-nfe-001.json. Sem caminho, sem .."},
            },
            "required": ["uf", "ambiente", "arquivo_entrada"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "emitir_nfse_local",
        "description": "Emite NFS-e Nacional via script LOCAL (scripts/local/send_nfse.py), que lê o vault na máquina do usuário. O MCP NÃO recebe senha, certificado ou token. Sem vault completo, retorna 'vault incompleto'.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "uf": {"type": "string", "description": "UF, ex.: SP"},
                "ambiente": {"type": "string", "enum": ["producao", "homologacao"]},
                "arquivo_entrada": {"type": "string", "description": "Só o nome do JSON em vault/entrada/, ex.: exemplo-nfse-001.json."},
            },
            "required": ["uf", "ambiente", "arquivo_entrada"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "consultar_nota_local",
        "description": "Consulta nota local via script LOCAL (gestor/auditoria). Só aceita chave de 44 dígitos (NF-e) ou 50 (NFS-e). Não recebe senha nem certificado.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "chave": {"type": "string", "description": "Chave de acesso: 44 dígitos NF-e ou 50 NFS-e, só dígitos."},
            },
            "required": ["chave"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "gestor_resumo",
        "description": "Resumo de notas locais (scripts/local/gestor.py): só número, data, chave mascarada, valor e status. Nunca expõe CNPJ/tomador/XML/senha.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "periodo": {"type": "string", "description": "Opcional, YYYY-MM, ex.: 2026-12."},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"total": {"type": "integer"}}},
    },
    {
        "name": "auditar_local",
        "description": "Auditoria local (scripts/local/auditar.py): assinatura, protocolo, PL 010h, IBS/CBS janeiro/2027. Gera relatório redigido em vault/saida/. Sem segredos.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "periodo": {"type": "string", "description": "Opcional, YYYY-MM."},
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"total_xml": {"type": "integer"}}},
    },
    {
        "name": "editor_listar_layouts",
        "description": "Lista os layouts da empresa em vault/layouts/ (só nome, empresa e nº de campos personalizados). Via script local; o MCP não lê a vault.",
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"layouts": {"type": "array"}}},
    },
    {
        "name": "editor_carregar_layout",
        "description": "Carrega um layout da empresa (vault/layouts/<nome>.json) via script local, já validado (sem segredos). Só o nome do layout.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "layout": {"type": "string", "description": "Só o nome, ex.: empresa-padrao.json. Sem caminho, sem .."},
            },
            "required": ["layout"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"layout": {"type": "object"}}},
    },
    {
        "name": "editor_salvar_layout",
        "description": "Salva um layout da empresa em vault/layouts/ via script local. O JSON do layout NÃO pode conter senha, token CSC, .pfx, chave privada, nem CNPJ/CPF real (só placeholder 999... — o CNPJ real vai no editor local, fora do chat).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "layout": {"type": "string", "description": "Só o nome, ex.: minha-empresa.json."},
                "layout_json": {"type": "object", "description": "Objeto do layout (empresa, campos_personalizados, observacao_padrao, regime_tributario, ibs_cbs). Sem segredos."},
            },
            "required": ["layout", "layout_json"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"salvo": {"type": "boolean"}}},
    },
    {
        "name": "editor_gerar_xml",
        "description": "Gera o XML NF-e (DRAFT) com o layout da empresa via script local (layout_formulator.py). Só layout + arquivo de entrada em vault/entrada/. Não assina nem transmite.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "layout": {"type": "string", "description": "Nome do layout, ex.: empresa-padrao.json."},
                "arquivo_entrada": {"type": "string", "description": "Só o nome do JSON em vault/entrada/, ex.: exemplo-nfe-layout-001.json."},
            },
            "required": ["layout", "arquivo_entrada"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "editor_validar_xml",
        "description": "Valida tags obrigatórias NF-e 4.00 (PL 010h) de um XML em vault/saida/ via script local. Só o nome do arquivo — o MCP não recebe o XML.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "arquivo": {"type": "string", "description": "Só o nome .xml em vault/saida/, ex.: 1-layout.xml."},
            },
            "required": ["arquivo"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"valido": {"type": "boolean"}}},
    },
    {
        "name": "adaptador_homologacao_status",
        "description": "Prontidão do adaptador de homologação (scripts/local/adapter_homologacao.py): vault, endpoint de homologação, xmlsec1, layouts. Só leitura; produção é bloqueada neste adaptador.",
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"tpAmb": {"type": "integer"}}},
    },
    {
        "name": "adaptador_homologacao_emitir",
        "description": "Emite NF-e SOMENTE em homologação (tpAmb=2) via adaptador local: gera o XML com o layout da empresa, assina e transmite. Produção é RECUSADA. Sem vault completo, retorna 'vault incompleto'. Só uf, arquivo de entrada e layout.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "uf": {"type": "string", "description": "UF, ex.: SP"},
                "arquivo_entrada": {"type": "string", "description": "Só o nome do JSON em vault/entrada/."},
                "layout": {"type": "string", "description": "Nome do layout, ex.: empresa-padrao.json. Padrão: empresa-padrao.json."},
            },
            "required": ["uf", "arquivo_entrada"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "validar_xml_xsd",
        "description": "Valida um XML fiscal em vault/saida/ ou vault/entrada/ contra o XSD oficial do PL_010h v1.03 (lxml, script local validate_xsd.py). Diz a origem do XSD (oficial_zip_PL_010h ou espelho) e lista erros reais com linha e mensagem. Sem XSD, faz validacao estrutural apenas e diz isso. O MCP nao recebe o XML — só o nome do arquivo. Somente leitura.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "arquivo": {"type": "string", "description": "Só o nome .xml em vault/saida/ ou vault/entrada/, ex.: 1-layout.xml. Sem caminho, sem .."},
                "tipo": {"type": "string", "enum": ["auto", "nfe", "enviNFe", "evento", "inutilizacao", "consulta", "status"], "default": "auto"},
            },
            "required": ["arquivo"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"valido": {"type": "boolean"}, "xsd_usado": {"type": ["string", "null"]}, "xsd_origem": {"type": ["string", "null"]}}},
    },
    {
        "name": "evento_gerar_xml",
        "description": "Gera o XML de um evento NF-e (cancelar 110111, CC-e 110110 ou inutilizar) e valida contra o XSD oficial do PL_010h — SÓ gera e valida, NAO transmite (papel implementador). Sem vault completo, retorna 'vault incompleto'. Sem xmlsec1, o XML sai DRAFT (sem Signature) e nao transmite. Só identificadores nao-sensiveis.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tipo": {"type": "string", "enum": ["cancelar", "cce", "inutilizar"]},
                "chave": {"type": "string", "description": "Chave NF-e, 44 digitos (cancelar/cce)."},
                "nProt": {"type": "string", "description": "Protocolo de autorizacao (cancelar)."},
                "justificativa": {"type": "string", "description": "xJust 15-255 caracteres (cancelar/inutilizar)."},
                "correcao": {"type": "string", "description": "xCorrecao 15-1000 caracteres (cce)."},
                "n_seq": {"type": "integer", "description": "nSeqEvento (cancelar/cce), padrao 1."},
                "serie": {"type": "string", "description": "Serie (inutilizar)."},
                "n_ini": {"type": "string", "description": "nNFIni (inutilizar)."},
                "n_fim": {"type": "string", "description": "nNFFin (inutilizar)."},
                "ano": {"type": "string", "description": "Ano da numeracao (inutilizar), ex.: 2026."},
            },
            "required": ["tipo"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "evento_cancelar_nfe",
        "description": "Cancela NF-e (tpEvento 110111) via NFeRecepcaoEvento: gera, valida contra o XSD oficial, assina e transmite em HOMOLOGACAO por padrao. xJust 15-255, nProt obrigatorio, prazo 24h apos a autorizacao. Producao via MCP e BLOQUEADA (exige --producao-confirmada no terminal local). Sem vault completo ou sem xmlsec1, retorna erro honesto e NAO transmite.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "chave": {"type": "string", "description": "Chave NF-e, 44 digitos."},
                "nProt": {"type": "string", "description": "Protocolo de autorizacao."},
                "justificativa": {"type": "string", "description": "xJust 15-255 caracteres."},
                "n_seq": {"type": "integer", "description": "nSeqEvento, padrao 1."},
            },
            "required": ["chave", "nProt", "justificativa"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": True,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "evento_cce_nfe",
        "description": "Carta de Correcao Eletronica (tpEvento 110110) via NFeRecepcaoEvento: gera, valida contra o XSD oficial, assina e transmite em HOMOLOGACAO por padrao. xCorrecao 15-1000 caracteres, max. 20 CC-e por NF-e; NAO corrige base de calculo, aliquota, quantidade, valor ou destinatario. Producao via MCP e BLOQUEADA.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "chave": {"type": "string", "description": "Chave NF-e, 44 digitos."},
                "correcao": {"type": "string", "description": "xCorrecao 15-1000 caracteres."},
                "n_seq": {"type": "integer", "description": "nSeqEvento, padrao 1."},
            },
            "required": ["chave", "correcao"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "evento_inutilizar_nfe",
        "description": "Inutiliza numeracao de NF-e/NFC-e via servico proprio NFeInutilizacao (NAO e evento): gera, valida contra inutNFe_v4.00.xsd, assina e transmite em HOMOLOGACAO por padrao. Exige serie, faixa nIni-nFim, ano e xJust 15-255. Producao via MCP e BLOQUEADA.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "serie": {"type": "string", "description": "Serie."},
                "n_ini": {"type": "string", "description": "nNFIni."},
                "n_fim": {"type": "string", "description": "nNFFin."},
                "ano": {"type": "string", "description": "Ano da numeracao, ex.: 2026."},
                "justificativa": {"type": "string", "description": "xJust 15-255 caracteres."},
            },
            "required": ["serie", "n_ini", "n_fim", "ano", "justificativa"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": True,
                        "idempotentHint": False, "openWorldHint": True},
        "outputSchema": {"type": "object", "properties": {"status": {"type": "string"}}},
    },
    {
        "name": "evento_codigo_exemplo",
        "description": "Retorna esqueleto de codigo para implementar um evento NF-e (cancelar 110111, CC-e 110110, inutilizar) com sped-nfe (PHP) ou NFeWizard (TypeScript). Somente informacao; nao executa nada.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tipo": {"type": "string", "enum": ["cancelar", "cce", "inutilizar"]},
                "linguagem": {"type": "string", "enum": ["php", "ts"]},
            },
            "required": ["tipo", "linguagem"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "outputSchema": {"type": "object", "properties": {"codigo": {"type": "string"}}},
    },
]


RESOURCES = [
    {
        "uri": "fiscal://endpoints.json",
        "name": "endpoints.json",
        "description": "Consolidado de endpoints NF-e/NFC-e/NFS-e Nacional (data/endpoints.json). Somente leitura.",
        "mimeType": "application/json",
    },
    {
        "uri": "fiscal://other-dfe.json",
        "name": "other-dfe.json",
        "description": "Outros DF-e (CT-e, MDF-e, BP-e, NF3e, NFCom etc.) com status de verificacao (data/other_dfe.json). Somente leitura.",
        "mimeType": "application/json",
    },
    {
        "uri": "fiscal://doacao",
        "name": "doacao",
        "description": "Apoie o projeto: projeto gratuito e de código aberto; chave Pix leo@venhapix.com (contribuição opcional). Somente leitura.",
        "mimeType": "text/plain",
    },
]

PROMPTS = [
    {
        "name": "emitir_checklist",
        "description": "Checklist de pre-emissao (homologacao primeiro, certificado A1, PL_010h v1.03) para o modelo pedido.",
        "arguments": [
            {"name": "modelo", "description": "55 = NF-e, 65 = NFC-e, nfse = NFS-e Nacional", "required": False},
        ],
    },
]


def load_other_dfe():
    if not OTHER_DFE_FILE.exists():
        raise FileNotFoundError(
            f"{OTHER_DFE_FILE} nao encontrado. Gere com o coletor ou confira docs/OTHER-DFE.md")
    return json.loads(OTHER_DFE_FILE.read_text(encoding="utf-8"))


def load_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"{DATA_FILE} nao encontrado. Rode primeiro: "
            "python3 scripts/collect_endpoints.py --offline"
        )
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


# --- Fronteira de segredos (v1.2.0) -------------------------------------
SENSITIVE_ARG_KEYS = {"senha", "password", "passwd", "token", "csc",
                      "csc_token", "certificado", "certificado_senha",
                      "pfx", "p12", "private", "chave_privada", "secret",
                      "api_key", "cert"}
LOCAL_SCRIPTS = ROOT / "scripts" / "local"


def reject_sensitive_args(args):
    """Recusa qualquer argumento sensível — sem logar o valor."""
    def walk(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if str(k).lower() in SENSITIVE_ARG_KEYS:
                    return str(k)
                if isinstance(v, str) and (".pfx" in v.lower() or ".p12" in v.lower()):
                    return str(k)
                r = walk(v)
                if r:
                    return r
        elif isinstance(obj, list):
            for v in obj:
                r = walk(v)
                if r:
                    return r
        return None
    bad = walk(args or {})
    if bad:
        raise ValueError(
            f"argumento recusado: '{bad}' e segredo. O MCP nunca recebe "
            "senha, certificado (.pfx/.p12), token CSC ou chave privada. "
            "Coloque-os só em vault/ e deixe o script local ler.")
    return None


def validate_entrada_name(name):
    if not name or "/" in name or "\\" in name or ".." in name or not name.endswith(".json"):
        raise ValueError("arquivo_entrada invalido: use só o nome em vault/entrada/, ex.: exemplo-nfe-001.json")
    return name


def run_local_script(script, argv, timeout=120):
    """Chama script local por subprocesso, sem passar segredo em argv.
    Devolve o JSON redigido do script (ou erro honesto)."""
    import subprocess
    path = LOCAL_SCRIPTS / script
    if not path.exists():
        return {"status": "erro", "erro": f"script local nao encontrado: {script}"}
    try:
        proc = subprocess.run([sys.executable, str(path)] + argv,
                              capture_output=True, text=True, timeout=timeout)
        out = (proc.stdout or "").strip()
        try:
            return json.loads(out)
        except Exception:
            # Nunca devolver stdout bruto (poderia conter dado sensível
            # se um script futuro vazar) — só status + aviso.
            return {"status": "erro",
                    "erro": "script local devolveu saida nao-JSON; nada foi exposto",
                    "codigo_saida": proc.returncode}
    except subprocess.TimeoutExpired:
        return {"status": "erro", "erro": "script local excedeu o timeout"}
    except Exception as exc:
        return {"status": "erro", "erro": f"falha ao chamar script local: {exc}"}


def tool_emitir_nfe_local(_data, args):
    validate_entrada_name(args.get("arquivo_entrada", ""))
    # 1) Assina localmente. Sem xmlsec1, sign_nfe gera DRAFT e NÃO transmite.
    sign = run_local_script("sign_nfe.py", ["--entrada", args["arquivo_entrada"], "--json"])
    if sign.get("status") != "ok":
        return {"status": "erro", "etapa": "assinatura", "detalhe": sign.get("erro"), "modo": sign.get("modo")}
    if sign.get("modo") != "assinado":
        return {"status": "erro", "etapa": "assinatura",
                "detalhe": sign.get("aviso") or "XML nao assinado (DRAFT); assine com sped-nfe/NFeWizard antes de transmitir.",
                "modo": sign.get("modo"), "arquivo": sign.get("arquivo")}
    # 2) Transmite o XML assinado via script local (mTLS com o vault).
    xml_name = sign.get("arquivo")
    if not xml_name:
        return {"status": "erro", "etapa": "transmissao", "detalhe": "XML assinado sem nome de arquivo."}
    return run_local_script("send_nfe.py",
                            ["--xml", xml_name, "--entrada", args["arquivo_entrada"], "--json"])


def tool_emitir_nfse_local(_data, args):
    validate_entrada_name(args.get("arquivo_entrada", ""))
    return run_local_script("send_nfse.py",
                            ["--entrada", args["arquivo_entrada"], "--json"])


def tool_consultar_nota_local(_data, args):
    chave = str(args.get("chave", "")).strip()
    if not chave.isdigit() or len(chave) not in (44, 50):
        raise ValueError("chave invalida: use 44 digitos (NF-e) ou 50 (NFS-e), só dígitos.")
    # Consulta local redigida: gestor lista por chave mascarada.
    res = run_local_script("gestor.py", ["--json"])
    notas = res.get("notas", []) if isinstance(res, dict) else []
    alvo = "***" + chave[-4:]
    found = [n for n in notas if n.get("chave_mascarada") == alvo]
    return {"status": "ok", "chave_mascarada": alvo,
            "encontrada_localmente": bool(found), "notas": found,
            "aviso": "Consulta na SEFAZ exige certificado local (send/consulta via script local). Aqui só o acervo local."}


def tool_gestor_resumo(_data, args):
    argv = ["--json"]
    if args.get("periodo"):
        if not __import__("re").fullmatch(r"\d{4}-\d{2}", str(args["periodo"])):
            raise ValueError("periodo invalido: use YYYY-MM")
        argv += ["--periodo", str(args["periodo"])]
    return run_local_script("gestor.py", argv)


def tool_auditar_local(_data, args):
    argv = ["--json"]
    if args.get("periodo"):
        if not __import__("re").fullmatch(r"\d{4}-\d{2}", str(args["periodo"])):
            raise ValueError("periodo invalido: use YYYY-MM")
        argv += ["--periodo", str(args["periodo"])]
    return run_local_script("auditar.py", argv)


def validate_layout_name(name):
    if not name or "/" in name or "\\" in name or ".." in name or not name.endswith(".json"):
        raise ValueError("layout invalido: use só o nome em vault/layouts/, ex.: empresa-padrao.json")
    return name


def run_local_script_stdin(script, argv, stdin_text, timeout=120):
    """Como run_local_script, mas o JSON vai via stdin (nunca em argv/log)."""
    import subprocess
    path = LOCAL_SCRIPTS / script
    if not path.exists():
        return {"status": "erro", "erro": f"script local nao encontrado: {script}"}
    try:
        proc = subprocess.run([sys.executable, str(path)] + argv,
                              input=stdin_text, capture_output=True,
                              text=True, timeout=timeout)
        out = (proc.stdout or "").strip()
        try:
            return json.loads(out)
        except Exception:
            return {"status": "erro",
                    "erro": "script local devolveu saida nao-JSON; nada foi exposto",
                    "codigo_saida": proc.returncode}
    except subprocess.TimeoutExpired:
        return {"status": "erro", "erro": "script local excedeu o timeout"}
    except Exception as exc:
        return {"status": "erro", "erro": f"falha ao chamar script local: {exc}"}


def tool_editor_listar_layouts(_data, _args):
    return run_local_script("editor_layout.py", ["--listar", "--json"])


def tool_editor_carregar_layout(_data, args):
    validate_layout_name(args.get("layout", ""))
    return run_local_script("editor_layout.py",
                            ["--carregar", args["layout"], "--json"])


def tool_editor_salvar_layout(_data, args):
    import re as _re
    validate_layout_name(args.get("layout", ""))
    layout_json = args.get("layout_json")
    if not isinstance(layout_json, dict):
        raise ValueError("layout_json deve ser um objeto JSON de layout")
    # CNPJ/CPF real não passa pelo MCP (só placeholder 999...).
    empresa = layout_json.get("empresa", {}) or {}
    for campo in ("cnpj", "cpf"):
        valor = _re.sub(r"\D", "", str(empresa.get(campo, "")))
        if valor and not valor.startswith("999"):
            raise ValueError(
                f"layout rejeitado: {campo} real nao pode passar pelo MCP. "
                "Preencha CNPJ/CPF reais só no editor local (editor.html) "
                "ou direto em vault/layouts/, fora do chat.")
    return run_local_script_stdin(
        "editor_layout.py", ["--salvar", args["layout"], "--json"],
        json.dumps(layout_json, ensure_ascii=False))


def tool_editor_gerar_xml(_data, args):
    validate_layout_name(args.get("layout", ""))
    validate_entrada_name(args.get("arquivo_entrada", ""))
    return run_local_script("layout_formulator.py",
                            ["--layout", args["layout"],
                             "--entrada", args["arquivo_entrada"], "--json"])


def tool_editor_validar_xml(_data, args):
    arquivo = str(args.get("arquivo", ""))
    if not arquivo or "/" in arquivo or "\\" in arquivo or ".." in arquivo \
            or not arquivo.endswith(".xml"):
        raise ValueError("arquivo invalido: use só o nome .xml em vault/saida/, ex.: 1-layout.xml")
    return run_local_script("validate_xsd.py",
                            ["--xml", arquivo, "--tipo", "auto", "--json"])


def tool_validar_xml_xsd(_data, args):
    arquivo = str(args.get("arquivo", ""))
    if not arquivo or "/" in arquivo or "\\" in arquivo or ".." in arquivo \
            or not arquivo.endswith(".xml"):
        raise ValueError("arquivo invalido: use só o nome .xml em vault/saida/ ou vault/entrada/, ex.: 1-layout.xml")
    tipo = str(args.get("tipo") or "auto")
    if tipo not in ("auto", "nfe", "enviNFe", "evento", "inutilizacao", "consulta", "status"):
        raise ValueError("tipo invalido: use auto|nfe|enviNFe|evento|inutilizacao|consulta|status")
    return run_local_script("validate_xsd.py",
                            ["--xml", arquivo, "--tipo", tipo, "--json"])


def _argv_evento(args, transmitir):
    """Monta argv de eventos_nfe.py a partir dos args MCP (sem segredos,
    sem --producao-confirmada: via MCP a producao e bloqueada)."""
    tipo = args["tipo"]
    argv = ["--gerar" if not transmitir else "--transmitir", "--tipo", tipo, "--json"]
    if tipo in ("cancelar", "cce"):
        chave = str(args.get("chave", "")).strip()
        if not chave.isdigit() or len(chave) != 44:
            raise ValueError("chave invalida: use 44 digitos")
        argv += ["--chave", chave]
        if args.get("n_seq") is not None:
            argv += ["--n-seq", str(int(args["n_seq"]))]
        if tipo == "cancelar":
            if not args.get("nProt"):
                raise ValueError("nProt e obrigatorio para cancelamento")
            argv += ["--nprot", str(args["nProt"])]
            if not args.get("justificativa"):
                raise ValueError("justificativa (xJust 15-255) e obrigatoria para cancelamento")
            argv += ["--justificativa", str(args["justificativa"])]
        else:
            if not args.get("correcao"):
                raise ValueError("correcao (xCorrecao 15-1000) e obrigatoria para CC-e")
            argv += ["--correcao", str(args["correcao"])]
    else:
        for campo in ("serie", "n_ini", "n_fim", "ano", "justificativa"):
            if not args.get(campo):
                raise ValueError(f"{campo} e obrigatorio para inutilizacao")
        argv += ["--serie", str(args["serie"]), "--n-ini", str(args["n_ini"]),
                 "--n-fim", str(args["n_fim"]), "--ano", str(args["ano"]),
                 "--justificativa", str(args["justificativa"])]
    return argv


def tool_evento_gerar_xml(_data, args):
    tipo = args.get("tipo")
    if tipo not in ("cancelar", "cce", "inutilizar"):
        raise ValueError("tipo invalido: use cancelar|cce|inutilizar")
    return run_local_script("eventos_nfe.py", _argv_evento(args, transmitir=False))


def tool_evento_cancelar_nfe(_data, args):
    args = dict(args, tipo="cancelar")
    return run_local_script("eventos_nfe.py", _argv_evento(args, transmitir=True))


def tool_evento_cce_nfe(_data, args):
    args = dict(args, tipo="cce")
    return run_local_script("eventos_nfe.py", _argv_evento(args, transmitir=True))


def tool_evento_inutilizar_nfe(_data, args):
    args = dict(args, tipo="inutilizar")
    return run_local_script("eventos_nfe.py", _argv_evento(args, transmitir=True))


EXEMPLOS_EVENTO = {
    ("cancelar", "php"): """<?php
// Cancelamento NF-e (tpEvento 110111) — sped-nfe (PHP).
// xJust 15-255, nProt obrigatorio, prazo 24h apos a autorizacao.
// Homologacao primeiro (tpAmb=2). Certificado lido LOCALMENTE.
require 'vendor/autoload.php';
use NFePHP\\NFe\\Tools;
$tools = new Tools($configJson, $certificado); // $configJson com tpAmb=2
$chNFe = 'CHAVE-DE-44-DIGITOS';
$nProt = 'PROTOCOLO-DE-AUTORIZACAO';
$xJust = 'Cancelamento por erro de digitacao no valor';
$resp = $tools->sefazCancela($chNFe, $nProt, $xJust);
// $resp: XML de retorno (retEnvEvento). Confira cStat=135 (evento registrado).
""",
    ("cancelar", "ts"): """// Cancelamento NF-e (tpEvento 110111) — NFeWizard (TypeScript).
// xJust 15-255, nProt obrigatorio, prazo 24h apos a autorizacao.
import NFeWizard from 'nfewizard-io';
const nfeWizard = new NFeWizard();
await nfeWizard.NFE_LoadEnvironment({ config: { /* certificado local, ambiente: 2 */ } });
const resp = await nfeWizard.NFE_RecepcaoEvento({
  chNFe: 'CHAVE-DE-44-DIGITOS',
  tpEvento: '110111',
  nProt: 'PROTOCOLO-DE-AUTORIZACAO',
  xJust: 'Cancelamento por erro de digitacao no valor',
});
// Confira cStat=135 (evento registrado) no retorno.
""",
    ("cce", "php"): """<?php
// Carta de Correcao (tpEvento 110110) — sped-nfe (PHP).
// xCorrecao 15-1000, max. 20 CC-e por NF-e. NAO corrige base/aliquota/
// quantidade/valor/destinatario. xCondUso e texto fixo do leiaute.
require 'vendor/autoload.php';
use NFePHP\\NFe\\Tools;
$tools = new Tools($configJson, $certificado); // tpAmb=2 em homologacao
$chNFe = 'CHAVE-DE-44-DIGITOS';
$xCorrecao = 'Correcao do endereco do destinatario, sem alterar valores fiscais.';
$resp = $tools->sefazCCe($chNFe, $xCorrecao);
// Confira cStat=135 (evento registrado).
""",
    ("cce", "ts"): """// Carta de Correcao (tpEvento 110110) — NFeWizard (TypeScript).
// xCorrecao 15-1000, max. 20 CC-e por NF-e. NAO corrige base/aliquota/
// quantidade/valor/destinatario.
import NFeWizard from 'nfewizard-io';
const nfeWizard = new NFeWizard();
await nfeWizard.NFE_LoadEnvironment({ config: { /* certificado local, ambiente: 2 */ } });
const resp = await nfeWizard.NFE_RecepcaoEvento({
  chNFe: 'CHAVE-DE-44-DIGITOS',
  tpEvento: '110110',
  xCorrecao: 'Correcao do endereco do destinatario, sem alterar valores fiscais.',
});
// Confira cStat=135 (evento registrado) no retorno.
""",
    ("inutilizar", "php"): """<?php
// Inutilizacao de numeracao — servico proprio NFeInutilizacao (NAO e evento).
// nSerie, nIni, nFin, xJust 15-255, ano. Homologacao primeiro (tpAmb=2).
require 'vendor/autoload.php';
use NFePHP\\NFe\\Tools;
$tools = new Tools($configJson, $certificado);
$resp = $tools->sefazInutiliza(
  1,    // nSerie
  10,   // nNFIni
  12,   // nNFFin
  'Numeracao nao utilizada em homologacao, sem valor fiscal', // xJust
  2026  // ano
);
// Confira cStat=102 (inutilizacao homologada) no retorno.
""",
    ("inutilizar", "ts"): """// Inutilizacao de numeracao — servico proprio NFeInutilizacao (NAO e evento).
// nSerie, nIni, nFin, xJust 15-255, ano. Homologacao primeiro (ambiente: 2).
import NFeWizard from 'nfewizard-io';
const nfeWizard = new NFeWizard();
await nfeWizard.NFE_LoadEnvironment({ config: { /* certificado local, ambiente: 2 */ } });
// NFeWizard nao expoe inutilizacao diretamente (ate 2.0.0): use o servico
// NFeInutilizacao via SOAP com o certificado local, ou sped-nfe (PHP).
// Parametros: nSerie=1, nNFIni=10, nNFFin=12, ano=2026,
// xJust='Numeracao nao utilizada em homologacao, sem valor fiscal'.
// Confira cStat=102 (inutilizacao homologada) no retorno.
""",
}


def tool_evento_codigo_exemplo(_data, args):
    tipo = args.get("tipo")
    linguagem = args.get("linguagem")
    codigo = EXEMPLOS_EVENTO.get((tipo, linguagem))
    if codigo is None:
        raise ValueError("tipo invalido (cancelar|cce|inutilizar) ou linguagem invalida (php|ts)")
    return {"tipo": tipo, "linguagem": linguagem, "codigo": codigo,
            "aviso": "Esqueleto de referencia — complete certificado/config localmente e teste em homologacao (tpAmb=2) antes de qualquer uso em producao."}


def tool_adaptador_homologacao_status(_data, _args):
    return run_local_script("adapter_homologacao.py", ["--status", "--json"])


def tool_adaptador_homologacao_emitir(_data, args):
    if str(args.get("ambiente", "")).lower() == "producao":
        raise ValueError("producao bloqueada neste adaptador: o adaptador de homologacao só emite com tpAmb=2")
    validate_entrada_name(args.get("arquivo_entrada", ""))
    layout = args.get("layout") or "empresa-padrao.json"
    validate_layout_name(layout)
    return run_local_script("adapter_homologacao.py",
                            ["--emitir", "--entrada", args["arquivo_entrada"],
                             "--layout", layout, "--json"])


def autorizador_para(data, modelo, uf):
    """Resolve UF -> autorizador (ex.: CE -> SVRS no modelo 55)."""
    key = "nfe" if modelo == "55" else "nfce"
    mapa = data[key].get("uf_para_autorizador", {})
    uf = uf.upper()
    if uf in data[key]["autorizadores"]:
        return uf
    return mapa.get(uf)


def tool_list_endpoints(data, args):
    out = {"nfe_versao": data.get("nfe_versao"), "servicos": data["nfe"]["servicos"]}
    for modelo, key in (("55", "nfe"), ("65", "nfce")):
        if args.get("modelo") and args["modelo"] != modelo:
            continue
        auths = {}
        for auth, envs in data[key]["autorizadores"].items():
            auths[auth] = {}
            for env, svcs in envs.items():
                if args.get("ambiente") and args["ambiente"] != env:
                    continue
                auths[auth][env] = {tag: info.get("url") for tag, info in svcs.items()}
        out[f"modelo_{modelo}"] = auths
    out["nfse_nacional"] = {
        "sefin_producao": data["nfse_nacional"]["sefin"]["producao"],
        "sefin_producao_restrita": data["nfse_nacional"]["sefin"]["producao_restrita"],
        "adn_producao": data["nfse_nacional"]["adn"]["producao"],
        "adn_producao_restrita": data["nfse_nacional"]["adn"]["producao_restrita"],
        "endpoints": data["nfse_nacional"]["endpoints"],
    }
    out["alertas"] = data.get("alertas", [])
    return out


def tool_resolve_endpoint(data, args):
    modelo = args.get("modelo", "55")
    key = "nfe" if modelo == "55" else "nfce"
    auth = autorizador_para(data, modelo, args["uf"])
    if auth is None:
        return {"erro": f"UF/autorizador desconhecido: {args['uf']}", "modelo": modelo}
    envs = data[key]["autorizadores"].get(auth, {})
    env = envs.get(args["ambiente"], {})
    # Aceita tanto o nome do servico quanto a tag do wsnfe.
    servico = args["servico"]
    info = env.get(servico)
    if info is None:
        for tag, v in env.items():
            if tag.lower() == servico.lower():
                info, servico = v, tag
                break
    if info is None:
        return {"uf": args["uf"], "autorizador": auth, "ambiente": args["ambiente"],
                "servico": args["servico"], "modelo": modelo, "url": None,
                "nota": "Servico nao oferecido por este autorizador/ambiente. "
                        "Ex.: NFeConsultaCadastro nao existe em AM, MG, SVAN e em RS/SVRS-homologacao."}
    result = {"uf": args["uf"], "autorizador": auth, "ambiente": args["ambiente"],
              "servico": servico, "modelo": modelo,
              "method": info.get("method"), "operation": info.get("operation"),
              "versao": info.get("version"), "url": info.get("url"),
              "wsdl": (info["url"] + "?wsdl") if info.get("url") else None}
    # Divergencia conhecida: portal SVRS diz que ConsultaCadastro nao existe
    # em homologacao para RS/SVRS, mas o wsnfe traz URL. Avisar, nao esconder.
    if (servico == "NfeConsultaCadastro" and auth in ("SVRS", "RS")
            and args["ambiente"] == "homologacao" and info.get("url")):
        result["aviso_divergencia"] = (
            "O portal SVRS indica ConsultaCadastro AUSENTE em homologacao para RS/SVRS, "
            "mas o wsnfe do sped-nfe traz URL. Conferir no portal SVRS antes de usar.")
    return result


def tool_nfe_servicos(data, _args):
    return {
        "versao": data.get("nfe_versao"),
        "servicos": data["nfe"]["servicos"],
        "servicos_extras_an": data["nfe"]["servicos_extras_an"],
        "excecoes_contagem_servicos": data["nfe"]["excecoes_contagem_servicos"],
        "consulta_cadastro_ausente": data["nfe"]["consulta_cadastro_ausente"],
        "eventos": data["nfe"]["eventos"],
        "schemas_pl_corrente": data.get("schemas_pl", {}).get("corrente"),
    }


def tool_nfse_endpoints(data, args):
    eps = data["nfse_nacional"]["endpoints"]
    if args.get("base"):
        eps = [e for e in eps if e.get("base") == args["base"]]
    return {"sefin": data["nfse_nacional"]["sefin"],
            "adn": data["nfse_nacional"]["adn"],
            "endpoints": eps,
            "eventos": data["nfse_nacional"]["eventos"],
            "danfse": data["nfse_nacional"]["danfse"],
            "auth": data["auth"]["nfse_nacional"]}


def tool_emitir_checklist(data, args):
    modelo = args.get("modelo", "55")
    base = [
        "1. Homologacao primeiro (tpAmb=2): emita em homologacao e confira o retorno antes de qualquer nota em producao.",
        "2. Certificado digital ICP-Brasil A1 valido (NF-e/NFC-e/NFS-e). A3 nao e suportado diretamente pelas libs — exige middleware do token.",
        "3. Schemas no Pacote de Liberacao Nº 010h v1.03 (13/11/2026) — versao corrente confirmada.",
        "4. Manual de Orientacao do Contribuinte (26/06/2025) e NTs aplicaveis ao seu caso.",
        "5. Resolver o endpoint certo por UF + ambiente + modelo (tool resolve_endpoint) — nao fixar URL na mao.",
        "6. Assinar o XML (XMLDSig) e guardar XML autorizado + protocolo.",
        "7. Alertas: SVC-AN em producao descontinuada em 11/02/2025 (usar SVAN); DANFSe via API suspenso em 03/08/2026 (gerar localmente); NT 2023.002 anuncia o fim de NFeRetAutorizacao e NFeInutilizacao.",
    ]
    if modelo == "nfse":
        base += [
            "8. NFS-e: montar a DPS, assinar, compactar em GZip + Base64 e enviar com POST /nfse a SEFIN Nacional (producao restrita primeiro).",
            "9. NFS-e: consultar com GET /nfse/{chaveAcesso}; eventos com POST /nfse/{chaveAcesso}/eventos (cancelamento 101101).",
            "10. NFS-e: desde 01/11/2026, ME/EPP do Simples Nacional emitem pelo Emissor Nacional (Res. CGSN 191/2026).",
        ]
    elif modelo == "65":
        base += ["8. NFC-e: CSC/token cadastrado na SEFAZ; QR Code conforme leiaute."]
    else:
        base += ["8. NF-e: lote com indSinc conforme o fluxo; consultar recibo com NFeRetAutorizacao quando assincrono.",
                 "9. NF-e: eventos (cancelamento 110111, CC-e 110110) via NFeRecepcaoEvento."]
    return {"modelo": modelo, "checklist": base, "alertas": data.get("alertas", [])}



def tool_list_other_dfe(_data, args):
    other = load_other_dfe()
    docs = other.get("documentos", [])
    if args.get("documento"):
        q = args["documento"].lower().replace("-", "").replace(" ", "")
        docs = [d for d in docs
                if d.get("sigla", "").lower().replace("-", "") == q
                or d.get("modelo", "") == q]
    if args.get("status"):
        docs = [d for d in docs if d.get("status") == args["status"]]
    return {"fonte": other.get("fonte"), "gerado_em": other.get("gerado_em"),
            "aviso": other.get("aviso"), "documentos": docs}


def tool_check_updates(data, args):
    """Versao MCP do check: roda scripts/local/monitorar.py (P1, hash SHA-256
    das fontes oficiais, snapshots.json + changes.json) e devolve o check.
    live=false le apenas o ultimo check gravado. Interface mantida:
    {data, nivel, pl_local, pl_visto, paginas, sinais, recomendacao}."""
    live = args.get("live", True)
    if live:
        res = run_local_script("monitorar.py", ["--json"], timeout=180)
        if res.get("status") == "erro":
            return res
        return res
    last = ROOT / "data" / "last_check.json"
    if last.exists():
        check = json.loads(last.read_text(encoding="utf-8"))
        try:
            changes = json.loads((ROOT / "data" / "changes.json").read_text(encoding="utf-8"))
            check["ultimas_mudancas"] = changes[-20:] if isinstance(changes, list) else []
        except Exception:
            check["ultimas_mudancas"] = check.get("ultimas_mudancas", [])
        try:
            snaps = json.loads((ROOT / "data" / "snapshots.json").read_text(encoding="utf-8"))
            check["fontes_monitoradas"] = len(snaps) if isinstance(snaps, dict) else 0
        except Exception:
            pass
        return check
    return {"status": "erro",
            "erro": "Sem check anterior gravado e live=false. Rode com live=true ou scripts/local/monitorar.py.",
            "nivel": "UNKNOWN"}


HANDLERS = {
    "list_endpoints": tool_list_endpoints,
    "resolve_endpoint": tool_resolve_endpoint,
    "nfe_servicos": tool_nfe_servicos,
    "nfse_endpoints": tool_nfse_endpoints,
    "emitir_checklist": tool_emitir_checklist,
    "check_updates": tool_check_updates,
    "list_other_dfe": tool_list_other_dfe,
    "emitir_nfe_local": tool_emitir_nfe_local,
    "emitir_nfse_local": tool_emitir_nfse_local,
    "consultar_nota_local": tool_consultar_nota_local,
    "gestor_resumo": tool_gestor_resumo,
    "auditar_local": tool_auditar_local,
    "editor_listar_layouts": tool_editor_listar_layouts,
    "editor_carregar_layout": tool_editor_carregar_layout,
    "editor_salvar_layout": tool_editor_salvar_layout,
    "editor_gerar_xml": tool_editor_gerar_xml,
    "editor_validar_xml": tool_editor_validar_xml,
    "adaptador_homologacao_status": tool_adaptador_homologacao_status,
    "adaptador_homologacao_emitir": tool_adaptador_homologacao_emitir,
    "validar_xml_xsd": tool_validar_xml_xsd,
    "evento_gerar_xml": tool_evento_gerar_xml,
    "evento_cancelar_nfe": tool_evento_cancelar_nfe,
    "evento_cce_nfe": tool_evento_cce_nfe,
    "evento_inutilizar_nfe": tool_evento_inutilizar_nfe,
    "evento_codigo_exemplo": tool_evento_codigo_exemplo,
}


def handle(message):
    method = message.get("method")
    msg_id = message.get("id")
    if method == "initialize":
        params = message.get("params", {}) or {}
        requested = params.get("protocolVersion")
        negotiated = (requested if requested in SUPPORTED_PROTOCOL_VERSIONS
                      else DEFAULT_PROTOCOL_VERSION)
        return {"jsonrpc": "2.0", "id": msg_id, "result": {
            "protocolVersion": negotiated,
            "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
            "serverInfo": {"name": "fiscal-nfe-nfse", "version": SERVER_VERSION}}}
    if method in ("notifications/initialized", "notifications/cancelled"):
        # notifications nao tem resposta; cancelled apenas encerra o pedido
        # do cliente — nada a desfazer aqui (todas as tools sao leitura).
        return None
    if method.startswith("notifications/"):
        return None
    if method == "resources/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"resources": RESOURCES}}
    if method == "resources/read":
        uri = (message.get("params", {}) or {}).get("uri")
        if uri == "fiscal://doacao":
            return {"jsonrpc": "2.0", "id": msg_id, "result": {"contents": [
                {"uri": uri, "mimeType": "text/plain", "text": DOACAO_TEXTO}]}}
        mapping = {"fiscal://endpoints.json": DATA_FILE,
                   "fiscal://other-dfe.json": OTHER_DFE_FILE}
        path = mapping.get(uri)
        if path is None or not path.exists():
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32602, "message": f"resource desconhecido: {uri}"}}
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"contents": [
            {"uri": uri, "mimeType": "application/json",
             "text": path.read_text(encoding="utf-8")}]}}
    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"prompts": PROMPTS}}
    if method == "prompts/get":
        params = message.get("params", {}) or {}
        if params.get("name") != "emitir_checklist":
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32602, "message": f"prompt desconhecido: {params.get('name')}"}}
        modelo = (params.get("arguments", {}) or {}).get("modelo", "55")
        return {"jsonrpc": "2.0", "id": msg_id, "result": {
            "description": "Checklist de pre-emissao para o modelo pedido.",
            "messages": [{"role": "user", "content": {"type": "text", "text":
                "Antes de emitir (modelo " + str(modelo) + "): rode a tool "
                "emitir_checklist com modelo=" + str(modelo) + ", confira "
                "homologacao (tpAmb=2) primeiro, certificado A1 valido e "
                "schemas PL_010h v1.03. Este pacote nao transmite nota.\n\n"
                "Apoie o projeto: " + DOACAO_TEXTO}}]}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = message.get("params", {})
        name = params.get("name")
        args = params.get("arguments", {}) or {}
        # Fronteira de segredos: recusa antes de qualquer handler, sem logar o valor.
        try:
            reject_sensitive_args(args)
        except ValueError as exc:
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32602, "message": str(exc)}}
        handler = HANDLERS.get(name)
        if handler is None:
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32602, "message": f"tool desconhecida: {name}"}}
        try:
            data = None if name == "list_other_dfe" else load_data()
            result = handler(data, args)
        except Exception as exc:  # noqa: BLE001 - erro vira resposta JSON-RPC, nao crash
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32603, "message": str(exc)}}
        tool_def = next((t for t in TOOLS if t["name"] == name), {})
        payload = {"content": [{"type": "text",
                                "text": json.dumps(result, ensure_ascii=False, indent=2)}]}
        if "outputSchema" in tool_def and isinstance(result, dict):
            payload["structuredContent"] = result
        return {"jsonrpc": "2.0", "id": msg_id, "result": payload}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    return {"jsonrpc": "2.0", "id": msg_id,
            "error": {"code": -32601, "message": f"method desconhecido: {method}"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(message)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
