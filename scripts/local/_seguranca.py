#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""_seguranca.py — confinamento de caminho, allowlist de endpoints e gate
de transmissao (P3, v1.4.0 + P1-P3).

Adaptado do mecanismo do pacote externo (secure_broker.py: safe_rel +
allowlist + FISCAL_ALLOW_TRANSMISSION), SEM copiar os defeitos dele:
  - NAO ha submit generico de XML cru para qualquer HTTPS aprovado;
  - a allowlist aqui so contem endpoints RESOLVIDOS do nosso catalogo
    (data/endpoints.json) — homologacao por padrao;
  - producao so entra com confirmacao explicita local
    (--producao-confirmada), nunca via MCP;
  - ok/erro nunca e decidido so por HTTP 200: quem transmite le o
    cStat/nProt da resposta SOAP (send_nfe.py / eventos_nfe.py).

Regras:
  - safe_rel(): rejeita caminho absoluto, NUL, ".." e symlink que escape
    do diretorio-base; o primeiro componente tem de estar em
    ALLOWED_SUBDIRS.
  - transmissao_permitida(): FISCAL_ALLOW_TRANSMISSION=1 e obrigatorio
    para QUALQUER transmissao real (homologacao ou producao). Default:
    DESLIGADO — sem a var, nada transmite.
  - verificar_url_transmissao(): a URL tem de estar na allowlist do
    ambiente pedido; producao exige producao_confirmada=True.

Stdlib only. Nunca imprime segredos.
""")
import os
from pathlib import Path

from _vault_common import ROOT, VAULT, ENDPOINTS

# Subdiretorios permitidos dentro de vault/ para caminhos vindos de fora.
ALLOWED_SUBDIRS = {"entrada", "saida", "notas", "layouts"}

# Bases SEFIN/ADN de TESTES (producao restrita) — as unicas bases REST
# permitidas para NFS-e. A base de producao real so entra com
# producao_confirmada=True (ver verificar_url_transmissao).
SEFIN_RESTrita = "https://sefin.producaorestrita.nfse.gov.br/SefinNacional"
ADN_RESTRITA = "https://adn.producaorestrita.nfse.gov.br"
SEFIN_PRODUCAO = "https://sefin.nfse.gov.br/SefinNacional"
ADN_PRODUCAO = "https://adn.nfse.gov.br"


def transmissao_habilitada():
    tr("""Gate por variavel de ambiente. Default DESLIGADO.""")
    return os.environ.get("FISCAL_ALLOW_TRANSMISSION") == "1"


def safe_rel(value, base):
    tr("""Resolve `value` dentro de `base`, rejeitando traversal/symlink.

    `value` deve ser relativo e o primeiro componente deve estar em
    ALLOWED_SUBDIRS quando a base e o vault. Devolve o Path resolvido.
    Levanta ValueError com mensagem generica (sem ecoar o valor).
    """)
    if not value or "\x00" in str(value) or "\\" in str(value):
        raise ValueError(tr("caminho invalido"))
    p = Path(str(value))
    if p.is_absolute() or ".." in p.parts:
        raise ValueError(tr("caminho fora do diretorio permitido"))
    base = Path(base).resolve()
    target = (base / p).resolve()
    if base not in target.parents and target != base:
        raise ValueError(tr("caminho fora do diretorio permitido"))
    return target


def safe_vault_rel(value):
    tr("""Caminho relativo dentro de vault/, primeiro componente permitido.""")
    if not value or "\x00" in str(value) or "\\" in str(value):
        raise ValueError(tr("caminho invalido"))
    p = Path(str(value))
    if p.is_absolute() or ".." in p.parts or not p.parts:
        raise ValueError(tr("caminho fora do vault permitido"))
    if p.parts[0] not in ALLOWED_SUBDIRS:
        raise ValueError(tr("caminho fora do vault permitido"))
    return safe_rel(value, VAULT)


def _urls_homologacao():
    tr("""Todas as URLs de homologacao do catalogo (NF-e 55 + NFC-e 65).""")
    import json
    urls = set()
    try:
        data = json.loads(ENDPOINTS.read_text(encoding="utf-8"))
    except Exception:
        return urls
    for key in ("nfe", "nfce"):
        for auth, ambs in (data.get(key, {}).get("autorizadores", {}) or {}).items():
            for svc in (ambs.get("homologacao", {}) or {}).values():
                if isinstance(svc, dict) and svc.get("url"):
                    urls.add(svc["url"])
    return urls


def _urls_producao():
    tr("""Todas as URLs de producao do catalogo (NF-e 55 + NFC-e 65).""")
    import json
    urls = set()
    try:
        data = json.loads(ENDPOINTS.read_text(encoding="utf-8"))
    except Exception:
        return urls
    for key in ("nfe", "nfce"):
        for auth, ambs in (data.get(key, {}).get("autorizadores", {}) or {}).items():
            for svc in (ambs.get("producao", {}) or {}).values():
                if isinstance(svc, dict) and svc.get("url"):
                    urls.add(svc["url"])
    return urls


def allowlist(ambiente="homologacao", producao_confirmada=False):
    tr("""URLs que podem receber transmissao neste ambiente.

    Homologacao: todas as URLs de homologacao do catalogo + SEFIN/ADN
    de producao restrita. Producao: so com producao_confirmada=True
    (flag local; o MCP nunca a passa).
    """)
    urls = set(_urls_homologacao())
    urls.add(SEFIN_RESTrita)
    urls.add(ADN_RESTRITA)
    if str(ambiente).lower() == "producao":
        if not producao_confirmada:
            return set()
        urls |= _urls_producao()
        urls.add(SEFIN_PRODUCAO)
        urls.add(ADN_PRODUCAO)
    return urls


def endpoint_permitido(url, ambiente="homologacao", producao_confirmada=False):
    tr("""True se `url` (ou sua base, p/ REST) esta na allowlist do ambiente.""")
    if not url or not str(url).startswith("https://"):
        return False
    permitidas = allowlist(ambiente, producao_confirmada)
    if url in permitidas:
        return True
    # REST: a URL transmitida e base + path (/nfse, /nfse/{chave}/eventos...).
    for base in permitidas:
        if str(url).startswith(base + "/") or str(url).startswith(base):
            return True
    return False


def verificar_url_transmissao(url, ambiente="homologacao", producao_confirmada=False):
    tr("""Levanta ValueError se a URL nao pode receber transmissao agora.

    Checa, nesta ordem: gate FISCAL_ALLOW_TRANSMISSION, ambiente e
    allowlist. A mensagem nunca ecoa a URL completa (so o host).
    """)
    if not transmissao_habilitada():
        raise ValueError(
            "transmissao bloqueada: defina FISCAL_ALLOW_TRANSMISSION=1 "
            "no terminal local antes de transmitir (gate de seguranca P3)")
    amb = str(ambiente).lower()
    if amb == "producao" and not producao_confirmada:
        raise ValueError(
            tr("transmissao em producao exige --producao-confirmada no terminal local"))
    if not endpoint_permitido(url, amb, producao_confirmada):
        raise ValueError(tr("endpoint fora da allowlist de transmissao"))
    return True


if __name__ == "__main__":
    import json as _json
    print(_json.dumps({
        "transmissao_habilitada": transmissao_habilitada(),
        "allowlist_homologacao_urls": len(allowlist("homologacao")),
        "allowlist_producao_urls_sem_confirmacao": len(allowlist("producao", False)),
        "allowlist_producao_urls_com_confirmacao": len(allowlist("producao", True)),
    }, ensure_ascii=False, indent=2))
