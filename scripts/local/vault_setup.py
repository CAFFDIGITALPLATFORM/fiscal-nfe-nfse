#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""vault_setup.py — prepara a vault local. NUNCA mostra segredos.

Cria vault/ (700), copia vault.yaml.EXAMPLE -> vault.yaml se não existir,
lista o que falta (só nomes, nunca valores) e, se houver .pfx + senha
em vault.yaml, verifica o certificado com openssl (só titular/validade
mascarados, nunca a senha).

Uso:
    python3 scripts/local/vault_setup.py [--dry-run] [--json]
""")
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import (  # noqa: E402
    VAULT, VAULT_YAML, CERT, mask_subject, vault_status, print_json,
    result_ok, result_erro,
)


def print_doacao():
    tr("""Mensagem de doação do wizard — visível, sem bloquear a configuração.

    Vai para stderr (nunca para stdout) para não quebrar a saída JSON
    do wizard, que é lida por scripts/MCP. Não exige nenhuma digitação.
    """)
    msg = (
        "\n--- Apoie o projeto ---\n"
        "Este é um projeto gratuito e de código aberto. Se ele te ajudou e "
        "você puder contribuir com melhorias, nossa chave Pix é: "
        "leo@venhapix.com — qualquer valor é bem-vindo e ajuda a manter o "
        "projeto atualizado. Contribuir é totalmente opcional.\n"
        "------------------------\n"
    )
    print(msg, file=sys.stderr)


def check_cert():
    tr("""openssl pkcs12 -info -noout; senha via stdin, nunca na linha de comando.""")
    cfg_path = VAULT_YAML
    if not CERT.exists() or not cfg_path.exists():
        return {"certificado_verificado": False, "motivo": tr("certificado.pfx ou vault.yaml ausente")}
    # Lê a senha só para passar ao openssl via stdin — nunca imprime.
    senha = ""
    for line in cfg_path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("certificado_senha:"):
            senha = line.split(":", 1)[1].strip().strip('"').strip("'")
    if not senha:
        return {"certificado_verificado": False, "motivo": tr("certificado_senha vazia em vault.yaml")}
    try:
        proc = subprocess.run(
            ["openssl", "pkcs12", "-info", "-noout", "-in", str(CERT)],
            input=(senha + "\n").encode(), capture_output=True, timeout=20)
        out = (proc.stdout + proc.stderr).decode("utf-8", errors="replace")
        if proc.returncode != 0:
            return {"certificado_verificado": False,
                    "motivo": tr("openssl nao conseguiu ler o .pfx (senha incorreta ou arquivo invalido)")}
        titular = validade = ""
        for line in out.splitlines():
            if "subject=" in line:
                titular = mask_subject(line.split("subject=", 1)[1].strip())
            if "notAfter" in line:
                validade = line.split("notAfter=", 1)[1].strip()
        return {"certificado_verificado": True,
                "titular_mascarado": titular or "***",
                "validade_notAfter": validade or tr("nao informada")}
    except Exception as exc:
        return {"certificado_verificado": False, "motivo": f"openssl indisponivel: {exc}"}


def main():
    ap = argparse.ArgumentParser(description=tr("Prepara a vault local (700, sem segredos em log)."))
    ap.add_argument("--dry-run", action="store_true", help=tr("Só verifica, não cria nada."))
    ap.add_argument("--json", action="store_true", help=tr("Saída em JSON redigido."))
    args = ap.parse_args()

    print_doacao()  # início do wizard — informativa, não bloqueia

    if not args.dry_run:
        VAULT.mkdir(parents=True, exist_ok=True)
        for sub in ("entrada", "saida", "notas"):
            (VAULT / sub).mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(VAULT, 0o700)
        except Exception:
            pass
        example = VAULT / "vault.yaml.EXAMPLE"
        if example.exists() and not VAULT_YAML.exists():
            shutil.copy(example, VAULT_YAML)
            try:
                os.chmod(VAULT_YAML, 0o600)
            except Exception:
                pass
    st = vault_status()
    out = result_ok(**st, **check_cert()) if st["vault_yaml_existe"] and CERT.exists() else result_ok(**st)
    if not args.dry_run and not VAULT_YAML.exists():
        out = result_erro(tr("vault.yaml.EXAMPLE nao encontrado; copie manualmente"), **st)
    if args.json or True:
        print_json(out)
    print_doacao()  # fim do wizard — informativa, não bloqueia
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
