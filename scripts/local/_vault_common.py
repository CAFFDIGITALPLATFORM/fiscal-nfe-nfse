#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""Helpers comuns dos scripts locais — NUNCA imprimem segredos.

Regra de ouro: nenhuma função aqui devolve, imprime ou registra
senha, token CSC, conteúdo de .pfx/.p12, chave privada, CNPJ/CPF
completo ou XML assinado. Só valores mascarados / contagens.
Stdlib only.
""")
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
VAULT = ROOT / "vault"
ENTRADA = VAULT / "entrada"
SAIDA = VAULT / "saida"
NOTAS = VAULT / "notas"
VAULT_YAML = VAULT / "vault.yaml"
CERT = VAULT / "certificado.pfx"
ENDPOINTS = ROOT / "data" / "endpoints.json"

SENSITIVE_KEYS = {
    "senha", "password", "passwd", "token", "csc", "csc_token",
    "certificado_senha", "certificado", "pfx", "p12", "private",
    "chave_privada", "secret", "api_key", "cert",
}


def mask_chave(chave):
    tr("""Chave de acesso: só os últimos 4 dígitos.""")
    s = str(chave or "")
    return "***" + s[-4:] if len(s) >= 4 else "***"


def mask_cnpj(cnpj):
    s = re.sub(r"\D", "", str(cnpj or ""))
    return "***" + s[-2:] if len(s) >= 2 else "***"


def mask_subject(subject):
    tr("""Mascarar CNPJ/CPF dentro de um subject de certificado.""")
    return re.sub(r"\d{11,14}", "***", str(subject or ""))


def is_sensitive_text(text):
    tr("""Detecta texto que parece segredo — para recusar antes de logar.""")
    s = str(text or "").lower()
    return any(k in s for k in ("senha", "password", "token", "csc",
                                ".pfx", ".p12", "chave_privada", "private key"))


def load_vault_yaml():
    tr("""Parser mínimo de YAML plano (chave: valor). Sem PyYAML (stdlib).""")
    if not VAULT_YAML.exists():
        return {}
    out = {}
    for line in VAULT_YAML.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            continue
        k, _, v = line.partition(":")
        v = v.strip().strip('"').strip("'")
        out[k.strip()] = v
    return out


def vault_status():
    tr("""Só contagens / presença — nunca valores.""")
    cfg = load_vault_yaml()
    cert_ok = CERT.exists() and CERT.stat().st_size > 0
    return {
        "vault_existe": VAULT.exists(),
        "permissao_700": (VAULT.stat().st_mode & 0o777) == 0o700 if VAULT.exists() else False,
        "vault_yaml_existe": VAULT_YAML.exists(),
        "certificado_pfx_existe": cert_ok,
        "certificado_senha_preenchida": bool(cfg.get("certificado_senha")),
        "uf": cfg.get("uf", ""),
        "ambiente": cfg.get("ambiente", ""),
        "modelo": cfg.get("modelo", ""),
        "cnpj_mascarado": mask_cnpj(cfg.get("cnpj", "")) if cfg.get("cnpj") else "",
        "faltando": [
            item for item, ok in [
                ("vault.yaml", VAULT_YAML.exists()),
                ("certificado.pfx", cert_ok),
                ("certificado_senha em vault.yaml", bool(cfg.get("certificado_senha"))),
                ("uf em vault.yaml", bool(cfg.get("uf"))),
                ("cnpj em vault.yaml", bool(cfg.get("cnpj"))),
            ] if not ok
        ],
    }


def vault_completo():
    st = vault_status()
    return not st["faltando"]


def safe_entrada_name(name):
    tr("""Valida nome de arquivo dentro de vault/entrada/ — anti path traversal.""")
    if not name or "/" in name or "\\" in name or ".." in name:
        raise ValueError(tr("arquivo_entrada invalido: use só o nome, ex.: exemplo-nfe-001.json"))
    if not name.endswith(".json"):
        raise ValueError(tr("arquivo_entrada deve terminar em .json"))
    path = (ENTRADA / name).resolve()
    if path.parent != ENTRADA.resolve():
        raise ValueError(tr("arquivo_entrada fora de vault/entrada/"))
    return path


def load_entrada(name):
    path = safe_entrada_name(name)
    if not path.exists():
        raise FileNotFoundError(f"arquivo_entrada nao encontrado em vault/entrada/: {name}")
    return json.loads(path.read_text(encoding="utf-8")), path


def result_ok(**kw):
    out = {"status": "ok"}
    out.update(kw)
    return out


def result_erro(motivo, **kw):
    out = {"status": "erro", "erro": motivo}
    out.update(kw)
    return out


def print_json(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))
