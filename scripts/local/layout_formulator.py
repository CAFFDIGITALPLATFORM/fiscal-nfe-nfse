#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""layout_formulator.py — formulador de layout de notas da empresa (LOCAL).

Só este script (e os demais em scripts/local/) lê vault/. A IA/MCP nunca
veem senha, .pfx, token CSC ou conteúdo da vault. O MCP só passa nomes
de layout/entrada e recebe o JSON redigido daqui.

O que faz:
  - Carrega vault/layouts/<layout>.json (o padrão da empresa: razão,
    fantasia, endereço, campos personalizados, ordem dos itens,
    observação padrão, regime tributário, parâmetros IBS/CBS jan/2027).
  - Carrega vault/entrada/<entrada>.json (nota: número, série, UF,
    destinatário, itens, valores).
  - Valida campos obrigatórios NF-e 4.00 / PL 010h (ide, emit, dest,
    det, total, transp, pag) e REJEITA campo personalizado que tente
    sobrescrever tag fiscal obrigatória ou quebrar o schema.
  - Gera XML NF-e estrutural com os campos da empresa no lugar certo
    (campos personalizados só em infAdic / obsCont / xPed) + resumo
    visual (emitente/destinatário/itens/totais) em JSON.
  - Sem xmlsec1, o XML sai marcado DRAFT (não-assinado) — não transmite.
  - --gerar-esqueleto escreve docs/IMPLEMENTAR-EMISSOR.md com esqueletos
    PHP (sped-nfe) e TS (NFeWizard) usando este layout.

Uso:
    python3 scripts/local/layout_formulator.py --layout empresa-padrao.json \
        --entrada exemplo-nfe-001.json [--saida 1-layout.xml] [--dry-run] [--json]
    python3 scripts/local/layout_formulator.py --gerar-esqueleto [--layout empresa-padrao.json]
