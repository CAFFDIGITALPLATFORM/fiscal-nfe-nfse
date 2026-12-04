#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""sign_nfe.py — monta XML NF-e 55 a partir de vault/entrada/*.json.

Lê vault.yaml + certificado.pfx LOCALMENTE (fora do contexto da IA).
Nunca imprime senha, token, .pfx ou CNPJ completo — só chave mascarada.

O XML segue o leiaute oficial do PL_010h v1.03 (via layout_formulator):
o unico erro esperado contra o XSD oficial e a falta de <Signature>.
Assinatura: tenta xmlsec1 se instalado; senão gera XML DRAFT
(não-assinado, marcado) e explica que falta assinar com sped-nfe /
NFeWizard — não finge que assinou.

Uso:
    python3 scripts/local/sign_nfe.py --entrada exemplo-nfe-001.json [--dry-run] [--json]
Saída: vault/saida/<numero>-draft.xml  ou  vault/saida/<numero>-assinado.xml
       + JSON redigido no stdout.
""")
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import (  # noqa: E402
    SAIDA, load_vault_yaml, load_entrada, mask_chave, mask_cnpj,
    print_json, result_ok, result_erro, vault_completo, vault_status,
)


def _layout_para_entrada(cfg, entrada):
    tr("""Layout da empresa para gerar o XML: empresa-padrao.json se existir,
    senao um layout padrao montado a partir de vault.yaml (placeholders).""")
    try:
        from layout_formulator import load_layout, validate_layout  # noqa
        layout, _ = load_layout("empresa-padrao.json")
        validate_layout(layout)
        return layout
    except Exception:
        pass
    return {
        "empresa": {
            "razao_social": cfg.get("razao_social", "EMPRESA EXEMPLO LTDA"),
            "nome_fantasia": cfg.get("nome_fantasia", ""),
            "cnpj": cfg.get("cnpj", "99999999000191"),
            "ie": cfg.get("ie", ""),
            "municipio_ibge": cfg.get("municipio_ibge", "3550308"),
            "endereco": {"logradouro": "Rua Exemplo", "numero": "0",
                         "bairro": "Centro", "codigo_ibge": cfg.get("municipio_ibge", "3550308"),
                         "municipio": "Sao Paulo", "uf": cfg.get("uf", "SP"), "cep": "01000000"},
            "crt": "1",
        },
        "campos_personalizados": [],
        "observacao_padrao": tr("Nota emitida em homologacao - sem valor fiscal."),
        "regime_tributario": {"crt": "1"},
        "ibs_cbs": {"pIBS": 0.1, "pCBS": 0.9, "CST": "000", "cClassTrib": "000001"},
    }


def _normalizar_entrada(entrada):
    tr("""Entrada simples (produto/valor) -> formato do layout_formulator
    (destinatario + itens), com placeholders 999... quando ausentes.""")
    ent = dict(entrada)
    if not ent.get("destinatario"):
        ent["destinatario"] = {"nome": "CLIENTE EXEMPLO LTDA",
                               "cnpj": "99999999000191"}
    if not ent.get("itens"):
        ent["itens"] = [{
            "produto": ent.get("produto", "PRODUTO EXEMPLO"),
            "cfop": ent.get("cfop", "5102"),
            "quantidade": ent.get("quantidade", 1),
            "valor_unitario": ent.get("valor_unitario", ent.get("valor", 0)),
        }]
    return ent


def build_xml(cfg, entrada):
    tr("""XML NF-e 4.00 conforme o leiaute oficial do PL_010h v1.03.

    Delega para layout_formulator.build_xml (o mesmo codigo usado pelo
    editor/adaptador): cNF, cEAN, gIBSCBS, ICMSTot completo, dhEmi no
    formato do XSD e cDV mod-11. O XML sai DRAFT (sem <Signature>) —
    assine antes de transmitir. O unico erro esperado contra o XSD
    oficial e a falta de <Signature>.
    """)
    from layout_formulator import build_xml as _build_layout_xml
    layout = _layout_para_entrada(cfg, entrada)
    xml_text, chave, _resumo, _total = _build_layout_xml(
        layout, _normalizar_entrada(entrada), cfg)
    return xml_text, chave


def _build_xml_minimo_legado(cfg, entrada):
    tr("""LEGADO — XML minimo, estrutural, NAO conforme o PL_010h.
    Mantido apenas como referencia; build_xml() nao o usa mais.
    Nao transmitir XML gerado por esta funcao: o XSD oficial o rejeita
    (faltam cNF, cEAN, imposto, transp, pag, ICMSTot completo).""")
    numero = int(entrada.get("numero", 1))
    serie = int(entrada.get("serie", 1))
    uf = entrada.get("uf") or cfg.get("uf", "SP")
    valor = float(entrada.get("valor", 0))
    # Chave de acesso fictícia/estrutural: 44 dígitos a partir de hash
    # (a chave real é gerada pela lib com cDV correto — conferir).
    base = f"{uf}{serie:03d}{numero:09d}{valor:.2f}"
    chave = (hashlib.sha256(base.encode()).hexdigest()[:44])
    chave = "".join(c if c.isdigit() else str(ord(c) % 10) for c in chave)[:44]
    root = ET.Element("NFe", {"xmlns": "http://www.portalfiscal.inf.br/nfe"})
    inf = ET.SubElement(root, "infNFe", {"Id": f"NFe{chave}", "versao": "4.00"})
    ide = ET.SubElement(inf, "ide")
    ET.SubElement(ide, "cUF").text = "35" if uf == "SP" else "00"
    ET.SubElement(ide, "natOp").text = "Venda"
    ET.SubElement(ide, "mod").text = str(entrada.get("modelo", "55"))
    ET.SubElement(ide, "serie").text = str(serie)
    ET.SubElement(ide, "nNF").text = str(numero)
    ET.SubElement(ide, "dhEmi").text = datetime.now(timezone.utc).isoformat()
    ET.SubElement(ide, "tpAmb").text = "2" if (entrada.get("ambiente") or cfg.get("ambiente")) == "homologacao" else "1"
    ET.SubElement(ide, "tpNF").text = "1"
    emit = ET.SubElement(inf, "emit")
    ET.SubElement(emit, "CNPJ").text = str(cfg.get("cnpj", "99999999000191"))
    ET.SubElement(emit, "xNome").text = str(cfg.get("razao_social", "EMPRESA EXEMPLO LTDA"))
    det = ET.SubElement(inf, "det", {"nItem": "1"})
    prod = ET.SubElement(det, "prod")
    ET.SubElement(prod, "cProd").text = "001"
    ET.SubElement(prod, "xProd").text = str(entrada.get("produto", "PRODUTO EXEMPLO"))
    ET.SubElement(prod, "CFOP").text = str(entrada.get("cfop", "5102"))
    ET.SubElement(prod, "vUnCom").text = f"{float(entrada.get('valor_unitario', valor)):.2f}"
    ET.SubElement(prod, "vProd").text = f"{valor:.2f}"
    total = ET.SubElement(inf, "total")
    icms_tot = ET.SubElement(total, "ICMSTot")
    ET.SubElement(icms_tot, "vNF").text = f"{valor:.2f}"
    # IBS/CBS (janeiro/2027) — campos presentes, valores a parametrizar pela lib/contador.
    ibs = ET.SubElement(inf, "IBSCBS")
    ET.SubElement(ibs, "CST").text = "000"
    ET.SubElement(ibs, "cClassTrib").text = "000001"
    return ET.tostring(root, encoding="unicode"), chave


def main():
    ap = argparse.ArgumentParser(description=tr("Monta XML NF-e a partir de vault/entrada/*.json (local, sem segredos em log)."))
    ap.add_argument("--entrada", required=True, help=tr("Nome do JSON em vault/entrada/, ex.: exemplo-nfe-001.json"))
    ap.add_argument("--dry-run", action="store_true", help=tr("Só valida vault+entrada, não grava XML."))
    ap.add_argument("--json", action="store_true", help=tr("Saída em JSON redigido."))
    args = ap.parse_args()

    if not vault_completo():
        print_json(result_erro(tr("vault incompleto"), faltando=vault_status()["faltando"]))
        return 2
    try:
        entrada, _ = load_entrada(args.entrada)
    except Exception as exc:
        print_json(result_erro(str(exc)))
        return 2
    cfg = load_vault_yaml()
    xml_text, chave = build_xml(cfg, entrada)
    if args.dry_run:
        print_json(result_ok(modo="dry-run", chave_mascarada=mask_chave(chave),
                             cnpj_mascarado=mask_cnpj(cfg.get("cnpj", "")),
                             numero=entrada.get("numero"), valor=entrada.get("valor")))
        return 0
    SAIDA.mkdir(parents=True, exist_ok=True)
    numero = entrada.get("numero", 1)
    signed = False
    if shutil.which("xmlsec1"):
        # xmlsec1 assina envelopado; se falhar, cai para DRAFT (honesto).
        draft = SAIDA / f"{numero}-draft.xml"
        draft.write_text(xml_text, encoding="utf-8")
        proc = subprocess.run(["xmlsec1", "--sign", "--output",
                               str(SAIDA / f"{numero}-assinado.xml"), str(draft)],
                              capture_output=True, timeout=30)
        signed = proc.returncode == 0 and (SAIDA / f"{numero}-assinado.xml").exists()
        out_file = SAIDA / (f"{numero}-assinado.xml" if signed else f"{numero}-draft.xml")
    else:
        out_file = SAIDA / f"{numero}-draft.xml"
        out_file.write_text(xml_text, encoding="utf-8")
    print_json(result_ok(
        modo="assinado" if signed else "DRAFT",
        leiaute="PL_010h v1.03 (layout_formulator)",
        numero=numero,
        arquivo=str(out_file.name),
        chave_mascarada=mask_chave(chave),
        cnpj_mascarado=mask_cnpj(cfg.get("cnpj", "")),
        aviso=None if signed else tr("XML NAO ASSINADO (DRAFT): xmlsec1 nao encontrado. Assine com sped-nfe/NFeWizard antes de transmitir. Nao transmita DRAFT.")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
