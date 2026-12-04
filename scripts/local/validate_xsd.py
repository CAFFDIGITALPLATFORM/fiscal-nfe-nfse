#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""validate_xsd.py — validação de XML fiscal contra XSDs oficiais (LOCAL).

Só este script (e os demais em scripts/local/) lê vault/. A IA/MCP nunca
veem senha, .pfx, token CSC ou conteúdo da vault: o MCP passa só o nome
do arquivo e recebe o JSON redigido daqui.

XSDs em data/schemas/PL_010h_v1.03/ (ver MANIFEST.json):
  - ZIP oficial do PL 010h v1.03, enviado por Leonardo em 03/12/2026
    (workspace/user/files/PL_010h_v1.03.zip, sha256 bcbf6b27...):
    9 XSDs oficiais — leiauteNFe/nfe (com o delta das NTs 2026.005-008:
    tpRegimeIBSCBS, vUnComLiq, vProdLiq, gTribSN) e os eventos
    110001/110300/412140 (e110001/e110300/e412140_v1.00.xsd).
  - O ZIP NÃO traz enviNFe, consSitNFe, inutNFe, envEvento, retornos:
    esses 22 XSDs são de espelhos verificados (nfelib, guaracai),
    HTTP 200, com sha256 no manifest. O espelho sped-nfe deu 404.
  - A saída JSON diz a origem de cada XSD usado (xsd_origem:
    oficial_zip_PL_010h | espelho_nfelib | espelho_guaracai).
  - Se um XSD não existir, a validação é ESTRUTURAL apenas e diz isso.

Valida com lxml.etree.XMLSchema e, em complemento, checagens
estruturais PL 010h: tags obrigatórias, tpAmb, versão 4.00, chave
44 dígitos + DV (mod-11), totais (vNF = soma de vProd), IBSCBS
presente (aviso jan/2027), assinatura presente (DRAFT se ausente).

Saída JSON redigida: {valido, xsd_usado, xsd_status, modo, erros[],
avisos[], estrutural:{...}}. Nunca imprime CNPJ/senha.

Uso:
    python3 scripts/local/validate_xsd.py --xml 1-layout.xml [--tipo auto|nfe|enviNFe|evento|inutilizacao] [--json] [--dry-run]
    --xml aceita só o nome .xml em vault/saida/ ou vault/entrada/.