""")
import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import (  # noqa: E402
    ROOT, VAULT, ENTRADA, SAIDA, load_vault_yaml, load_entrada,
    mask_chave, mask_cnpj, print_json, result_ok, result_erro,
    vault_completo, vault_status,
)

LAYOUTS = VAULT / "layouts"

# Tags fiscais obrigatórias / estruturais: nenhum campo personalizado
# pode sobrescrevê-las nem ser colocado no lugar delas.
PROTECTED_TAGS = {
    "NFe", "infNFe", "ide", "emit", "dest", "det", "prod", "imposto",
    "ICMS", "PIS", "COFINS", "IBSCBS", "total", "ICMSTot", "transp",
    "pag", "infAdic", "cUF", "natOp", "mod", "serie", "nNF", "dhEmi",
    "tpNF", "idDest", "cMunFG", "tpImp", "tpEmis", "cDV", "tpAmb",
    "finNFe", "indFinal", "indPres", "procEmi", "verProc", "CNPJ",
    "CPF", "xNome", "xFant", "IE", "CRT", "xProd", "CFOP", "vProd",
    "vNF", "Signature", "cProd", "NCM", "uCom", "qCom", "vUnCom",
    "vBC", "pIBS", "vIBS", "pCBS", "vCBS", "CST", "cClassTrib",
}
# Onde um campo personalizado pode ir (só informação complementar).
ALLOWED_PLACEMENTS = {"infAdic", "infCpl", "obsCont", "obsFisco", "xPed"}
# Campos sensíveis: nunca podem aparecer num layout.
SENSITIVE_LAYOUT_KEYS = {
    "senha", "password", "passwd", "token", "csc", "csc_token",
    "certificado_senha", "certificado", "pfx", "p12", "private",
    "chave_privada", "secret", "api_key", "cert",
}

UF_CODIGO = {
    "AC": "12", "AL": "27", "AP": "16", "AM": "13", "BA": "29", "CE": "23",
    "DF": "53", "ES": "32", "GO": "52", "MA": "21", "MT": "51", "MS": "50",
    "MG": "31", "PA": "15", "PB": "25", "PR": "41", "PE": "26", "PI": "22",
    "RJ": "33", "RN": "24", "RS": "43", "RO": "11", "RR": "14", "SC": "42",
    "SP": "35", "SE": "28", "TO": "17",
}


def safe_layout_name(name):
    tr("""Nome de layout: só basename .json dentro de vault/layouts/.""")
    if not name or "/" in name or "\\" in name or ".." in name:
        raise ValueError(tr("layout invalido: use só o nome, ex.: empresa-padrao.json"))
    if not name.endswith(".json"):
        raise ValueError(tr("layout deve terminar em .json"))
    path = (LAYOUTS / name).resolve()
    if path.parent != LAYOUTS.resolve():
        raise ValueError(tr("layout fora de vault/layouts/"))
    return path


def load_layout(name):
    path = safe_layout_name(name)
    if not path.exists():
        raise FileNotFoundError(f"layout nao encontrado em vault/layouts/: {name}")
    layout = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(layout, dict):
        raise ValueError(tr("layout deve ser um objeto JSON"))
    return layout, path


def validate_layout(layout):
    tr("""Rejeita layout com segredo ou com campo personalizado proibido.""")
    for key in layout:
        if str(key).lower() in SENSITIVE_LAYOUT_KEYS:
            raise ValueError(f"layout rejeitado: chave sensivel '{key}' nao pode estar no layout")
    # Varre VALORES de campo em busca de segredo óbvio (ex.: um caminho
    # de certificado). Textos descritivos (descricao/nota) são ignorados:
    # eles apenas explicam onde o segredo NÃO vai.
    def _scan(obj, skip_desc=False):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if str(k).lower() in ("descricao", "nota"):
                    continue
                _scan(v)
        elif isinstance(obj, list):
            for v in obj:
                _scan(v)
        elif isinstance(obj, str):
            low = obj.lower()
            for bad in (".pfx", ".p12", "chave_privada", "private key"):
                if bad in low:
                    raise ValueError(
                        f"layout rejeitado: valor contem '{bad}' — segredos vao "
                        "em vault.yaml, nunca no layout")
    _scan(layout)
    campos = layout.get("campos_personalizados", [])
    if not isinstance(campos, list):
        raise ValueError(tr("campos_personalizados deve ser uma lista"))
    for i, campo in enumerate(campos):
        if not isinstance(campo, dict):
            raise ValueError(f"campos_personalizados[{i}] deve ser um objeto")
        chave = str(campo.get("chave", "")).strip()
        onde = str(campo.get("onde_no_xml", "infAdic")).strip()
        if not chave or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,40}", chave):
            raise ValueError(f"campos_personalizados[{i}].chave invalida: use identificador, ex.: pedido_interno")
        if chave in PROTECTED_TAGS:
            raise ValueError(
                f"campos_personalizados[{i}].chave '{chave}' REJEITADO: "
                "tag fiscal obrigatoria/estrutural — campo personalizado nao pode sobrescreve-la")
        if onde not in ALLOWED_PLACEMENTS:
            raise ValueError(
                f"campos_personalizados[{i}].onde_no_xml '{onde}' nao permitido; "
                f"use um de: {sorted(ALLOWED_PLACEMENTS)}")
    return True


def validate_entrada(entrada):
    tr("""Campos obrigatórios NF-e 4.00 (PL 010h) na entrada da nota.""")
    faltando = []
    for campo in ("numero", "serie", "uf", "modelo"):
        if entrada.get(campo) in (None, ""):
            faltando.append(campo)
    dest = entrada.get("destinatario") or {}
    if not isinstance(dest, dict) or not dest.get("nome"):
        faltando.append("destinatario.nome")
    if not (dest.get("cnpj") or dest.get("cpf")):
        faltando.append("destinatario.cnpj ou destinatario.cpf")
    itens = entrada.get("itens") or []
    if not itens:
        # Compatibilidade com o exemplo antigo (produto único).
        if not entrada.get("produto"):
            faltando.append("itens (ou produto)")
    else:
        for i, item in enumerate(itens):
            for campo in ("produto", "cfop", "valor_unitario", "quantidade"):
                if item.get(campo) in (None, ""):
                    faltando.append(f"itens[{i}].{campo}")
    if entrada.get("valor") in (None, "") and not itens:
        faltando.append("valor")
    if faltando:
        raise ValueError(tr("entrada incompleta — faltam campos obrigatorios NF-e 4.00: ") + ", ".join(faltando))
    return True


def normalizar_itens(entrada):
    if entrada.get("itens"):
        return entrada["itens"]
    return [{
        "produto": entrada.get("produto", "PRODUTO EXEMPLO"),
        "cfop": entrada.get("cfop", "5102"),
        "quantidade": entrada.get("quantidade", 1),
        "valor_unitario": entrada.get("valor_unitario", entrada.get("valor", 0)),
    }]


def dv_chave_mod11(chave43):
    tr("""DV da chave de acesso (mod-11, pesos 2..9 da direita para a esquerda).""")
    soma, peso = 0, 2
    for dig in reversed(chave43):
        soma += int(dig) * peso
        peso = peso + 1 if peso < 9 else 2
    resto = soma % 11
    dv = 11 - resto
    return 0 if dv >= 10 else dv


def dh_brasil():
    tr("""Data-hora no formato TDateTimeUTC do XSD: YYYY-MM-DDTHH:MM:SS-03:00
    (sem microssegundos; o XSD rejeita fração de segundo e +00:00).""")
    from datetime import timedelta
    return datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%dT%H:%M:%S-03:00")


def sanitizar_texto_livre(texto):
    tr("""TString do XSD só aceita caracteres até U+00FF: troca travessão
    por hífen e remove o que estiver fora do intervalo.""")
    return "".join(c if ord(c) <= 0xFF else "-" for c in str(texto)).replace("—", "-").replace("–", "-")


def build_xml(layout, entrada, cfg):
    tr("""XML NF-e 4.00 conforme o leiaute oficial do PL_010h v1.03.

    Ordem dos elementos e grupos seguem leiauteNFe_v4.00.xsd oficial
    (ZIP enviado por Leonardo, 03/12/2026). A chave é estrutural
    (hash), mas o cDV é calculado por mod-11 e o cNF é derivado dela.
    O XML sai DRAFT (sem <Signature>) — assine antes de transmitir.
    """)
    empresa = layout.get("empresa", {})
    numero = int(entrada.get("numero", 1))
    serie = int(entrada.get("serie", 1))
    uf = str(entrada.get("uf") or cfg.get("uf", "SP")).upper()
    modelo = str(entrada.get("modelo", "55"))
    itens = normalizar_itens(entrada)
    total_valor = round(sum(float(it.get("quantidade", 1)) * float(it.get("valor_unitario", 0)) for it in itens), 2)
    if entrada.get("valor") is not None and not entrada.get("itens"):
        total_valor = round(float(entrada["valor"]), 2)
    base = f"{uf}{serie:03d}{numero:09d}{total_valor:.2f}"
    chave = "".join(c if c.isdigit() else str(ord(c) % 10)
                    for c in hashlib.sha256(base.encode()).hexdigest()[:44])[:44]
    chave = chave[:43] + str(dv_chave_mod11(chave[:43]))  # cDV correto (mod-11)
    c_nf = chave[35:43]  # cNF = dígitos 36-43 da chave
    ibs_cfg = layout.get("ibs_cbs", {}) or {}
    p_ibs = float(ibs_cfg.get("pIBS", 0.1))
    p_cbs = float(ibs_cfg.get("pCBS", 0.9))
    # Alíquota de teste IBS 0,1%: divisão UF/Município 50/50 (teste).
    p_ibs_uf = round(p_ibs / 2, 4)
    p_ibs_mun = round(p_ibs - p_ibs_uf, 4)
    v_ibs_total = round(total_valor * p_ibs / 100, 2)
    v_cbs_total = round(total_valor * p_cbs / 100, 2)
    v_ibs_uf = round(total_valor * p_ibs_uf / 100, 2)
    v_ibs_mun = round(v_ibs_total - v_ibs_uf, 2)

    root = ET.Element("NFe", {"xmlns": "http://www.portalfiscal.inf.br/nfe"})
    inf = ET.SubElement(root, "infNFe", {"Id": f"NFe{chave}", "versao": "4.00"})
    ide = ET.SubElement(inf, "ide")
    ET.SubElement(ide, "cUF").text = UF_CODIGO.get(uf, "00")
    ET.SubElement(ide, "cNF").text = c_nf
    ET.SubElement(ide, "natOp").text = str(entrada.get("natOp", "Venda"))
    ET.SubElement(ide, "mod").text = modelo
    ET.SubElement(ide, "serie").text = str(serie)
    ET.SubElement(ide, "nNF").text = str(numero)
    ET.SubElement(ide, "dhEmi").text = dh_brasil()
    ET.SubElement(ide, "tpNF").text = "1"
    ET.SubElement(ide, "idDest").text = "1"
    ET.SubElement(ide, "cMunFG").text = str(empresa.get("municipio_ibge", cfg.get("municipio_ibge", "3550308")))
    ET.SubElement(ide, "tpImp").text = "1"
    ET.SubElement(ide, "tpEmis").text = "1"
    ET.SubElement(ide, "cDV").text = chave[-1]
    ET.SubElement(ide, "tpAmb").text = "2"  # formulador sempre homologacao (tpAmb=2)
    ET.SubElement(ide, "finNFe").text = "1"
    ET.SubElement(ide, "indFinal").text = "1"
    ET.SubElement(ide, "indPres").text = "1"
    ET.SubElement(ide, "procEmi").text = "0"
    ET.SubElement(ide, "verProc").text = "fiscal-nfe-nfse-1.0"

    emit = ET.SubElement(inf, "emit")
    ET.SubElement(emit, "CNPJ").text = str(empresa.get("cnpj", cfg.get("cnpj", "99999999000191")))
    ET.SubElement(emit, "xNome").text = str(empresa.get("razao_social", cfg.get("razao_social", "EMPRESA EXEMPLO LTDA")))
    if empresa.get("nome_fantasia"):
        ET.SubElement(emit, "xFant").text = str(empresa["nome_fantasia"])
    ender = ET.SubElement(emit, "enderEmit")
    end_emp = empresa.get("endereco", {}) or {}
    ET.SubElement(ender, "xLgr").text = str(end_emp.get("logradouro", "Rua Exemplo"))
    ET.SubElement(ender, "nro").text = str(end_emp.get("numero", "0"))
    ET.SubElement(ender, "xBairro").text = str(end_emp.get("bairro", "Centro"))
    ET.SubElement(ender, "cMun").text = str(end_emp.get("codigo_ibge", empresa.get("municipio_ibge", "3550308")))
    ET.SubElement(ender, "xMun").text = str(end_emp.get("municipio", "Sao Paulo"))
    ET.SubElement(ender, "UF").text = uf
    ET.SubElement(ender, "CEP").text = str(end_emp.get("cep", "01000000"))
    if empresa.get("ie"):
        ET.SubElement(emit, "IE").text = str(empresa["ie"])
    ET.SubElement(emit, "CRT").text = str(empresa.get("crt", layout.get("regime_tributario", {}).get("crt", "1")))

    dest = entrada.get("destinatario") or {}
    d = ET.SubElement(inf, "dest")
    if dest.get("cnpj"):
        ET.SubElement(d, "CNPJ").text = str(dest["cnpj"])
    else:
        ET.SubElement(d, "CPF").text = str(dest.get("cpf", ""))
    ET.SubElement(d, "xNome").text = str(dest.get("nome", ""))
    if dest.get("endereco"):
        de = ET.SubElement(d, "enderDest")
        e = dest["endereco"]
        ET.SubElement(de, "xLgr").text = str(e.get("logradouro", ""))
        ET.SubElement(de, "nro").text = str(e.get("numero", ""))
        ET.SubElement(de, "xBairro").text = str(e.get("bairro", ""))
        ET.SubElement(de, "cMun").text = str(e.get("codigo_ibge", ""))
        ET.SubElement(de, "xMun").text = str(e.get("municipio", ""))
        ET.SubElement(de, "UF").text = str(e.get("uf", uf))
        ET.SubElement(de, "CEP").text = str(e.get("cep", ""))
    ET.SubElement(d, "indIEDest").text = "1" if dest.get("ie") else "9"
    if dest.get("ie"):
        ET.SubElement(d, "IE").text = str(dest["ie"])

    for i, item in enumerate(itens, start=1):
        qtd = float(item.get("quantidade", 1))
        v_un = float(item.get("valor_unitario", 0))
        v_prod = round(qtd * v_un, 2)
        det = ET.SubElement(inf, "det", {"nItem": str(i)})
        prod = ET.SubElement(det, "prod")
        ET.SubElement(prod, "cProd").text = str(item.get("codigo", f"{i:03d}"))
        ET.SubElement(prod, "cEAN").text = str(item.get("cEAN", "SEM GTIN"))
        ET.SubElement(prod, "xProd").text = str(item.get("produto", "PRODUTO"))
        # NCM e obrigatorio no leiaute (antes do CFOP): sem ele o XSD
        # oficial rejeita o XML. Sem NCM informado, usa 99999999.
        ET.SubElement(prod, "NCM").text = str(item.get("ncm", "99999999"))
        ET.SubElement(prod, "CFOP").text = str(item.get("cfop", "5102"))
        ET.SubElement(prod, "uCom").text = str(item.get("unidade", "UN"))
        ET.SubElement(prod, "qCom").text = f"{qtd:.4f}"
        ET.SubElement(prod, "vUnCom").text = f"{v_un:.2f}"
        ET.SubElement(prod, "vProd").text = f"{v_prod:.2f}"
        ET.SubElement(prod, "cEANTrib").text = str(item.get("cEANTrib", item.get("cEAN", "SEM GTIN")))
        ET.SubElement(prod, "uTrib").text = str(item.get("unidade", "UN"))
        ET.SubElement(prod, "qTrib").text = f"{qtd:.4f}"
        ET.SubElement(prod, "vUnTrib").text = f"{v_un:.2f}"
        ET.SubElement(prod, "indTot").text = "1"
        imposto = ET.SubElement(det, "imposto")
        icms = ET.SubElement(imposto, "ICMS")
        icms_sn = ET.SubElement(icms, "ICMSSN102")
        ET.SubElement(icms_sn, "orig").text = "0"
        ET.SubElement(icms_sn, "CSOSN").text = str(item.get("csosn", "102"))
        pis = ET.SubElement(imposto, "PIS")
        pis_outr = ET.SubElement(pis, "PISOutr")
        ET.SubElement(pis_outr, "CST").text = "99"
        ET.SubElement(pis_outr, "vBC").text = "0.00"
        ET.SubElement(pis_outr, "pPIS").text = "0.00"
        ET.SubElement(pis_outr, "vPIS").text = "0.00"
        cofins = ET.SubElement(imposto, "COFINS")
        cofins_outr = ET.SubElement(cofins, "COFINSOutr")
        ET.SubElement(cofins_outr, "CST").text = "99"
        ET.SubElement(cofins_outr, "vBC").text = "0.00"
        ET.SubElement(cofins_outr, "pCOFINS").text = "0.00"
        ET.SubElement(cofins_outr, "vCOFINS").text = "0.00"
        # IBSCBS oficial (TTribNFe): CST, cClassTrib, gIBSCBS
        # (TCIBS_NFe: vBC, gIBSUF, gIBSMun, gCBS).
        v_ibs_item = round(v_prod * p_ibs / 100, 2)
        v_cbs_item = round(v_prod * p_cbs / 100, 2)
        v_ibs_uf_item = round(v_prod * p_ibs_uf / 100, 2)
        v_ibs_mun_item = round(v_ibs_item - v_ibs_uf_item, 2)
        ibscbs = ET.SubElement(imposto, "IBSCBS")
        ET.SubElement(ibscbs, "CST").text = str(item.get("cst_ibscbs", ibs_cfg.get("CST", "000")))
        ET.SubElement(ibscbs, "cClassTrib").text = str(item.get("cClassTrib", ibs_cfg.get("cClassTrib", "000001")))
        g = ET.SubElement(ibscbs, "gIBSCBS")
        ET.SubElement(g, "vBC").text = f"{v_prod:.2f}"
        g_uf = ET.SubElement(g, "gIBSUF")
        ET.SubElement(g_uf, "pIBSUF").text = f"{p_ibs_uf:.2f}"
        ET.SubElement(g_uf, "vIBSUF").text = f"{v_ibs_uf_item:.2f}"
        g_mun = ET.SubElement(g, "gIBSMun")
        ET.SubElement(g_mun, "pIBSMun").text = f"{p_ibs_mun:.2f}"
        ET.SubElement(g_mun, "vIBSMun").text = f"{v_ibs_mun_item:.2f}"
        ET.SubElement(g, "vIBS").text = f"{v_ibs_item:.2f}"
        g_cbs = ET.SubElement(g, "gCBS")
        ET.SubElement(g_cbs, "pCBS").text = f"{p_cbs:.2f}"
        ET.SubElement(g_cbs, "vCBS").text = f"{v_cbs_item:.2f}"

    total = ET.SubElement(inf, "total")
    icms_tot = ET.SubElement(total, "ICMSTot")
    for tag in ("vBC", "vICMS", "vICMSDeson", "vFCP", "vBCST", "vST",
                "vFCPST", "vFCPSTRet"):
        ET.SubElement(icms_tot, tag).text = "0.00"
    ET.SubElement(icms_tot, "vProd").text = f"{total_valor:.2f}"
    for tag in ("vFrete", "vSeg", "vDesc", "vII", "vIPI", "vIPIDevol",
                "vPIS", "vCOFINS", "vOutro"):
        ET.SubElement(icms_tot, tag).text = "0.00"
    ET.SubElement(icms_tot, "vNF").text = f"{total_valor:.2f}"
    ibs_tot = ET.SubElement(total, "IBSCBSTot")
    ET.SubElement(ibs_tot, "vBCIBSCBS").text = f"{total_valor:.2f}"
    g_ibs = ET.SubElement(ibs_tot, "gIBS")
    g_uf = ET.SubElement(g_ibs, "gIBSUF")
    ET.SubElement(g_uf, "vDif").text = "0.00"
    ET.SubElement(g_uf, "vDevTrib").text = "0.00"
    ET.SubElement(g_uf, "vIBSUF").text = f"{v_ibs_uf:.2f}"
    g_mun = ET.SubElement(g_ibs, "gIBSMun")
    ET.SubElement(g_mun, "vDif").text = "0.00"
    ET.SubElement(g_mun, "vDevTrib").text = "0.00"
    ET.SubElement(g_mun, "vIBSMun").text = f"{v_ibs_mun:.2f}"
    ET.SubElement(g_ibs, "vIBS").text = f"{v_ibs_total:.2f}"
    ET.SubElement(g_ibs, "vCredPres").text = "0.00"
    ET.SubElement(g_ibs, "vCredPresCondSus").text = "0.00"
    g_cbs = ET.SubElement(ibs_tot, "gCBS")
    ET.SubElement(g_cbs, "vDif").text = "0.00"
    ET.SubElement(g_cbs, "vDevTrib").text = "0.00"
    ET.SubElement(g_cbs, "vCBS").text = f"{v_cbs_total:.2f}"
    ET.SubElement(g_cbs, "vCredPres").text = "0.00"
    ET.SubElement(g_cbs, "vCredPresCondSus").text = "0.00"

    transp = ET.SubElement(inf, "transp")
    ET.SubElement(transp, "modFrete").text = str(entrada.get("modFrete", "9"))
    pag = ET.SubElement(inf, "pag")
    det_pag = ET.SubElement(pag, "detPag")
    ET.SubElement(det_pag, "tPag").text = str(entrada.get("forma_pagamento", "01"))
    ET.SubElement(det_pag, "vPag").text = f"{total_valor:.2f}"

    # infAdic (ordem oficial: infCpl, obsCont, obsFisco, procRef).
    inf_adic = ET.SubElement(inf, "infAdic")
    linhas = []
    if layout.get("observacao_padrao"):
        linhas.append(str(layout["observacao_padrao"]))
    aplicados = []
    obs_cont, obs_fisco = [], []
    for campo in layout.get("campos_personalizados", []) or []:
        rotulo = campo.get("rotulo", campo["chave"])
        valor = campo.get("valor_exemplo", "")
        valor_entrada = (entrada.get("campos_personalizados") or {}).get(campo["chave"])
        if valor_entrada is not None:
            valor = valor_entrada
        aplicados.append({"chave": campo["chave"], "rotulo": rotulo,
                          "onde_no_xml": campo.get("onde_no_xml", "infAdic"),
                          "valor": str(valor)})
        texto = f"{rotulo}: {valor}"
        if campo.get("onde_no_xml") == "obsCont":
            obs_cont.append((campo["chave"][:20], texto[:255]))
        elif campo.get("onde_no_xml") == "obsFisco":
            obs_fisco.append((campo["chave"][:20], texto[:255]))
        else:
            linhas.append(texto)
    if entrada.get("xPed"):
        linhas.append(f"Pedido: {entrada['xPed']}")
    if linhas:
        ET.SubElement(inf_adic, "infCpl").text = sanitizar_texto_livre(" | ".join(linhas))[:5000]
    for x_campo, texto in obs_cont:
        obs = ET.SubElement(inf_adic, "obsCont", {"xCampo": x_campo})
        ET.SubElement(obs, "xTexto").text = texto
    for x_campo, texto in obs_fisco:
        obs = ET.SubElement(inf_adic, "obsFisco", {"xCampo": x_campo})
        ET.SubElement(obs, "xTexto").text = texto

    xml_text = ET.tostring(root, encoding="unicode")
    resumo = {
        "emitente": {
            "razao_social": empresa.get("razao_social", cfg.get("razao_social", "")),
            "nome_fantasia": empresa.get("nome_fantasia", ""),
            "cnpj_mascarado": mask_cnpj(empresa.get("cnpj", cfg.get("cnpj", ""))),
            "uf": uf,
        },
        "destinatario": {
            "nome": dest.get("nome", ""),
            "cnpj_mascarado": mask_cnpj(dest.get("cnpj", "")) if dest.get("cnpj") else "",
            "cpf_mascarado": mask_cnpj(dest.get("cpf", "")) if dest.get("cpf") else "",
        },
        "itens": [{"produto": it.get("produto"), "quantidade": it.get("quantidade"),
                   "valor_unitario": it.get("valor_unitario"), "cfop": it.get("cfop")}
                  for it in itens],
        "totais": {"vProd": total_valor, "vNF": total_valor,
                   "vIBS": round(total_valor * p_ibs / 100, 2),
                   "vCBS": round(total_valor * p_cbs / 100, 2)},
        "ibs_cbs": {"pIBS": p_ibs, "pCBS": p_cbs,
                    "nota": tr("Aliquotas de teste 2026 (IBS 0,1% + CBS 0,9%). CBS 2027 a confirmar pelo Senado ate 15/12/2026.")},
        "campos_personalizados_aplicados": aplicados,
        "observacao_padrao": layout.get("observacao_padrao", ""),
    }
    return xml_text, chave, resumo, total_valor


ESQUELETO_PHP = tr("""<?php
// Esqueleto gerado por layout_formulator.py --gerar-esqueleto
// Emissor NF-e com o layout '{layout}' (empresa) + sped-nfe.
// NÃO transmite sozinho: complete os dados, valide o XSD do PL_010h
// e rode SEMPRE em homologacao (tpAmb=2) primeiro.
require 'vendor/autoload.php';
use NFePHP\\Common\\Certificate;
use NFePHP\\NFe\\Tools;
use NFePHP\\NFe\\Make;

