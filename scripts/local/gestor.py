#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""gestor.py — resumo de notas em vault/saida/, SEM expor dados sensíveis.

Lê só os JSONs de resposta redigidos em vault/saida/*-resposta.json
(número, data, valor, status, protocolo). Nunca mostra CNPJ/CPF,
tomador, XML ou senha. Chave: só últimos 4 dígitos, se presente.

Uso:
    python3 scripts/local/gestor.py [--periodo YYYY-MM] [--dry-run] [--json]
""")
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import SAIDA, mask_chave, print_json, result_ok


def main():
    ap = argparse.ArgumentParser(description=tr("Resumo de notas locais (redigido, sem segredos)."))
    ap.add_argument("--periodo", default="", help=tr("Filtrar por YYYY-MM (opcional)."))
    ap.add_argument("--dry-run", action="store_true", help=tr("Só mostra estrutura, sem ler saida/."))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.dry_run:
        print_json(result_ok(modo="dry-run", notas=[], total=0,
                             aviso=tr("dry-run: nenhuma nota lida")))
        return 0
    notas = []
    if SAIDA.exists():
        for f in sorted(SAIDA.glob("*-resposta.json")):
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            if args.periodo and args.periodo not in f.name and args.periodo not in str(d.get("data", "")):
                continue
            notas.append({
                "numero": d.get("numero"),
                "data": d.get("data", f.name[:10]),
                "chave_mascarada": mask_chave(d.get("chave", "")) if d.get("chave") else "***",
                "valor_total": d.get("valor"),
                "status": d.get("status_sefaz", d.get("status", tr("sem status"))),
                "protocolo": d.get("protocolo", ""),
            })
    print_json(result_ok(modo="gestor", total=len(notas), notas=notas,
                         aviso=tr("CNPJ/tomador/XML nunca sao exibidos aqui.")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
