#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""editor_layout.py — operações do editor XML visual sobre vault/layouts/ e vault/saida/ (LOCAL).

Só este script (e os demais em scripts/local/) lê/escreve vault/.
A IA/MCP nunca veem senha, .pfx, token CSC ou conteúdo da vault: o MCP
chama este script por subprocesso, passando só nomes de arquivo, e o
JSON de layout (quando há) chega via stdin — nunca em argv/log.

Subcomandos:
    --listar                  lista layouts em vault/layouts/
    --carregar <nome.json>    devolve o layout (sem segredos — recusado se houver)
    --salvar <nome.json>      lê o JSON do layout do stdin e grava em vault/layouts/
    --validar-xml <nome.xml>  valida tags obrigatórias NF-e 4.00 (PL 010h)
                              de um XML em vault/saida/
    --json  saída em JSON redigido.
""")
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import (  # noqa: E402
    VAULT, SAIDA, print_json, result_ok, result_erro,
)
from layout_formulator import (  # noqa: E402
    LAYOUTS, SENSITIVE_LAYOUT_KEYS, validate_layout, safe_layout_name,
)

REQUIRED_TAGS = ["ide", "emit", "dest", "det", "total", "transp", "pag"]
NS = "{http://www.portalfiscal.inf.br/nfe}"


def listar():
    LAYOUTS.mkdir(parents=True, exist_ok=True)
    layouts = []
    for path in sorted(LAYOUTS.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            layouts.append({
                "nome": path.name,
                "empresa": (data.get("empresa", {}) or {}).get("razao_social", ""),
                "campos_personalizados": len(data.get("campos_personalizados", []) or []),
            })
        except Exception:
            layouts.append({"nome": path.name, "erro": tr("layout invalido (JSON quebrado)")})
    return result_ok(layouts=layouts, total=len(layouts))


def carregar(nome):
    try:
        path = safe_layout_name(nome)
    except Exception as exc:
        return result_erro(str(exc))
    if not path.exists():
        return result_erro(f"layout nao encontrado em vault/layouts/: {nome}")
    try:
        layout = json.loads(path.read_text(encoding="utf-8"))
        validate_layout(layout)
    except Exception as exc:
        return result_erro(str(exc))
    # Nunca devolver segredo: validate_layout já rejeita, mas redige
    # qualquer chave sensível que tenha escapado (defesa em profundidade).
    layout = {k: v for k, v in layout.items()
              if str(k).lower() not in SENSITIVE_LAYOUT_KEYS}
    return result_ok(layout=layout, nome=nome)


def salvar(nome):
    try:
        path = safe_layout_name(nome)
    except Exception as exc:
        return result_erro(str(exc))
    raw = sys.stdin.read()
    try:
        layout = json.loads(raw)
    except Exception:
        return result_erro(tr("stdin nao e um JSON valido de layout"))
    if not isinstance(layout, dict):
        return result_erro(tr("layout deve ser um objeto JSON"))
    # Rejeita CNPJ/CPF reais (só placeholder 999... é aceito) e segredos.
    empresa = layout.get("empresa", {}) or {}
    for campo in ("cnpj", "cpf"):
        valor = re.sub(r"\D", "", str(empresa.get(campo, "")))
        if valor and not valor.startswith("999"):
            return result_erro(
                f"layout rejeitado: {campo} real nao pode passar pelo MCP. "
                "Preencha CNPJ/CPF reais só no editor local (editor.html) "
                "ou direto em vault/layouts/, fora do chat.")
    try:
        validate_layout(layout)
    except Exception as exc:
        return result_erro(str(exc))
    LAYOUTS.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(layout, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result_ok(nome=nome, salvo=True,
                     campos_personalizados=len(layout.get("campos_personalizados", []) or []))


def validar_xml(nome):
    if not nome or "/" in nome or "\\" in nome or ".." in nome or not nome.endswith(".xml"):
        return result_erro(tr("arquivo invalido: use só o nome .xml em vault/saida/"))
    path = (SAIDA / nome).resolve()
    if path.parent != SAIDA.resolve() or not path.exists():
        return result_erro(f"XML nao encontrado em vault/saida/: {nome}")
    try:
        root = ET.parse(path).getroot()
    except Exception as exc:
        return result_erro(f"XML invalido (parse): {exc}")
    tag = root.tag.replace(NS, "")
    if tag != "NFe":
        return result_erro(f"raiz inesperada: {tag} (esperado NFe)")
    inf = root.find(f"{NS}infNFe")
    if inf is None:
        return result_erro("falta <infNFe versao=\"4.00\">")
    if inf.get("versao") != "4.00":
        return result_erro(f"versao inesperada: {inf.get('versao')} (esperado 4.00)")
    presentes = [t for t in REQUIRED_TAGS if inf.find(f"{NS}{t}") is not None]
    faltando = [t for t in REQUIRED_TAGS if t not in presentes]
    det = inf.findall(f"{NS}det")
    ibscbs = [d for d in det if d.find(f".//{NS}IBSCBS") is not None]
    tem_assinatura = root.find(f".//{{http://www.w3.org/2000/09/xmldsig#}}Signature") is not None
    ok = not faltando and bool(det)
    return result_ok(arquivo=nome, valido=ok,
                     tags_presentes=presentes, tags_faltando=faltando,
                     itens=len(det), itens_com_ibscbs=len(ibscbs),
                     assinado=tem_assinatura,
                     aviso=None if ok else tr("XML incompleto: valide contra o XSD do PL_010h antes de transmitir."),
                     observacao=tr("DRAFT nao-assinado nao pode ser transmitido.") if not tem_assinatura else "")


def main():
    ap = argparse.ArgumentParser(description=tr("Editor XML visual — operacoes locais sobre layouts e XMLs (sem segredos)."))
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--carregar", help=tr("Nome do layout em vault/layouts/"))
    ap.add_argument("--salvar", help=tr("Nome do layout a gravar (JSON via stdin)"))
    ap.add_argument("--validar-xml", help=tr("Nome do XML em vault/saida/"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.listar:
        print_json(listar())
    elif args.carregar:
        print_json(carregar(args.carregar))
    elif args.salvar:
        print_json(salvar(args.salvar))
    elif args.validar_xml:
        print_json(validar_xml(args.validar_xml))
    else:
        ap.print_help()
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
