#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""eventos_nfe.py — eventos NF-e (cancelar / CC-e / inutilizar), LOCAL.

Só este script (e os demais em scripts/local/) lê vault/. A IA/MCP nunca
veem senha, .pfx, token CSC ou conteúdo da vault: o MCP passa só chave,
nProt, justificativa/correção, série/faixa, e recebe o JSON redigido.

Regras (MOC / PL 010h, base v4.00):
  - Cancelamento tpEvento 110111, via NFeRecepcaoEvento: xJust 15-255
    caracteres, nProt obrigatório, prazo 24h após autorização (168h em
    contingência — conferir no MOC; o prazo é da SEFAZ, não deste script).
  - CC-e tpEvento 110110, via NFeRecepcaoEvento: xCorrecao 15-1000
    caracteres, até 20 CC-e por NF-e; NÃO corrige base de cálculo,
    alíquota, quantidade, valor ou destinatário. xCondUso é texto fixo
    do leiaute.
  - Inutilização NÃO é evento: é o serviço próprio NFeInutilizacao
    (inutNFe v4.00): nSerie, nIni, nFin, xJust, ano. Não usa envEvento.
  - Cada XML é validado contra envEvento_v1.00.xsd / inutNFe_v4.00.xsd
    (validate_xsd.py) ANTES de transmitir. XML inválido não transmite.
  - Assinatura: xmlsec1 se instalado; sem ele, DRAFT e NÃO transmite.
  - Ambiente padrão: homologação (tpAmb=2). Produção SOMENTE se
    vault.yaml tiver ambiente=producao E a flag --producao-confirmada
    for passada NO TERMINAL LOCAL. O MCP nunca passa essa flag, logo
    via MCP a produção é bloqueada — por desenho.

Saída: vault/saida/eventos/<tipo>-<chave-ult4>.xml + .json redigido
(status, chave_mascarada, protocolo, ambiente, cStat quando houver).
Nunca imprime CNPJ/senha.

Uso:
    python3 scripts/local/eventos_nfe.py --gerar --tipo cancelar --chave <44 dig> --nprot <nProt> --justificativa "..." [--json]
    python3 scripts/local/eventos_nfe.py --gerar --tipo cce --chave <44 dig> --correcao "..." [--n-seq 1] [--json]
    python3 scripts/local/eventos_nfe.py --gerar --tipo inutilizar --serie 1 --n-ini 10 --n-fim 12 --ano 2026 --justificativa "..." [--json]
    python3 scripts/local/eventos_nfe.py --transmitir --tipo cancelar --chave ... --nprot ... --justificativa "..." [--json]
    # produção, só no terminal local, com vault em producao:
    python3 scripts/local/eventos_nfe.py --transmitir --tipo cancelar ... --producao-confirmada
