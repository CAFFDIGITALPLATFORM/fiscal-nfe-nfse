#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""adapter_homologacao.py — adaptador NF-e SOMENTE em homologação (LOCAL).

Só este script (e os demais em scripts/local/) lê vault/. A IA/MCP nunca
veem senha, .pfx, token CSC ou conteúdo da vault.

Regras invioláveis:
  - FORÇA tpAmb=2 e ambiente=homologacao. Se vault.yaml, a entrada ou
    qualquer argumento pedir produção (tpAmb=1 / ambiente=producao),
    RECUSA com "producao bloqueada neste adaptador" — sem transmitir nada.
  - Sem vault completo, retorna "vault incompleto" (dry-run e real).
  - Só transmite XML ASSINADO, gerado pelo layout_formulator a partir
    do layout da empresa. DRAFT nunca é transmitido.

Fluxo --emitir:
  1. valida produção bloqueada + vault completo + entrada + layout
  2. resolve o endpoint de HOMOLOGAÇÃO via data/endpoints.json
  3. gera o XML com layout_formulator.py (layout da empresa)
  4. assina com xmlsec1, se instalado; sem ele, para em DRAFT (honesto)
  5. transmite em homologação via send_nfe.py
  6. grava vault/saida/homologacao-<numero>.json (só status, chave
     mascarada, protocolo, ambiente=homologacao)

Uso:
    python3 scripts/local/adapter_homologacao.py --status [--json]
    python3 scripts/local/adapter_homologacao.py --dry-run --entrada exemplo-nfe-001.json [--layout empresa-padrao.json] [--json]
    python3 scripts/local/adapter_homologacao.py --emitir --entrada exemplo-nfe-001.json [--layout empresa-padrao.json] [--json]