// 1. Certificado A1 — lido LOCALMENTE, nunca no chat nem no MCP.
$cert = Certificate::readPfx(file_get_contents('vault/certificado.pfx'), 'SENHA-DO-CERTIFICADO');
$config = json_encode([
    'atualizacao' => date('Y-m-d H:i:s'),
    'tpAmb' => 2, // 2 = homologacao. Producao só depois de validar aqui.
    'razaosocial' => '{razao}',
    'siglaUF' => '{uf}',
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
""")

ESQUELETO_TS = tr("""// Esqueleto gerado por layout_formulator.py --gerar-esqueleto
// Emissor NF-e com o layout '{layout}' (empresa) + NFeWizard (TypeScript).
// Rode SEMPRE em homologacao (ambiente: 2) primeiro.
import NFeWizard from 'nfewizard-io';
const nfeWizard = new NFeWizard();
await nfeWizard.NFE_LoadEnvironment({{
  config: {{
    dfe: {{
      pathCertificado: 'vault/certificado.pfx', // lido LOCALMENTE
      senhaCertificado: 'SENHA-DO-CERTIFICADO',
      UF: '{uf}', CPFCNPJ: 'CNPJ-DA-EMPRESA',
    }},
    nfe: {{ ambiente: 2, versaoDF: '4.00' }},
  }},
}});
await nfeWizard.NFE_ConsultaStatusServico();
// Monte o objeto NFe com os campos do layout '{layout}' e:
//   const {{ xmlEnviNFe }} = await nfeWizard.NFE_GerarXml(nfeObject);
//   await nfeWizard.NFE_SchemaValidate(xmlEnviNFe, 'NFEAutorizacao');
//   await nfeWizard.NFE_Autorizacao(xmlEnviNFe);
// Guarde o XML autorizado + protocolo.
""")


def gerar_esqueleto(layout_nome, layout):
    empresa = layout.get("empresa", {})
    doc = ROOT / "docs" / "IMPLEMENTAR-EMISSOR.md"
    corpo = f"""# Implementar um emissor com o layout `{layout_nome}`

Gerado por `scripts/local/layout_formulator.py --gerar-esqueleto`.
Layout da empresa: **{empresa.get("razao_social", "EMPRESA EXEMPLO LTDA")}**
({empresa.get("nome_fantasia", "")}) — UF {empresa.get("uf", "SP")},
regime: {layout.get("regime_tributario", {}).get("descricao", "Simples Nacional (CRT 1)")}.
Schemas: PL 010h v1.03 (13/11/2026). Homologação primeiro, sempre (tpAmb=2).

## 1. Fluxo

1. `vault_setup.py` → copie `certificado.pfx` para `vault/` → preencha
   `vault.yaml` no editor local (nunca no chat).
2. Crie o layout da empresa copiando `vault/layouts/empresa-padrao.json`
   (ver `vault/layouts/README-LAYOUTS.md`).
3. Crie `vault/entrada/<nota>.json` (número, destinatário, itens).
4. `layout_formulator.py --layout {layout_nome} --entrada <nota>.json`
   → gera `vault/saida/<numero>-layout.xml` (DRAFT, não-assinado).
5. Valide o XML contra o XSD do PL_010h com sped-nfe / NFeWizard.
6. Assine (XMLDSig) e transmita em homologação com
   `adapter_homologacao.py --emitir --entrada <nota>.json`
   ou com a tool MCP `adaptador_homologacao_emitir`.
7. Guarde XML autorizado + protocolo; gere o DANFE localmente.

## 2. Campos personalizados do layout (só em infAdic)

| Chave | Rótulo | Onde no XML |
|---|---|---|
"""
    for campo in layout.get("campos_personalizados", []) or []:
        corpo += f"| `{campo.get('chave')}` | {campo.get('rotulo', '')} | {campo.get('onde_no_xml', 'infAdic')} |\n"
    corpo += f"""
> Campos personalizados NUNCA sobrescrevem tag fiscal obrigatória
> (ide, emit, dest, det, total, transp, pag, IBSCBS). O formulador
> rejeita qualquer tentativa.

## 3. Esqueleto PHP — sped-nfe

```php
{ESQUELETO_PHP.format(layout=layout_nome, razao=empresa.get("razao_social", "EMPRESA EXEMPLO LTDA"), uf=empresa.get("uf", "SP"))}
```

## 4. Esqueleto TypeScript — NFeWizard

```ts
{ESQUELETO_TS.format(layout=layout_nome, uf=empresa.get("uf", "SP"))}
```

## 5. Editor XML visual

Abra `editor/editor.html` no navegador (arquivo local, sem rede):
aba Formulário para editar emitente/destinatário/itens/totais/IBS-CBS,
aba Árvore para navegar o XML, aba Código para revisar e exportar, e
aba Validação XSD (estrutural no navegador + instruções da validação
oficial via `validar_xml_xsd`). O editor não carrega vault, .pfx ou senha.

## 6. Limites honestos

- O XML gerado segue o leiaute oficial do PL 010h (cNF, cEAN, gIBSCBS,
  ICMSTot completo) e já é validado contra o XSD pelo formulador; a
  chave de acesso é estrutural — a chave real, com cDV correto, é
  gerada pela biblioteca emissora. O XML sai DRAFT (sem <Signature>),
  que o XSD exige — assine antes de transmitir.
- Homologação não tem valor fiscal. Produção é bloqueada neste adaptador.
- IBS/CBS: alíquotas de teste 2026 (0,1% + 0,9%); CBS 2027 a confirmar.
"""
    doc.write_text(corpo, encoding="utf-8")
    return str(doc)


def main():
    ap = argparse.ArgumentParser(description=tr("Formulador de layout NF-e da empresa (local, sem segredos em log)."))
    ap.add_argument("--layout", default="empresa-padrao.json", help=tr("Nome do layout em vault/layouts/"))
    ap.add_argument("--entrada", help=tr("Nome do JSON em vault/entrada/"))
    ap.add_argument("--saida", help=tr("Nome do XML em vault/saida/ (padrao: <numero>-layout.xml)"))
    ap.add_argument("--dry-run", action="store_true", help=tr("Só valida layout+entrada, não grava XML."))
    ap.add_argument("--json", action="store_true", help=tr("Saída em JSON redigido."))
    ap.add_argument("--gerar-esqueleto", action="store_true", help=tr("Gera docs/IMPLEMENTAR-EMISSOR.md e sai."))
    args = ap.parse_args()

    try:
        layout, _ = load_layout(args.layout)
        validate_layout(layout)
    except Exception as exc:
        print_json(result_erro(str(exc)))
        return 2

    if args.gerar_esqueleto:
        doc = gerar_esqueleto(args.layout, layout)
        print_json(result_ok(modo="esqueleto", documento=doc, layout=args.layout))
        return 0

    if not args.entrada:
        print_json(result_erro(tr("--entrada é obrigatório (nome do JSON em vault/entrada/)")))
        return 2
    try:
        entrada, _ = load_entrada(args.entrada)
        validate_entrada(entrada)
    except Exception as exc:
        print_json(result_erro(str(exc)))
        return 2

    cfg = load_vault_yaml() if VAULT.joinpath("vault.yaml").exists() else {}
    # O formulador NÃO exige vault completo: o layout traz os dados da
    # empresa (placeholders no exemplo). O adaptador exige vault completo.
    try:
        xml_text, chave, resumo, total = build_xml(layout, entrada, cfg)
    except Exception as exc:
        print_json(result_erro(str(exc)))
        return 2

    if args.dry_run:
        print_json(result_ok(modo="dry-run", layout=args.layout, entrada=args.entrada,
                             chave_mascarada=mask_chave(chave), resumo=resumo))
        return 0
    SAIDA.mkdir(parents=True, exist_ok=True)
    out_name = args.saida or f"{entrada.get('numero', 1)}-layout.xml"
    if "/" in out_name or ".." in out_name or not out_name.endswith(".xml"):
        print_json(result_erro(tr("saida invalida: use só o nome .xml em vault/saida/")))
        return 2
    out_path = SAIDA / out_name
    out_path.write_text(tr("<!-- DRAFT — XML NAO ASSINADO. Assine com xmlsec1/sped-nfe/NFeWizard antes de transmitir. -->\n") + xml_text, encoding="utf-8")
    # Validacao XSD oficial (PL_010h) do XML gerado — melhor esforco:
    # nunca impede a geracao, mas o resultado vai no JSON.
    validacao = None
    try:
        import subprocess as _sp
        proc = _sp.run([sys.executable, str(Path(__file__).resolve().parent / "validate_xsd.py"),
                        "--xml", out_name, "--tipo", "nfe", "--json"],
                       capture_output=True, text=True, timeout=60)
        validacao = json.loads((proc.stdout or "").strip())
    except Exception:
        validacao = {"status": "erro", "erro": tr("validate_xsd.py nao executou")}
    print_json(result_ok(modo="DRAFT", layout=args.layout, entrada=args.entrada,
                         arquivo=out_name, chave_mascarada=mask_chave(chave),
                         valor_total=total, resumo=resumo, validacao_xsd=validacao,
                         aviso=tr("XML NAO ASSINADO (DRAFT). Valide contra o XSD do PL_010h e assine antes de transmitir.")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
