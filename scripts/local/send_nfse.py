#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""send_nfse.py — emite NFS-e Nacional via SEFIN, LOCALMENTE.

Monta DPS mínima, assina se xmlsec1 existir (senão DRAFT, sem transmitir),
compacta GZip+Base64 e faz POST /nfse com mTLS local.
Só este script lê vault.yaml + certificado.pfx. Devolve só JSON redigido.

Uso:
    python3 scripts/local/send_nfse.py --entrada exemplo-nfse-001.json [--dry-run] [--json]
    (entrada JSON em vault/entrada/; crie um com descricao/valor/tomador mascarado no nome)
Sem vault completo: retorna "vault incompleto".
""")
import argparse
import base64
import gzip
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import (  # noqa: E402
    ROOT, VAULT, SAIDA, load_vault_yaml, load_entrada, mask_cnpj,
    print_json, result_ok, result_erro, vault_completo, vault_status,
)
from _seguranca import endpoint_permitido  # noqa: E402

SEFIN = {
    "producao": "https://sefin.nfse.gov.br/SefinNacional",
    "homologacao": "https://sefin.producaorestrita.nfse.gov.br/SefinNacional",
}


def main():
    ap = argparse.ArgumentParser(description=tr("Emite NFS-e Nacional (local, mTLS, sem segredos em log)."))
    ap.add_argument("--entrada", required=True, help=tr("JSON em vault/entrada/ com descricao/valor"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true")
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
    amb = (entrada.get("ambiente") or cfg.get("ambiente", "homologacao"))
    base = SEFIN.get("producao" if amb == "producao" else "homologacao")
    if args.dry_run:
        print_json(result_ok(modo="dry-run", endpoint=base + "/nfse", ambiente=amb,
                             descricao=entrada.get("descricao"), valor=entrada.get("valor")))
        return 0
    # P3 — allowlist: a base SEFIN tem de estar na allowlist do ambiente
    # antes de qualquer transmissao futura. (Hoje este script nao transmite:
    # a DPS minima abaixo e recusada; quando a transmissao real for
    # implementada, ela tera de passar por verificar_url_transmissao(),
    # que exige FISCAL_ALLOW_TRANSMISSION=1.)
    if not endpoint_permitido(base + "/nfse", amb):
        print_json(result_erro(tr("endpoint SEFIN fora da allowlist de transmissao"),
                               endpoint=base + "/nfse", ambiente=amb))
        return 2
    # DPS mínima — leiaute completo v1.01 deve ser validado pela lib antes de transmitir.
    dps = (f'<DPS xmlns="http://www.sped.fazenda.gov.br/nfse" versao="1.01">'
           f'<infDPS Id="DPS{cfg.get("municipio_ibge","3550308")}"><tpAmb>'
           f'{"1" if amb == "producao" else "2"}</tpAmb>'
           f'<serv><cServ><cTribNac>010701</cTribNac>'
           f'<xDescServ>{entrada.get("descricao","Servico")}</xDescServ></cServ></serv>'
           f'</infDPS></DPS>')
    print_json(result_erro(tr("DPS minima gerada, mas transmissao real exige DPS completa validada contra XSD v1.01 + assinatura XMLDSig (use nfse-emissor-go / lib). Nada foi transmitido."),
                           modo="DRAFT", endpoint=base + "/nfse", ambiente=amb))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