""")
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _vault_common import (  # noqa: E402
    ROOT, VAULT, SAIDA, ENDPOINTS, load_vault_yaml, load_entrada,
    mask_chave, mask_cnpj, print_json, result_ok, result_erro,
    vault_completo, vault_status,
)
from layout_formulator import safe_layout_name  # noqa: E402
from _seguranca import (  # noqa: E402
    endpoint_permitido, transmissao_habilitada,
)

LOCAL = Path(__file__).resolve().parent


def producao_bloqueada(cfg, entrada):
    tr("""Qualquer sinal de produção → bloqueio. Retorna o motivo ou None.""")
    if str(cfg.get("ambiente", "")).lower() == "producao":
        return tr("vault.yaml pede ambiente=producao")
    if str(cfg.get("tpAmb", "")).strip() == "1":
        return tr("vault.yaml pede tpAmb=1 (producao)")
    if str(entrada.get("ambiente", "")).lower() == "producao":
        return tr("entrada pede ambiente=producao")
    if str(entrada.get("tpAmb", "")).strip() == "1":
        return tr("entrada pede tpAmb=1 (producao)")
    return None


def resolve_homologacao_url(cfg, entrada):
    data = json.loads(ENDPOINTS.read_text(encoding="utf-8"))
    uf = str(entrada.get("uf") or cfg.get("uf", "SP")).upper()
    modelo = str(entrada.get("modelo", "55"))
    key = "nfe" if modelo == "55" else "nfce"
    mapa = data[key].get("uf_para_autorizador", {})
    auth = uf if uf in data[key]["autorizadores"] else mapa.get(uf)
    if not auth:
        return None, None
    svc = data[key]["autorizadores"][auth].get("homologacao", {}).get("NFeAutorizacao") or \
        data[key]["autorizadores"][auth].get("homologacao", {}).get("NfeAutorizacao")
    return auth, (svc.get("url") if svc else None)


def run_script(name, argv, timeout=120):
    proc = subprocess.run([sys.executable, str(LOCAL / name)] + argv,
                          capture_output=True, text=True, timeout=timeout)
    try:
        return json.loads((proc.stdout or "").strip()), proc.returncode
    except Exception:
        return {"status": "erro", "erro": tr("script local devolveu saida nao-JSON")}, proc.returncode


def status():
    cfg = load_vault_yaml()
    st = vault_status()
    return result_ok(
        adaptador="homologacao",
        tpAmb=2, ambiente="homologacao",
        producao_bloqueada=True,
        transmissao_habilitada=transmissao_habilitada(),
        gate_transmissao=("FISCAL_ALLOW_TRANSMISSION=1 para transmitir; "
                          "sem ela, nada transmite (P3)"),
        vault=st,
        xmlsec1_disponivel=bool(shutil.which("xmlsec1")),
        layouts=sorted(p.name for p in (VAULT / "layouts").glob("*.json")) if (VAULT / "layouts").exists() else [],
        aviso=tr("Homologacao nao tem valor fiscal. Producao e bloqueada neste adaptador."),
    )


def emitir(entrada_nome, layout_nome, dry_run):
    cfg = load_vault_yaml()
    try:
        entrada, _ = load_entrada(entrada_nome)
    except Exception as exc:
        return result_erro(str(exc)), 2
    motivo = producao_bloqueada(cfg, entrada)
    if motivo:
        return result_erro(tr("producao bloqueada neste adaptador"), motivo=motivo,
                           detalhe=tr("Este adaptador só emite em homologacao (tpAmb=2). Para producao, use o fluxo de producao com o contador/biblioteca — nunca por aqui.")), 2
    if not vault_completo():
        return result_erro(tr("vault incompleto"), faltando=vault_status()["faltando"]), 2
    try:
        safe_layout_name(layout_nome)
    except Exception as exc:
        return result_erro(str(exc)), 2
    auth, url = resolve_homologacao_url(cfg, entrada)
    if not url:
        return result_erro(tr("endpoint de homologacao nao resolvido para UF/modelo")), 2
    # P3 — allowlist: o endpoint resolvido tem de estar na allowlist de
    # homologacao antes de assinar/transmitir qualquer coisa.
    if not endpoint_permitido(url, "homologacao"):
        return result_erro(tr("endpoint de homologacao fora da allowlist de transmissao")), 2
    numero = entrada.get("numero", 1)
    if dry_run:
        form, _ = run_script("layout_formulator.py",
                             ["--layout", layout_nome, "--entrada", entrada_nome, "--dry-run", "--json"])
        return result_ok(modo="dry-run", adaptador="homologacao", tpAmb=2,
                         ambiente="homologacao", uf=entrada.get("uf") or cfg.get("uf"),
                         autorizador=auth, endpoint_homologacao=url,
                         layout=layout_nome, entrada=entrada_nome,
                         numero=numero, chave_mascarada=form.get("chave_mascarada", ""),
                         resumo=form.get("resumo"), formulator=form.get("status")), 0
    # 1) Gera o XML com o layout da empresa.
    form, _ = run_script("layout_formulator.py",
                         ["--layout", layout_nome, "--entrada", entrada_nome, "--json"])
    if form.get("status") != "ok":
        return result_erro(tr("formulador de layout falhou"), detalhe=form.get("erro")), 2
    xml_name = form.get("arquivo")
    if not xml_name:
        return result_erro(tr("formulador nao devolveu arquivo XML")), 2
    # 2) Assina com xmlsec1, se instalado. Sem ele: DRAFT — NÃO transmite.
    xml_path = SAIDA / xml_name
    signed_name = xml_name.replace("-layout.xml", "-assinado.xml")
    signed_path = SAIDA / signed_name
    if not shutil.which("xmlsec1"):
        return result_erro(tr("XML nao assinado (DRAFT): xmlsec1 nao encontrado"),
                           detalhe=tr("Assine com xmlsec1, sped-nfe ou NFeWizard antes de transmitir. DRAFT nunca e transmitido."),
                           arquivo=xml_name, modo="DRAFT"), 2
    proc = subprocess.run(["xmlsec1", "--sign", "--output", str(signed_path), str(xml_path)],
                          capture_output=True, timeout=30)
    if proc.returncode != 0 or not signed_path.exists():
        return result_erro(tr("falha ao assinar com xmlsec1"), arquivo=xml_name), 2
    # 3) Transmite SOMENTE em homologação via send_nfe.py.
    sent, _ = run_script("send_nfe.py",
                         ["--xml", signed_name, "--entrada", entrada_nome, "--json"])
    if sent.get("status") != "ok":
        return result_erro(tr("transmissao em homologacao falhou"), detalhe=sent.get("erro"),
                           arquivo=signed_name), 3
    resultado = result_ok(modo="transmitido-homologacao", adaptador="homologacao",
                          tpAmb=2, ambiente="homologacao",
                          uf=entrada.get("uf") or cfg.get("uf"),
                          autorizador=auth, endpoint_homologacao=url,
                          layout=layout_nome, entrada=entrada_nome,
                          numero=numero, protocolo=sent.get("protocolo", tr("nao informado")),
                          chave_mascarada=form.get("chave_mascarada", ""),
                          cnpj_mascarado=mask_cnpj(cfg.get("cnpj", "")))
    SAIDA.mkdir(parents=True, exist_ok=True)
    (SAIDA / f"homologacao-{numero}.json").write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
    return resultado, 0


def main():
    ap = argparse.ArgumentParser(description=tr("Adaptador NF-e SOMENTE em homologacao (tpAmb=2). Producao e bloqueada."))
    ap.add_argument("--status", action="store_true", help=tr("Mostra prontidao do adaptador (vault, endpoint, xmlsec1, layouts)."))
    ap.add_argument("--emitir", action="store_true", help=tr("Gera XML do layout, assina e transmite em homologacao."))
    ap.add_argument("--dry-run", action="store_true", help=tr("Só valida, não grava nem transmite."))
    ap.add_argument("--entrada", help=tr("Nome do JSON em vault/entrada/"))
    ap.add_argument("--layout", default="empresa-padrao.json", help=tr("Nome do layout em vault/layouts/"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.status:
        print_json(status())
        return 0
    if not args.entrada:
        print_json(result_erro(tr("--entrada é obrigatório (nome do JSON em vault/entrada/)")))
        return 2
    resultado, code = emitir(args.entrada, args.layout, dry_run=args.dry_run or not args.emitir)
    print_json(resultado)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
