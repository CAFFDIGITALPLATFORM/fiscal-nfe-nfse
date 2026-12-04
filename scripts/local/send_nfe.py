#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""send_nfe.py — transmite NF-e assinada via SOAP + mTLS, LOCALMENTE.

Só este script lê vault.yaml + certificado.pfx. A IA/MCP nunca veem
senha, .pfx ou XML assinado. Devolve SÓ {status, chave_mascarada,
protocolo, ambiente, erro sem detalhe sensível}.

Sem vault completo: modo --dry-run / normal retorna "vault incompleto".
Sem XML assinado: recusa transmitir DRAFT.
Conversão .pfx -> PEM temporário: via openssl, senha via stdin,
arquivo 600 em tempdir, apagado no finally.

Uso:
    python3 scripts/local/send_nfe.py --xml 1-assinado.xml --entrada exemplo-nfe-001.json [--dry-run] [--json]
""")
import argparse
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import (  # noqa: E402
    ROOT, VAULT, SAIDA, ENDPOINTS, load_vault_yaml, load_entrada,
    mask_chave, print_json, result_ok, result_erro, vault_completo,
    vault_status,
)
from _seguranca import safe_vault_rel, verificar_url_transmissao  # noqa: E402


def resolve_url(cfg, entrada):
    data = json.loads(ENDPOINTS.read_text(encoding="utf-8"))
    uf = (entrada.get("uf") or cfg.get("uf", "SP")).upper()
    amb = (entrada.get("ambiente") or cfg.get("ambiente", "homologacao"))
    modelo = str(entrada.get("modelo", "55"))
    key = "nfe" if modelo == "55" else "nfce"
    mapa = data[key].get("uf_para_autorizador", {})
    auth = uf if uf in data[key]["autorizadores"] else mapa.get(uf)
    if not auth:
        return None
    svc = data[key]["autorizadores"][auth].get(amb, {}).get("NFeAutorizacao") or \
        data[key]["autorizadores"][auth].get(amb, {}).get("NfeAutorizacao")
    return svc.get("url") if svc else None


def pfx_to_pem(senha, tmpdir):
    tr("""Converte .pfx para PEM temporário (600). Senha via stdin, nunca em argv.""")
    pem = Path(tmpdir) / "cert.pem"
    proc = subprocess.run(
        ["openssl", "pkcs12", "-in", str(VAULT / "certificado.pfx"),
         "-out", str(pem), "-nodes", "-passin", "stdin"],
        input=(senha + "\n").encode(), capture_output=True, timeout=30)
    if proc.returncode != 0 or not pem.exists():
        raise RuntimeError(tr("nao foi possivel converter o certificado (senha incorreta ou .pfx invalido)"))
    os.chmod(pem, 0o600)
    return pem


def main():
    ap = argparse.ArgumentParser(description=tr("Transmite NF-e assinada (local, mTLS, sem segredos em log)."))
    ap.add_argument("--xml", required=True, help=tr("Nome do XML em vault/saida/, ex.: 1-assinado.xml"))
    ap.add_argument("--entrada", required=True, help=tr("Nome do JSON em vault/entrada/"))
    ap.add_argument("--dry-run", action="store_true", help=tr("Só valida, não transmite."))
    ap.add_argument("--producao-confirmada", action="store_true",
                    help=tr("Só no terminal local, com vault em producao. O MCP nunca passa esta flag."))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if not vault_completo():
        print_json(result_erro(tr("vault incompleto"), faltando=vault_status()["faltando"]))
        return 2
    if "-draft" in args.xml:
        print_json(result_erro(tr("XML DRAFT nao pode ser transmitido: assine antes com sign_nfe.py / sped-nfe / NFeWizard")))
        return 2
    try:
        xml_path = safe_vault_rel(f"saida/{args.xml}")
    except ValueError as exc:
        print_json(result_erro(str(exc)))
        return 2
    if not xml_path.exists():
        print_json(result_erro(tr("XML nao encontrado em vault/saida/")))
        return 2
    try:
        entrada, _ = load_entrada(args.entrada)
    except Exception as exc:
        print_json(result_erro(str(exc)))
        return 2
    cfg = load_vault_yaml()
    url = resolve_url(cfg, entrada)
    if not url:
        print_json(result_erro(tr("endpoint nao resolvido para UF/ambiente/modelo")))
        return 2
    if args.dry_run:
        print_json(result_ok(modo="dry-run", endpoint=url,
                             ambiente=entrada.get("ambiente") or cfg.get("ambiente"),
                             xml=args.xml))
        return 0
    # P3 — gate + allowlist ANTES de qualquer rede: sem
    # FISCAL_ALLOW_TRANSMISSION=1, nada transmite; URL fora da allowlist
    # do ambiente e recusada; producao exige --producao-confirmada.
    amb = (entrada.get("ambiente") or cfg.get("ambiente", "homologacao"))
    try:
        verificar_url_transmissao(url, amb, args.producao_confirmada)
    except ValueError as exc:
        print_json(result_erro(str(exc)))
        return 3
    # Transmissão real (só com vault completo + XML assinado).
    senha = cfg.get("certificado_senha", "")
    xml_text = xml_path.read_text(encoding="utf-8")
    envelope = ('<?xml version="1.0"?><soap:Envelope xmlns:soap="http://www.w3.org/2003/05/soap-envelope">'
                '<soap:Body><nfeDadosMsg xmlns="http://www.portalfiscal.inf.br/nfe/wsdl/NFeAutorizacao4">'
                + xml_text + '</nfeDadosMsg></soap:Body></soap:Envelope>')
    try:
        import ssl
        with tempfile.TemporaryDirectory() as tmp:
            pem = pfx_to_pem(senha, tmp)
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.load_cert_chain(str(pem))
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            req = urllib.request.Request(url, data=envelope.encode(),
                                         headers={"Content-Type": "application/soap+xml; charset=utf-8"})
            with urllib.request.urlopen(req, timeout=60, context=ctx) as resp:
                body = resp.read().decode("utf-8", errors="replace")
        # Extrai só protocolo/chave, sem devolver o XML.
        protocolo = ""
        try:
            root = ET.fromstring(body)
            for el in root.iter():
                if el.tag.endswith("nProt") and el.text:
                    protocolo = el.text
        except Exception:
            pass
        numero = entrada.get("numero")
        resumo = {"numero": numero, "ambiente": entrada.get("ambiente") or cfg.get("ambiente"),
                  "protocolo": protocolo or tr("nao informado pela SEFAZ"),
                  "valor": entrada.get("valor"), "status_sefaz": tr("resposta recebida")}
        (SAIDA / f"{numero}-resposta.json").write_text(
            json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
        print_json(result_ok(modo="transmitido", protocolo=protocolo or tr("nao informado"),
                             ambiente=resumo["ambiente"], numero=numero))
        return 0
    except Exception as exc:
        # Nunca vazar detalhe sensível do erro (ex.: conteúdo do XML/cert).
        print_json(result_erro(tr("falha na transmissao (verifique vault, rede e endpoint; detalhe omitido por seguranca)")))
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