""")
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import (  # noqa: E402
    ROOT, VAULT, SAIDA, ENDPOINTS, load_vault_yaml, mask_chave,
    print_json, result_ok, result_erro, vault_completo, vault_status,
)
from _seguranca import verificar_url_transmissao  # noqa: E402

LOCAL = Path(__file__).resolve().parent
EVENTOS_DIR = SAIDA / "eventos"
NS_URI = "http://www.portalfiscal.inf.br/nfe"
DS_URI = "http://www.w3.org/2000/09/xmldsig#"
XCOND_USO = ("A Carta de Correcao e disciplinada pelo paragrafo 1o-A do art. 7o "
             "do Convenio S/N, de 15 de dezembro de 1970 e pode ser utilizada para "
             "regularizacao de erro ocorrido na emissao de documento fiscal, desde "
             "que o erro nao esteja relacionado com: I - as variaveis que determinam "
             "o valor do imposto tais como: base de calculo, aliquota, diferenca de "
             "preco, quantidade, valor da operacao ou da prestacao; II - a correcao "
             "de dados cadastrais que implique mudanca do remetente ou do destinatario; "
             "III - a data de emissao ou de saida.")
UF_CODIGO = {
    "AC": "12", "AL": "27", "AP": "16", "AM": "13", "BA": "29", "CE": "23",
    "DF": "53", "ES": "32", "GO": "52", "MA": "21", "MT": "51", "MS": "50",
    "MG": "31", "PA": "15", "PB": "25", "PR": "41", "PE": "26", "PI": "22",
    "RJ": "33", "RN": "24", "RS": "43", "RO": "11", "RR": "14", "SC": "42",
    "SP": "35", "SE": "28", "TO": "17",
}


def validar_chave(chave):
    chave = re.sub(r"\D", "", str(chave or ""))
    if len(chave) != 44:
        raise ValueError(tr("chave invalida: use 44 digitos"))
    return chave


def validar_justificativa(texto, minimo, maximo, nome):
    texto = (texto or "").strip()
    if len(texto) < minimo or len(texto) > maximo:
        raise ValueError(f"{nome} deve ter {minimo}-{maximo} caracteres (recebido: {len(texto)})")
    return texto


def _el(parent, tag, text):
    e = ET.SubElement(parent, tag)
    e.text = str(text)
    return e


def dh_evento():
    tr("""dhEvento no formato do XSD: YYYY-MM-DDTHH:MM:SS-03:00 (sem microssegundos).""")
    return datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%dT%H:%M:%S-03:00")


def ano_2digitos(ano):
    tr("""<ano> e o Id da inutilização usam ano com 2 dígitos (ex.: 26).""")
    a = re.sub(r"\D", "", str(ano or ""))
    if len(a) == 4:
        a = a[2:]
    if len(a) != 2:
        raise ValueError(tr("ano invalido: use 2026 ou 26"))
    return a


def build_env_evento(cfg, tipo, chave, nprot, texto, n_seq=1):
    tr("""envEvento v1.00 com cancelamento (110111) ou CC-e (110110).""")
    tp = "110111" if tipo == "cancelar" else "110110"
    desc = "Cancelamento" if tipo == "cancelar" else "Carta de Correcao"
    uf = str(cfg.get("uf", "SP")).upper()
    cnpj = re.sub(r"\D", "", str(cfg.get("cnpj", "99999999000191")))
    tp_amb = str(cfg.get("ambiente", "homologacao")).lower()
    tp_amb = "1" if tp_amb == "producao" else "2"
    root = ET.Element("envEvento", {"xmlns": NS_URI, "versao": "1.00"})
    _el(root, "idLote", "1")
    evento = ET.SubElement(root, "evento", {"versao": "1.00"})
    inf = ET.SubElement(evento, "infEvento", {"Id": f"ID{tp}{chave}{n_seq:02d}"})
    _el(inf, "cOrgao", UF_CODIGO.get(uf, "35"))
    _el(inf, "tpAmb", tp_amb)
    _el(inf, "CNPJ", cnpj)
    _el(inf, "chNFe", chave)
    _el(inf, "dhEvento", dh_evento())
    _el(inf, "tpEvento", tp)
    _el(inf, "nSeqEvento", str(n_seq))
    _el(inf, "verEvento", "1.00")
    det = ET.SubElement(inf, "detEvento", {"versao": "1.00"})
    _el(det, "descEvento", desc)
    if tipo == "cancelar":
        _el(det, "nProt", nprot)
        _el(det, "xJust", texto)
    else:
        _el(det, "xCorrecao", texto)
        _el(det, "xCondUso", XCOND_USO)
    return ET.tostring(root, encoding="unicode"), tp


def build_inut(cfg, serie, n_ini, n_fim, ano, justificativa):
    uf = str(cfg.get("uf", "SP")).upper()
    cnpj = re.sub(r"\D", "", str(cfg.get("cnpj", "99999999000191")))
    tp_amb = "1" if str(cfg.get("ambiente", "homologacao")).lower() == "producao" else "2"
    ano2 = ano_2digitos(ano)
    # Id: "ID" + cUF(2) + ano(2) + CNPJ(14) + mod(2) + serie(3) + nIni(9) + nFim(9) = 41 dígitos.
    ident = f"ID{UF_CODIGO.get(uf,'35')}{ano2}{cnpj}55{int(serie):03d}{int(n_ini):09d}{int(n_fim):09d}"
    root = ET.Element("inutNFe", {"xmlns": NS_URI, "versao": "4.00"})
    inf = ET.SubElement(root, "infInut", {"Id": ident})
    _el(inf, "tpAmb", tp_amb)
    _el(inf, "xServ", "INUTILIZAR")
    _el(inf, "cUF", UF_CODIGO.get(uf, "35"))
    _el(inf, "ano", ano2)
    _el(inf, "CNPJ", cnpj)
    _el(inf, "mod", "55")
    _el(inf, "serie", str(serie))
    _el(inf, "nNFIni", str(n_ini))
    _el(inf, "nNFFin", str(n_fim))
    _el(inf, "xJust", justificativa)
    return ET.tostring(root, encoding="unicode")


def validar_xml_texto(xml_text, nome_tmp, tipo_xsd):
    """Valida via validate_xsd.py escrevendo temporariamente em vault/saida/."""
    tmp = SAIDA / nome_tmp
    tmp.write_text(xml_text, encoding="utf-8")
    proc = subprocess.run([sys.executable, str(LOCAL / "validate_xsd.py"),
                           "--xml", nome_tmp, "--tipo", tipo_xsd, "--json"],
                          capture_output=True, text=True, timeout=60)
    try:
        return json.loads((proc.stdout or "").strip()), tmp
    except Exception:
        return {"status": "erro", "valido": False, "erros": [{"mensagem": tr("validate_xsd.py devolveu saida nao-JSON")}]}, tmp


def assinar(xml_path):
    tr("""Assina com xmlsec1 se disponível; senão, DRAFT. Devolve (path_assinado|None, modo).""")
    if not shutil.which("xmlsec1"):
        return None, "DRAFT"
    assinado = xml_path.with_name(xml_path.name.replace(".xml", "-assinado.xml"))
    proc = subprocess.run(["xmlsec1", "--sign", "--output", str(assinado), str(xml_path)],
                          capture_output=True, timeout=30)
    if proc.returncode == 0 and assinado.exists():
        return assinado, "assinado"
    return None, "DRAFT"


def resolve_endpoint(cfg, servico):
    data = json.loads(ENDPOINTS.read_text(encoding="utf-8"))
    uf = str(cfg.get("uf", "SP")).upper()
    amb = str(cfg.get("ambiente", "homologacao")).lower()
    key = "nfe"
    mapa = data[key].get("uf_para_autorizador", {})
    auth = uf if uf in data[key]["autorizadores"] else mapa.get(uf)
    if not auth:
        return None, None
    svc = data[key]["autorizadores"][auth].get(amb, {}).get(servico)
    return auth, (svc.get("url") if svc else None)


def transmitir_soap(url, xml_text, soap_action_ns, cfg):
    tr("""Transmite SOAP 1.2 com mTLS local (.pfx -> PEM 600 temporário).""")
    import ssl
    senha = cfg.get("certificado_senha", "")
    envelope = ('<?xml version="1.0"?><soap:Envelope xmlns:soap="http://www.w3.org/2003/05/soap-envelope">'
                f'<soap:Body><nfeDadosMsg xmlns="{soap_action_ns}">'
                + xml_text + '</nfeDadosMsg></soap:Body></soap:Envelope>')
    with tempfile.TemporaryDirectory() as tmp:
        pem = Path(tmp) / "cert.pem"
        proc = subprocess.run(["openssl", "pkcs12", "-in", str(VAULT / "certificado.pfx"),
                               "-out", str(pem), "-nodes", "-passin", "stdin"],
                              input=(senha + "\n").encode(), capture_output=True, timeout=30)
        if proc.returncode != 0 or not pem.exists():
            raise RuntimeError(tr("nao foi possivel converter o certificado (senha incorreta ou .pfx invalido)"))
        os.chmod(pem, 0o600)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.load_cert_chain(str(pem))
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, data=envelope.encode(),
                                     headers={"Content-Type": "application/soap+xml; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=60, context=ctx) as resp:
            body = resp.read().decode("utf-8", errors="replace")
    cstat, xmotivo, nprot = "", "", ""
    try:
        r = ET.fromstring(body)
        for el in r.iter():
            if el.tag.endswith("cStat") and el.text:
                cstat = el.text
            elif el.tag.endswith("xMotivo") and el.text:
                xmotivo = el.text
            elif el.tag.endswith("nProt") and el.text:
                nprot = el.text
    except Exception:
        pass
    return {"cStat": cstat, "xMotivo": xmotivo, "nProt": nprot}


def main():
    ap = argparse.ArgumentParser(description=tr("Eventos NF-e: cancelar / CC-e / inutilizar (local, sem segredos em log)."))
    ap.add_argument("--gerar", action="store_true", help=tr("Só gera + valida XSD, não transmite (implementador)."))
    ap.add_argument("--transmitir", action="store_true", help=tr("Gera, valida, assina e transmite (emissor)."))
    ap.add_argument("--tipo", required=True, choices=["cancelar", "cce", "inutilizar"])
    ap.add_argument("--chave", help="Chave NF-e, 44 digitos (cancelar/cce).")
    ap.add_argument("--nprot", help=tr("Protocolo de autorizacao (cancelar)."))
    ap.add_argument("--justificativa", help="xJust 15-255 (cancelar/inutilizar).")
    ap.add_argument("--correcao", help="xCorrecao 15-1000 (cce).")
    ap.add_argument("--n-seq", type=int, default=1, help="nSeqEvento (cce/cancelar), padrao 1.")
    ap.add_argument("--serie", help="Serie (inutilizar).")
    ap.add_argument("--n-ini", help="nNFIni (inutilizar).")
    ap.add_argument("--n-fim", help="nNFFin (inutilizar).")
    ap.add_argument("--ano", help="Ano da numeracao (inutilizar), ex.: 2026.")
    ap.add_argument("--producao-confirmada", action="store_true",
                    help=tr("Só no terminal local, com vault em producao. O MCP nunca passa esta flag."))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    cfg = load_vault_yaml()
    ambiente = str(cfg.get("ambiente", "homologacao")).lower()
    # Produção: exige vault em produção + flag local. Sem flag, bloqueia.
    if ambiente == "producao" and args.transmitir and not args.producao_confirmada:
        print_json(result_erro(tr("producao exige --producao-confirmada no terminal local"),
                               detalhe=tr("Vault em producao, mas a flag de confirmacao nao foi passada. Via MCP a producao e bloqueada por desenho.")))
        return 2
    if not vault_completo():
        # Gerar em dry-run ainda exige vault (CNPJ/UF vêm dele). Erro honesto.
        print_json(result_erro(tr("vault incompleto"), faltando=vault_status()["faltando"]))
        return 2

    tipo = args.tipo
    try:
        if tipo in ("cancelar", "cce"):
            chave = validar_chave(args.chave)
            if tipo == "cancelar":
                if not args.nprot:
                    raise ValueError(tr("--nprot é obrigatório para cancelamento"))
                texto = validar_justificativa(args.justificativa, 15, 255, "xJust")
            else:
                texto = validar_justificativa(args.correcao, 15, 1000, "xCorrecao")
            xml_text, tp = build_env_evento(cfg, tipo, chave, args.nprot, texto, args.n_seq)
            nome = f"{tipo}-{chave[-4:]}.xml"
            tipo_xsd = "evento"
            servico, soap_ns = "NFeRecepcaoEvento", "http://www.portalfiscal.inf.br/nfe/wsdl/NFeRecepcaoEvento4"
        else:
            if not all([args.serie, args.n_ini, args.n_fim, args.ano, args.justificativa]):
                raise ValueError(tr("inutilizar exige --serie --n-ini --n-fim --ano --justificativa"))
            if int(args.n_ini) > int(args.n_fim):
                raise ValueError(tr("n-ini nao pode ser maior que n-fim"))
            texto = validar_justificativa(args.justificativa, 15, 255, "xJust")
            xml_text = build_inut(cfg, args.serie, args.n_ini, args.n_fim, args.ano, texto)
            chave = ""
            nome = f"inutilizar-{args.serie}-{args.n_ini}-{args.n_fim}.xml"
            tipo_xsd = "inutilizacao"
            servico, soap_ns = "NFeInutilizacao", "http://www.portalfiscal.inf.br/nfe/wsdl/NFeInutilizacao4"
    except Exception as exc:
        print_json(result_erro(str(exc)))
        return 2

    EVENTOS_DIR.mkdir(parents=True, exist_ok=True)
    # Validação XSD antes de qualquer transmissão. XML não-assinado (DRAFT)
    # sempre falha no XSD pela falta de <Signature> — isso é esperado na
    # geração: só erros de Signature não bloqueiam o --gerar (implementador),
    # mas bloqueiam a transmissão (que exige assinatura).
    validacao, tmp_path = validar_xml_texto(xml_text, nome, tipo_xsd)
    erros_nao_assinatura = [e for e in validacao.get("erros", [])
                            if "Signature" not in e.get("mensagem", "")]
    if not validacao.get("valido") and erros_nao_assinatura:
        print_json(result_erro(tr("XML do evento INVALIDO contra o XSD — nao transmite"),
                               validacao=validacao, arquivo=nome))
        return 2
    if not validacao.get("valido"):
        validacao.setdefault("avisos", []).append(
            tr("XML nao assinado (DRAFT): o XSD exige <Signature>. Assine com xmlsec1/sped-nfe/NFeWizard antes de transmitir."))
    xml_path = EVENTOS_DIR / nome
    xml_path.write_text(xml_text, encoding="utf-8")
    try:
        tmp_path.unlink()
    except Exception:
        pass
    base = {"tipo": tipo, "arquivo": f"eventos/{nome}",
            "chave_mascarada": mask_chave(chave) if chave else "",
            "ambiente": ambiente, "validacao_xsd": validacao}
    if args.gerar or not args.transmitir:
        print_json(result_ok(modo="gerado+validado", **base,
                             aviso=tr("XML gerado e validado contra o XSD. Para transmitir, use --transmitir (homologacao por padrao).")))
        return 0
    # Transmitir: assinar primeiro; DRAFT nunca transmite.
    assinado, modo = assinar(xml_path)
    if modo != "assinado":
        print_json(result_erro(tr("XML nao assinado (DRAFT): xmlsec1 nao encontrado"),
                               detalhe=tr("Assine com xmlsec1, sped-nfe ou NFeWizard antes de transmitir."), **base))
        return 2
    auth, url = resolve_endpoint(cfg, servico)
    if not url:
        print_json(result_erro(tr("endpoint nao resolvido para UF/ambiente/servico"), **base))
        return 2
    # P3 — gate + allowlist ANTES de qualquer rede (o servico aqui ja e
    # o correto: RecepcaoEvento p/ cancelar/CC-e, Inutilizacao p/ inutilizar).
    try:
        verificar_url_transmissao(url, ambiente, args.producao_confirmada)
    except ValueError as exc:
        print_json(result_erro(str(exc), **base))
        return 3
    try:
        resp = transmitir_soap(url, assinado.read_text(encoding="utf-8"), soap_ns, cfg)
    except Exception:
        print_json(result_erro(tr("falha na transmissao (verifique vault, rede e endpoint; detalhe omitido por seguranca)"), **base))
        return 3
    resumo = {"numero": chave[-4:] if chave else f"{args.serie}-{args.n_ini}-{args.n_fim}",
              "ambiente": ambiente, "protocolo": resp.get("nProt", ""), "cStat": resp.get("cStat", ""),
              "xMotivo": resp.get("xMotivo", ""), "arquivo": f"eventos/{nome}"}
    (EVENTOS_DIR / (nome.replace(".xml", ".json"))).write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    print_json(result_ok(modo="transmitido", **base, **resumo))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