""")
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import SAIDA, ENTRADA, print_json, result_ok, result_erro  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
SCHEMA_DIR = ROOT / "data" / "schemas" / "PL_010h_v1.03"
NS = "{http://www.portalfiscal.inf.br/nfe}"
DS_NS = "{http://www.w3.org/2000/09/xmldsig#}"

# Raiz do XML -> XSD de validação (o XSD inclui o leiaute correspondente).
XSD_POR_RAIZ = {
    "NFe": "nfe_v4.00.xsd",
    "enviNFe": "enviNFe_v4.00.xsd",
    "retEnviNFe": "retEnviNFe_v4.00.xsd",
    "consSitNFe": "consSitNFe_v4.00.xsd",
    "retConsSitNFe": "retConsSitNFe_v4.00.xsd",
    "consReciNFe": "consReciNFe_v4.00.xsd",
    "retConsReciNFe": "retConsReciNFe_v4.00.xsd",
    "consStatServ": "consStatServ_v4.00.xsd",
    "retConsStatServ": "retConsStatServ_v4.00.xsd",
    "envEvento": "envEvento_v1.00.xsd",
    "retEnvEvento": "retEnvEvento_v1.00.xsd",
    "procEventoNFe": "procEventoNFe_v1.00.xsd",
    "inutNFe": "inutNFe_v4.00.xsd",
    "retInutNFe": "retInutNFe_v4.00.xsd",
    "procInutNFe": "procInutNFe_v4.00.xsd",
    "procNFe": "procNFe_v4.00.xsd",
}
XSD_POR_TIPO = {
    "nfe": "nfe_v4.00.xsd",
    "enviNFe": "enviNFe_v4.00.xsd",
    "evento": "envEvento_v1.00.xsd",
    "envEvento": "envEvento_v1.00.xsd",
    "inutilizacao": "inutNFe_v4.00.xsd",
    "inutNFe": "inutNFe_v4.00.xsd",
    "consulta": "consSitNFe_v4.00.xsd",
    "status": "consStatServ_v4.00.xsd",
}
# tpEvento -> XSD oficial do detEvento (ZIP PL_010h). O envelope
# envEvento é validado pelo XSD de espelho; o detEvento específico,
# pelo XSD oficial correspondente.
XSD_DET_EVENTO = {
    "110001": "e110001_v1.00.xsd",
    "110300": "e110300_v1.00.xsd",
    "412140": "e412140_v1.00.xsd",
}


def origem_xsd(nome):
    tr("""Origem de um XSD segundo o MANIFEST.json (oficial ou espelho).""")
    try:
        manifest = json.loads((SCHEMA_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
        return manifest.get("arquivos", {}).get(nome, {}).get("origem", "desconhecida")
    except Exception:
        return "desconhecida"
REQUIRED_TAGS_NFE = ["ide", "emit", "dest", "det", "total", "transp", "pag"]


def safe_xml_name(name):
    if not name or "/" in name or "\\" in name or ".." in name or not name.endswith(".xml"):
        raise ValueError(tr("xml invalido: use só o nome .xml em vault/saida/ ou vault/entrada/"))
    for base in (SAIDA, ENTRADA):
        p = (base / name).resolve()
        if p.parent == base.resolve() and p.exists():
            return p
    raise FileNotFoundError(f"XML nao encontrado em vault/saida/ ou vault/entrada/: {name}")


def dv_chave(chave43):
    tr("""DV da chave de acesso (mod-11, pesos 2..9 da direita para a esquerda).""")
    soma, peso = 0, 2
    for dig in reversed(chave43):
        soma += int(dig) * peso
        peso = peso + 1 if peso < 9 else 2
    resto = soma % 11
    dv = 11 - resto
    return 0 if dv >= 10 else dv


def checagem_estrutural(root, tipo):
    tr("""Checagens PL 010h independentes do XSD. Devolve (erros, avisos, info).""")
    erros, avisos, info = [], [], {}
    tag = root.tag.replace(NS, "").replace("{http://www.w3.org/2001/XMLSchema}", "")
    info["raiz"] = tag
    if tag == "NFe":
        inf = root.find(f"{NS}infNFe")
        if inf is None:
            erros.append({"campo": "infNFe", "mensagem": "falta <infNFe versao=\"4.00\">"})
            return erros, avisos, info
        info["versao"] = inf.get("versao")
        if inf.get("versao") != "4.00":
            erros.append({"campo": "infNFe/@versao", "mensagem": f"versao {inf.get('versao')} (esperado 4.00)"})
        faltando = [t for t in REQUIRED_TAGS_NFE if inf.find(f"{NS}{t}") is None]
        if faltando:
            erros.append({"campo": "tags_obrigatorias", "mensagem": tr("faltam tags obrigatorias: ") + ", ".join(faltando)})
        info["tags_faltando"] = faltando
        ide = inf.find(f"{NS}ide")
        if ide is not None:
            tp = ide.findtext(f"{NS}tpAmb")
            info["tpAmb"] = tp
            if tp not in ("1", "2"):
                erros.append({"campo": "ide/tpAmb", "mensagem": f"tpAmb invalido: {tp}"})
            elif tp == "1":
                avisos.append(tr("tpAmb=1 (producao) — este pacote valida, mas só transmite em producao pelo fluxo de producao."))
        chave = (inf.get("Id") or "")[3:] if inf.get("Id", "").startswith("NFe") else ""
        info["chave_mascarada"] = "***" + chave[-4:] if len(chave) >= 4 else "***"
        if chave:
            if not re.fullmatch(r"\d{44}", chave):
                erros.append({"campo": "infNFe/@Id", "mensagem": tr("chave de acesso deve ter 44 digitos")})
            elif dv_chave(chave[:43]) != int(chave[43]):
                erros.append({"campo": "infNFe/@Id", "mensagem": tr("DV da chave de acesso invalido (mod-11)")})
        # Totais: vNF deve ser a soma de vProd.
        soma = 0.0
        for det in inf.findall(f"{NS}det"):
            v = det.find(f"{NS}prod/{NS}vProd")
            if v is not None and v.text:
                try:
                    soma += float(v.text)
                except ValueError:
                    pass
        icms_tot = inf.find(f"{NS}total/{NS}ICMSTot")
        vnf = None
        if icms_tot is not None:
            el = icms_tot.find(f"{NS}vNF")
            if el is not None and el.text:
                try:
                    vnf = float(el.text)
                except ValueError:
                    pass
        info["soma_vProd"] = round(soma, 2)
        info["vNF"] = vnf
        if vnf is not None and abs(round(soma, 2) - vnf) > 0.01:
            erros.append({"campo": "total/ICMSTot/vNF",
                          "mensagem": f"vNF {vnf:.2f} difere da soma de vProd {soma:.2f}"})
        n_ibs = len(inf.findall(f".//{NS}IBSCBS"))
        info["itens_com_ibscbs"] = n_ibs
        if n_ibs == 0:
            avisos.append(tr("sem grupo IBSCBS — obrigatorio para jan/2027 (NT 2025.002 / PL 010h)."))
        if root.find(f".//{DS_NS}Signature") is None:
            avisos.append(tr("XML nao assinado (DRAFT) — assine com xmlsec1/sped-nfe/NFeWizard antes de transmitir."))
            info["assinado"] = False
        else:
            info["assinado"] = True
    elif tag == "envEvento":
        for ev in root.findall(f"{NS}evento/{NS}infEvento"):
            tp = ev.findtext(f"{NS}tpEvento")
            info.setdefault("tpEvento", []).append(tp)
            if tp not in ("110110", "110111", "110140", "210200", "210210", "210220", "210240", "110300", "412140"):
                avisos.append(f"tpEvento {tp} nao esta na lista conhecida deste pacote — conferir no MOC.")
        if root.find(f".//{DS_NS}Signature") is None:
            avisos.append(tr("evento nao assinado (DRAFT) — assine antes de transmitir."))
    elif tag == "inutNFe":
        inf = root.find(f"{NS}infInut")
        if inf is None:
            erros.append({"campo": "infInut", "mensagem": tr("falta <infInut>")})
        else:
            for campo in ("tpAmb", "xServ", "cUF", "ano", "mod", "serie", "nNFIni", "nNFFin", "xJust"):
                if inf.find(f"{NS}{campo}") is None:
                    erros.append({"campo": f"infInut/{campo}", "mensagem": f"falta {campo}"})
    return erros, avisos, info


def validar(path, tipo="auto"):
    try:
        from lxml import etree
    except ImportError:
        return result_erro(tr("lxml nao instalado no ambiente local"))
    try:
        doc = etree.parse(str(path))
    except Exception as exc:
        return {"status": "erro", "arquivo": path.name, "valido": False,
                "xsd_usado": None, "xsd_status": "nao_aplicavel",
                "modo": "parse", "erros": [{"linha": None, "mensagem": f"XML invalido (parse): {exc}"}],
                "avisos": [], "estrutural": {}}
    root = doc.getroot()
    raiz = etree.QName(root).localname
    xsd_nome = None
    if tipo and tipo != "auto":
        xsd_nome = XSD_POR_TIPO.get(tipo)
        if not xsd_nome:
            return result_erro(f"tipo desconhecido: {tipo} (use auto|nfe|enviNFe|evento|inutilizacao|consulta|status)")
    else:
        xsd_nome = XSD_POR_RAIZ.get(raiz)
    erros_est, avisos_est, info = checagem_estrutural(root, tipo)
    if not xsd_nome:
        return {"status": "ok", "arquivo": path.name, "valido": not erros_est,
                "xsd_usado": None, "xsd_status": "nao_encontrado", "xsd_origem": None,
                "modo": "estrutural_apenas",
                "erros": erros_est,
                "avisos": avisos_est + [f"Sem XSD para raiz <{raiz}> — validacao estrutural apenas."],
                "estrutural": info}
    xsd_path = SCHEMA_DIR / xsd_nome
    xsd_origem = origem_xsd(xsd_nome)
    if not xsd_path.exists():
        return {"status": "ok", "arquivo": path.name, "valido": not erros_est,
                "xsd_usado": xsd_nome, "xsd_status": "ausente", "xsd_origem": xsd_origem,
                "modo": "estrutural_apenas",
                "erros": erros_est,
                "avisos": avisos_est + [f"XSD ausente ({xsd_nome}) — validacao estrutural apenas."],
                "estrutural": info}
    try:
        schema = etree.XMLSchema(etree.parse(str(xsd_path)))
    except Exception as exc:
        return {"status": "ok", "arquivo": path.name, "valido": not erros_est,
                "xsd_usado": xsd_nome, "xsd_status": "xsd_invalido", "xsd_origem": xsd_origem,
                "modo": "estrutural_apenas",
                "erros": erros_est,
                "avisos": avisos_est + [f"XSD {xsd_nome} nao carrega no lxml: {str(exc)[:200]}"],
                "estrutural": info}
    valido_xsd = schema.validate(doc)
    erros_xsd = [{"linha": e.line, "mensagem": e.message} for e in schema.error_log]
    avisos = list(avisos_est)
    if xsd_origem == "oficial_zip_PL_010h":
        avisos.append(f"XSD {xsd_nome} OFICIAL do PL_010h v1.03 (ZIP enviado por Leonardo).")
    else:
        avisos.append(f"XSD {xsd_nome} de ESPELHO verificado ({xsd_origem}) — nao esta no ZIP oficial do PL_010h.")
    # detEvento específico: eventos 110001/110300/412140 têm XSD oficial
    # próprio no ZIP (e110001/e110300/e412140). Valida o fragmento.
    det_info = None
    if raiz == "envEvento":
        for inf_ev in root.findall(f"{NS}evento/{NS}infEvento"):
            tp = inf_ev.findtext(f"{NS}tpEvento")
            det_xsd = XSD_DET_EVENTO.get(tp)
            if not det_xsd:
                continue
            det = inf_ev.find(f"{NS}detEvento")
            if det is None:
                continue
            det_path = SCHEMA_DIR / det_xsd
            if not det_path.exists():
                det_info = {"tpEvento": tp, "xsd": det_xsd, "valido": None,
                            "erros": [{"mensagem": tr("XSD do detEvento ausente")}]}
                continue
            try:
                det_schema = etree.XMLSchema(etree.parse(str(det_path)))
                det_doc = etree.ElementTree(__import__("copy").deepcopy(det))
                det_valido = det_schema.validate(det_doc)
                det_info = {"tpEvento": tp, "xsd": det_xsd,
                            "xsd_origem": origem_xsd(det_xsd),
                            "valido": bool(det_valido),
                            "erros": [{"linha": e.line, "mensagem": e.message}
                                      for e in det_schema.error_log]}
                if not det_valido:
                    erros_xsd.extend(det_info["erros"])
            except Exception as exc:
                det_info = {"tpEvento": tp, "xsd": det_xsd, "valido": None,
                            "erros": [{"mensagem": f"nao foi possivel validar detEvento: {str(exc)[:200]}"}]}
    resultado = {"status": "ok", "arquivo": path.name,
                 "valido": bool(valido_xsd and not erros_est and (det_info is None or det_info.get("valido") is not False)),
                 "xsd_usado": xsd_nome, "xsd_status": "ok", "xsd_origem": xsd_origem,
                 "modo": "xsd+lxml+estrutural",
                 "erros": erros_xsd + erros_est,
                 "avisos": avisos, "estrutural": info}
    if det_info is not None:
        resultado["det_evento"] = det_info
    return resultado


def main():
    ap = argparse.ArgumentParser(description=tr("Valida XML fiscal contra XSDs oficiais (local, sem segredos em log)."))
    ap.add_argument("--xml", required=True, help=tr("Nome do .xml em vault/saida/ ou vault/entrada/"))
    ap.add_argument("--tipo", default="auto", help="auto|nfe|enviNFe|evento|inutilizacao|consulta|status")
    ap.add_argument("--json", action="store_true", help=tr("Saída em JSON redigido."))
    ap.add_argument("--dry-run", action="store_true", help=tr("Só lista o XSD que seria usado, sem validar."))
    args = ap.parse_args()
    try:
        path = safe_xml_name(args.xml)
    except Exception as exc:
        print_json(result_erro(str(exc)))
        return 2
    if args.dry_run:
        print_json(result_ok(modo="dry-run", arquivo=args.xml, tipo=args.tipo,
                             xsd_dir=str(SCHEMA_DIR), xsd_existe=SCHEMA_DIR.exists(),
                             aviso=tr("Dry-run: XSDs do PL_010h v1.03 presentes em data/schemas/PL_010h_v1.03/ (9 oficiais do ZIP + 22 de espelho verificado, ver MANIFEST.json).")))
        return 0
    print_json(validar(path, args.tipo))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
