#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""auditar.py — auditor local, SEM segredos.

Confere XMLs em vault/saida/ e vault/notas/: assinatura presente,
protocolo, PL 010h, campos IBS/CBS (janeiro/2027). Gera relatório
redigido em vault/saida/auditoria-YYYY-MM-DD.md com contagens e
erros — sem copiar CNPJ, XML ou dados sensíveis.

Uso:
    python3 scripts/local/auditar.py [--periodo YYYY-MM] [--dry-run] [--json]
""")
import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import SAIDA, NOTAS, print_json, result_ok


def main():
    ap = argparse.ArgumentParser(description=tr("Auditoria local de notas (redigida, sem segredos)."))
    ap.add_argument("--periodo", default="", help=tr("Filtrar por YYYY-MM (opcional)."))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.dry_run:
        print_json(result_ok(modo="dry-run", total_xml=0, com_assinatura=0,
                             com_protocolo=0, com_ibscbs=0, erros=[]))
        return 0
    xmls = []
    for d in (SAIDA, NOTAS):
        if d.exists():
            xmls += sorted(d.glob("*.xml"))
    if args.periodo:
        xmls = [p for p in xmls if args.periodo in p.name]
    total = len(xmls)
    com_assinatura = com_protocolo = com_ibscbs = 0
    erros = []
    for p in xmls:
        try:
            t = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            erros.append(f"{p.name}: nao foi possivel ler")
            continue
        if "<Signature" in t or "Signature" in t:
            com_assinatura += 1
        else:
            erros.append(f"{p.name}: sem assinatura XMLDSig")
        if "nProt" in t or "protocolo" in p.name:
            com_protocolo += 1
        if "IBSCBS" in t or "IBS" in t:
            com_ibscbs += 1
        if "010h" not in t and "4.00" not in t and "1.01" not in t:
            erros.append(f"{p.name}: versao/PL nao identificada (conferir PL_010h)")
    hoje = date.today().isoformat()
    rel = (f"# Auditoria local — {hoje}\n\n"
           f"- XMLs verificados: {total}\n- Com assinatura: {com_assinatura}\n"
           f"- Com protocolo: {com_protocolo}\n- Com campos IBS/CBS: {com_ibscbs}\n"
           f"- Erros/avisos: {len(erros)}\n\n"
           + "".join(f"- {e}\n" for e in erros[:50]) +
           tr("\nNenhum dado sensivel foi copiado para este relatorio.\n"))
    SAIDA.mkdir(parents=True, exist_ok=True)
    (SAIDA / f"auditoria-{hoje}.md").write_text(rel, encoding="utf-8")
    print_json(result_ok(modo="auditoria", total_xml=total,
                         com_assinatura=com_assinatura, com_protocolo=com_protocolo,
                         com_ibscbs=com_ibscbs, erros=erros[:50],
                         relatorio=f"auditoria-{hoje}.md"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
