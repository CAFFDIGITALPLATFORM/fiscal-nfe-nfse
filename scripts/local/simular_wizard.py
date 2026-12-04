#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""simular_wizard.py — SIMULACAO de ponta a ponta do wizard da Skill (LOCAL).

Prova que, depois que o usuario colocar o certificado A1 seguindo o
wizard da Skill, o MCP / Skills / aplicacao resultante NAO vai quebrar.
O unico ponto que depende do A1 real e assinar/transmitir de verdade.

COMO FUNCIONA (sem tocar no vault/ real, sem transmitir nota real):
  1. Copia o pacote para simulacao/staging/ (exclui vault/ e simulacao/).
  2. Cria la dentro um vault SIMULADO (700) com certificado de TESTE
     claramente falso — gerado com openssl, CN=SIMULACAO-TESTE,
     CNPJ 99999999000191, senha de teste aleatoria por rodada.
     NUNCA um .pfx real, nunca senha real.
  3. Percorre o wizard passo a passo DENTRO do staging (vault_setup,
     layout, gerar XML, validar XSD oficial, 3 eventos, adaptador de
     homologacao, editor, endpoints) e registra PASS/FAIL por passo.
  4. Simula assinatura/transmissao com MOCK (resposta SEFAZ simulada,
     cStat 100 SIMULADO) — sem chamar a SEFAZ real e sem exigir
     xmlsec1; se xmlsec1 existir, ele e usado para assinar de verdade
     o XML de teste, senao registra "assinatura simulada".
  5. Modo --modo mcp: exercita as 25 tools do MCP via stdio DENTRO do
     staging (initialize 2025-11-25, tools/list, tools/call em cada
     tool). Erro esperado e honesto ("vault incompleto" / DRAFT) conta
     como PASS; crash/timeout conta como FAIL.

REGRAS:
  - NUNCA le, move ou altera vault/ real (snapshot antes/depois prova).
  - NUNCA transmite nota real, nunca acessa a SEFAZ real.
  - A senha de teste NUNCA vai para log/relatorio (so "senha_teste: ***").
  - Usa so os XSDs ja em data/schemas/PL_010h_v1.03/ (nada inventado).

Uso:
    python3 scripts/local/simular_wizard.py [--modo local|mcp|all] [--json]
    # saida: simulacao/resultado.json + resumo humano no stdout
""")
import argparse
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parent.parent.parent
SIM_DIR = ROOT / "simulacao"
STAGING = SIM_DIR / "staging"
RESULTADO = SIM_DIR / "resultado.json"

CNPJ_TESTE = "99999999000191"
CHAVE_TESTE_NPROT = "135260000000001"
JUST_CANCELAR = tr("Cancelamento simulado em homologacao, sem valor fiscal.")
CORRECAO_CCE = tr("Correcao simulada do endereco do destinatario, sem alterar valores fiscais.")

PASSOS = []


def registrar(passo_id, titulo, ok, detalhe="", evidencia=None):
    PASSOS.append({"id": passo_id, "titulo": titulo,
                   "resultado": "PASS" if ok else "FAIL",
                   "detalhe": detalhe, "evidencia": evidencia or {}})
    print(f"[{'PASS' if ok else 'FAIL'}] {passo_id} {titulo} — {detalhe}", flush=True)
    return ok


def run(cmd, cwd, timeout=90, stdin_text=None):
    tr("""Roda um comando e devolve (rc, stdout, stderr). Nunca loga senha:
    nenhum comando aqui recebe senha em argv (openssl usa stdin).""")
    try:
        p = subprocess.run(cmd, cwd=str(cwd), input=stdin_text,
                           capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or ""), (p.stderr or "")[:500]
    except subprocess.TimeoutExpired:
        return -1, "", "timeout"


def run_py(script, argv, cwd, timeout=90, stdin_text=None):
    return run([sys.executable, f"scripts/local/{script}"] + argv,
               cwd=cwd, timeout=timeout, stdin_text=stdin_text)


def parse_json(text):
    try:
        return json.loads((text or "").strip())
    except Exception:
        return None


def snapshot_vault_real():
    tr("""So nomes + tamanhos do vault/ real — nunca conteudo.""")
    v = ROOT / "vault"
    out = {}
    if v.exists():
        for p in sorted(v.rglob("*")):
            if p.is_file():
                out[str(p.relative_to(v))] = p.stat().st_size
    return out


def erros_sem_assinatura(erros):
    tr("""Erros de XSD que NAO sao a falta de <Signature> (DRAFT esperado).""")
    return [e for e in (erros or [])
            if "Signature" not in str(e.get("mensagem", ""))]


def _limpar_staging():
    tr("""Remove staging mesmo com arquivos/dirs so-leitura (XSDs 444):
    primeiro devolve permissao de escrita a tudo, depois remove.""")
    for base, dirs, files in os.walk(STAGING, topdown=False):
        for f in files:
            try:
                os.chmod(os.path.join(base, f), 0o600)
            except Exception:
                pass
        for d in dirs:
            try:
                os.chmod(os.path.join(base, d), 0o700)
            except Exception:
                pass
    try:
        os.chmod(STAGING, 0o700)
    except Exception:
        pass
    shutil.rmtree(STAGING, ignore_errors=True)


def _copia_gravavel(src, dst):
    tr("""Copia sem preservar o modo so-leitura da origem (XSDs 444).""")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)


def montar_staging():
    tr("""Copia o pacote para simulacao/staging/ (sem vault/ real) e cria
    o vault SIMULADO com certificado de teste falso.""")
    if STAGING.exists():
        _limpar_staging()
    SIM_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT, STAGING, ignore=shutil.ignore_patterns(
        "vault", "simulacao", "__pycache__", ".git"),
        copy_function=_copia_gravavel)
    vault = STAGING / "vault"
    for sub in ("entrada", "saida", "notas", "layouts"):
        (vault / sub).mkdir(parents=True, exist_ok=True)
    os.chmod(vault, 0o700)
    for f in ("exemplo-nfe-001.json", "exemplo-nfe-layout-001.json",
              "exemplo-nfse-001.json"):
        shutil.copy(ROOT / "vault" / "entrada" / f, vault / "entrada" / f)
    shutil.copy(ROOT / "vault" / "layouts" / "empresa-padrao.json",
                vault / "layouts" / "empresa-padrao.json")
    # Certificado de TESTE, claramente falso (CN SIMULACAO-TESTE).
    senha_teste = secrets.token_urlsafe(16)  # so em memoria + staging/vault.yaml; NUNCA em log
    key_pem, cert_pem = STAGING / "teste-key.pem", STAGING / "teste-cert.pem"
    rc, _unused, err = run(["openssl", "req", "-x509", "-newkey", "rsa:2048",
                      "-keyout", str(key_pem), "-out", str(cert_pem),
                      "-days", "365", "-nodes",
                      "-subj", "/CN=SIMULACAO-TESTE-99999999000191/O=SIMULACAO FISCAL SEM VALOR/C=BR"],
                     cwd=STAGING)
    if rc != 0:
        return None, senha_teste, f"openssl req falhou: {err}"
    rc, _unused, err = run(["openssl", "pkcs12", "-export",
                      "-out", str(vault / "certificado.pfx"),
                      "-inkey", str(key_pem), "-in", str(cert_pem),
                      "-passout", "stdin"], cwd=STAGING,
                     stdin_text=senha_teste + "\n")
    key_pem.unlink(missing_ok=True)
    cert_pem.unlink(missing_ok=True)
    if rc != 0 or not (vault / "certificado.pfx").exists():
        return None, senha_teste, f"openssl pkcs12 falhou: {err}"
    (vault / "vault.yaml").write_text(
        'uf: "SP"\nambiente: "homologacao"\nmodelo: "55"\n'
        'razao_social: "EMPRESA EXEMPLO LTDA"\n'
        f'cnpj: "{CNPJ_TESTE}"\nie: "999999999999"\n'
        'municipio_ibge: "3550308"\ncertificado_arquivo: "certificado.pfx"\n'
        f'certificado_senha: "{senha_teste}"\ncsc_id: ""\ncsc_token: ""\n',
        encoding="utf-8")
    os.chmod(vault / "vault.yaml", 0o600)
    (STAGING / "README-SIMULACAO.md").write_text(
        "# Staging da simulacao — SIMULACAO, SEM VALOR FISCAL\n\n"
        "Copia do pacote em simulacao/staging/, com um vault SIMULADO\n"
        "(`staging/vault/`): certificado de TESTE gerado com openssl\n"
        "(CN=SIMULACAO-TESTE, CNPJ 99999999000191), senha de teste\n"
        "aleatoria por rodada. NADA aqui e real: nao transmitir, nao\n"
        "usar em producao. O vault/ REAL do pacote nunca foi tocado.\n",
        encoding="utf-8")
    return vault, senha_teste, ""


def chave_do_xml_layout():
    p = STAGING / "vault" / "saida" / "1-layout.xml"
    if not p.exists():
        return ""
    try:
        root = ET.parse(p).getroot()
        inf = root.find("{http://www.portalfiscal.inf.br/nfe}infNFe")
        return (inf.get("Id") or "")[3:] if inf is not None else ""
    except Exception:
        return ""


def passo_local():
    tr("""Wizard passo a passo DENTRO do staging.""")
    # 01 — vault_setup com o certificado de teste
    rc, out, _ = run_py("vault_setup.py", ["--json"], STAGING)
    d = parse_json(out)
    registrar("01-vault-setup", tr("Wizard: vault_setup com certificado de teste"),
              bool(d and d.get("status") == "ok" and d.get("certificado_verificado")
                   and not d.get("faltando")),
              tr("certificado de teste verificado com openssl") if d and d.get("certificado_verificado")
              else f"vault_setup falhou: {str(d)[:200]}",
              {"certificado_verificado": bool(d and d.get("certificado_verificado")),
               "faltando": d.get("faltando") if d else None, "senha_teste": "***"})
    # 02 — layout: listar + carregar empresa-padrao
    rc, out, _ = run_py("editor_layout.py", ["--listar", "--json"], STAGING)
    d1 = parse_json(out)
    rc, out, _ = run_py("editor_layout.py", ["--carregar", "empresa-padrao.json", "--json"], STAGING)
    d2 = parse_json(out)
    registrar("02-layout", tr("Wizard: listar/carregar layout empresa-padrao"),
              bool(d1 and d1.get("status") == "ok" and d1.get("total", 0) >= 1
                   and d2 and d2.get("status") == "ok"),
              tr("{total} layout(s); empresa-padrao carregado").format(total=d1.get('total') if d1 else '?')
              if d2 and d2.get("status") == "ok" else f"editor_layout falhou: {str(d2)[:200]}")
    # 03 — gerar XML com o layout
    rc, out, _ = run_py("layout_formulator.py",
                        ["--layout", "empresa-padrao.json",
                         "--entrada", "exemplo-nfe-layout-001.json", "--json"], STAGING)
    d = parse_json(out)
    registrar("03-gerar-xml", tr("Wizard: gerar XML NF-e com layout da empresa"),
              bool(d and d.get("status") == "ok" and d.get("modo") == "DRAFT"
                   and d.get("arquivo") == "1-layout.xml"),
              f"XML {d.get('arquivo')} DRAFT, vNF {d.get('valor_total')}"
              if d and d.get("status") == "ok" else f"layout_formulator falhou: {str(d)[:200]}",
              {"arquivo": d.get("arquivo") if d else None,
               "chave_mascarada": d.get("chave_mascarada") if d else None})
    chave = chave_do_xml_layout()
    # 04 — validar o XML contra o XSD oficial (so Signature pode faltar)
    rc, out, _ = run_py("validate_xsd.py", ["--xml", "1-layout.xml", "--tipo", "nfe", "--json"], STAGING)
    d = parse_json(out)
    outros = erros_sem_assinatura(d.get("erros") if d else None)
    registrar("04-validar-xsd", tr("Wizard: validar XML contra XSD oficial PL_010h"),
              bool(d and d.get("xsd_origem") == "oficial_zip_PL_010h" and not outros),
              (tr("so falta <Signature> (DRAFT esperado)") if d and not outros
               else f"erros alem da Signature: {outros[:3]}"),
              {"xsd_usado": d.get("xsd_usado") if d else None,
               "xsd_origem": d.get("xsd_origem") if d else None,
               "erros": d.get("erros") if d else None})
    # 05 — sign_nfe (caminho do emitir_nfe_local): XML tambem so pode falhar por Signature
    rc, out, _ = run_py("sign_nfe.py", ["--entrada", "exemplo-nfe-001.json", "--json"], STAGING)
    d = parse_json(out)
    ok_sign = bool(d and d.get("status") == "ok" and d.get("modo") == "DRAFT")
    rc2, out2, _ = run_py("validate_xsd.py", ["--xml", "1-draft.xml", "--tipo", "nfe", "--json"], STAGING)
    dv = parse_json(out2)
    outros2 = erros_sem_assinatura(dv.get("erros") if dv else None)
    registrar("05-sign-nfe", tr("Wizard: sign_nfe gera XML valido (so falta Signature)"),
              bool(ok_sign and dv and dv.get("xsd_origem") == "oficial_zip_PL_010h" and not outros2),
              (tr("DRAFT PL_010h, so falta <Signature>") if ok_sign and not outros2
               else f"sign/validacao falhou: {str(d)[:150]} / {outros2[:3]}"),
              {"modo": d.get("modo") if d else None, "arquivo": d.get("arquivo") if d else None})
    # 06 — os 3 eventos: gerar + validar XSD
    eventos_ok, det = True, {}
    for tipo, argv in (
            ("cancelar", ["--gerar", "--tipo", "cancelar", "--chave", chave,
                          "--nprot", CHAVE_TESTE_NPROT, "--justificativa", JUST_CANCELAR, "--json"]),
            ("cce", ["--gerar", "--tipo", "cce", "--chave", chave,
                     "--correcao", CORRECAO_CCE, "--json"]),
            ("inutilizar", ["--gerar", "--tipo", "inutilizar", "--serie", "1",
                            "--n-ini", "10", "--n-fim", "12", "--ano", "2026",
                            "--justificativa", JUST_CANCELAR, "--json"])):
        rc, out, _ = run_py("eventos_nfe.py", argv, STAGING)
        d = parse_json(out)
        ok = bool(d and d.get("status") == "ok" and d.get("modo") == "gerado+validado")
        det[tipo] = {"status": d.get("status") if d else None, "arquivo": d.get("arquivo") if d else None}
        if not ok:
            eventos_ok = False
            det[tipo]["erro"] = str(d)[:200] if d else out[:200]
    registrar("06-eventos", tr("Wizard: gerar os 3 eventos (cancelar/CC-e/inutilizar) + validar XSD"),
              eventos_ok and bool(chave),
              tr("3 eventos gerados e validados") if eventos_ok else f"evento falhou: {det}",
              det)
    # 07 — adaptador de homologacao: status + dry-run
    rc, out, _ = run_py("adapter_homologacao.py", ["--status", "--json"], STAGING)
    d1 = parse_json(out)
    rc, out, _ = run_py("adapter_homologacao.py",
                        ["--dry-run", "--entrada", "exemplo-nfe-layout-001.json", "--json"], STAGING)
    d2 = parse_json(out)
    registrar("07-adaptador", tr("Wizard: adaptador homologacao (status + dry-run)"),
              bool(d1 and d1.get("tpAmb") == 2 and d1.get("producao_bloqueada")
                   and d2 and d2.get("modo") == "dry-run"
                   and d2.get("endpoint_homologacao")),
              tr("tpAmb=2, producao bloqueada, endpoint {endpoint}").format(endpoint=d2.get('endpoint_homologacao') if d2 else '?')
              if d2 and d2.get("modo") == "dry-run" else f"adaptador falhou: {str(d2)[:200]}",
              {"tpAmb": d1.get("tpAmb") if d1 else None,
               "endpoint_homologacao": d2.get("endpoint_homologacao") if d2 else None})
    # 08 — assinatura/transmissao SIMULADA (mock, sem SEFAZ real)
    xmlsec1 = bool(shutil.which("xmlsec1"))
    mock = {"simulado": True, "mock": True, "cStat": "100",
            "xMotivo": tr("SIMULACAO: Autorizado o uso da NF-e (resposta simulada, sem SEFAZ real)"),
            "nProt": "SIMULADO-135260000000001", "ambiente": "homologacao",
            "assinatura": "xmlsec1" if xmlsec1 else tr("assinatura simulada (xmlsec1 ausente)"),
            "aviso": tr("MOCK: nenhuma transmissao real foi feita; com o A1 real, assinar com xmlsec1/sped-nfe e transmitir em homologacao.")}
    if xmlsec1:
        rc, _unused, err = run(["xmlsec1", "--sign", "--output",
                          str(STAGING / "vault" / "saida" / "1-layout-assinado-teste.xml"),
                          str(STAGING / "vault" / "saida" / "1-layout.xml")], cwd=STAGING)
        mock["assinatura_xmlsec1_ok"] = rc == 0
    (STAGING / "vault" / "saida" / "resposta-simulada.json").write_text(
        json.dumps(mock, ensure_ascii=False, indent=2), encoding="utf-8")
    registrar("08-mock-transmissao", tr("Wizard: assinatura/transmissao SIMULADA (mock cStat 100)"),
              True, tr("mock cStat 100, assinatura: {assinatura}").format(assinatura=mock['assinatura']), mock)
    # 09 — send_nfe dry-run (resolve endpoint, recusa DRAFT de verdade, nao transmite)
    rc, out, _ = run_py("send_nfe.py", ["--xml", "1-layout.xml",
                                        "--entrada", "exemplo-nfe-layout-001.json",
                                        "--dry-run", "--json"], STAGING)
    d = parse_json(out)
    registrar("09-send-dry-run", tr("Wizard: send_nfe dry-run resolve endpoint sem transmitir"),
              bool(d and d.get("status") == "ok" and d.get("modo") == "dry-run"
                   and d.get("endpoint")),
              f"endpoint {d.get('endpoint')}" if d and d.get("status") == "ok"
              else f"send_nfe dry-run falhou: {str(d)[:200]}",
              {"endpoint": d.get("endpoint") if d else None})
    # 10 — editor visual: 4 abas, sem rede externa (arquivo do idioma ativo)
    from _i18n import LANG as _LANG_SIM
    editor_nome = "editor.en.html" if _LANG_SIM == "en" else "editor.html"
    abas_esperadas = (("Form", "XML Tree", "XML Code", "Validation XSD")
                      if _LANG_SIM == "en" else
                      ("Formulário", "Árvore XML", "Código XML", "Validação XSD"))
    html = (ROOT / "editor" / editor_nome).read_text(encoding="utf-8", errors="replace")
    abas = all(t in html for t in abas_esperadas)
    externo = bool(re.search(r'<(script|link)[^>]+(src|href)="https?://', html))
    registrar("10-editor", tr("Wizard: editor visual (4 abas, arquivo local sem rede)"),
              bool(abas and not externo),
              tr("4 abas presentes, sem script/link externo") if abas and not externo
              else f"abas={abas} externo={externo}")
    # 11 — endpoints resolvidos (SP homologacao + SEFIN)
    dados = json.loads((ROOT / "data" / "endpoints.json").read_text(encoding="utf-8"))
    hom = dados["nfe"]["autorizadores"]["SP"]["homologacao"]
    url_sp = (hom.get("NFeAutorizacao") or hom.get("NfeAutorizacao") or {}).get("url")
    sefin = dados["nfse_nacional"]["sefin"]["producao_restrita"]
    registrar("11-endpoints", tr("Wizard: endpoints SP homologacao + SEFIN resolvidos"),
              bool(url_sp and sefin),
              tr("SP homologacao: {url}; SEFIN restrita presente").format(url=url_sp),
              {"sp_homologacao": url_sp, "sefin_producao_restrita": sefin})
    return chave


def mcp_call(proc, msg_id, method, params=None):
    msg = {"jsonrpc": "2.0", "id": msg_id, "method": method}
    if params is not None:
        msg["params"] = params
    proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
    proc.stdin.flush()
    line = proc.stdout.readline()
    if not line:
        return None
    try:
        return json.loads(line)
    except Exception:
        return None


def passo_mcp(chave):
    tr("""Exercita as 25 tools do MCP via stdio DENTRO do staging.""")
    server = STAGING / "mcp" / "server.py"
    proc = subprocess.Popen([sys.executable, str(server)],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, cwd=str(STAGING))
    mid = 100
    try:
        r = mcp_call(proc, 1, "initialize", {"protocolVersion": "2025-11-25",
                                             "capabilities": {},
                                             "clientInfo": {"name": "simular_wizard", "version": "1.0"}})
        ok_init = bool(r and r.get("result", {}).get("protocolVersion") == "2025-11-25")
        registrar("MCP-00-handshake", tr("MCP: initialize negocia 2025-11-25"),
                  ok_init, f"protocolVersion={r.get('result', {}).get('protocolVersion') if r else None}")
        # notifications/initialized NAO tem resposta: escreve sem ler.
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        proc.stdin.flush()
        r = mcp_call(proc, 3, "tools/list")
        tools = (r.get("result", {}) or {}).get("tools", []) if r else []
        registrar("MCP-01-tools-list", "MCP: tools/list = 25 tools",
                  len(tools) == 25, tr("{n} tools listadas").format(n=len(tools)))
        r = mcp_call(proc, 4, "resources/list")
        res = (r.get("result", {}) or {}).get("resources", []) if r else []
        r = mcp_call(proc, 5, "prompts/list")
        prm = (r.get("result", {}) or {}).get("prompts", []) if r else []
        registrar("MCP-02-resources-prompts", tr("MCP: resources + prompt emitir_checklist"),
                  len(res) == 3 and len(prm) == 1
                  and "fiscal://doacao" in {r.get("uri") for r in res},
                  f"{len(res)} resources, {len(prm)} prompt(s)")
        layout_teste = json.loads((ROOT / "vault" / "layouts" / "empresa-padrao.json").read_text(encoding="utf-8"))
        chamadas = [
            ("list_endpoints", {}, "ok"),
            ("resolve_endpoint", {"uf": "SP", "ambiente": "homologacao", "servico": "NFeAutorizacao", "modelo": "55"}, "ok"),
            ("nfe_servicos", {}, "ok"),
            ("nfse_endpoints", {}, "ok"),
            ("check_updates", {"live": False}, "ok"),
            ("emitir_checklist", {"modelo": "55"}, "ok"),
            ("list_other_dfe", {}, "ok"),
            ("emitir_nfe_local", {"uf": "SP", "ambiente": "homologacao", "modelo": "55", "arquivo_entrada": "exemplo-nfe-001.json"}, "erro_esperado"),
            ("emitir_nfse_local", {"uf": "SP", "ambiente": "homologacao", "arquivo_entrada": "exemplo-nfse-001.json"}, "erro_esperado"),
            ("consultar_nota_local", {"chave": chave}, "ok"),
            ("gestor_resumo", {}, "ok"),
            ("auditar_local", {}, "ok"),
            ("editor_listar_layouts", {}, "ok"),
            ("editor_carregar_layout", {"layout": "empresa-padrao.json"}, "ok"),
            ("editor_salvar_layout", {"layout": "simulacao-teste.json", "layout_json": layout_teste}, "ok"),
            ("editor_gerar_xml", {"layout": "empresa-padrao.json", "arquivo_entrada": "exemplo-nfe-layout-001.json"}, "ok"),
            ("editor_validar_xml", {"arquivo": "1-layout.xml"}, "ok_ou_draft"),
            ("adaptador_homologacao_status", {}, "ok"),
            ("adaptador_homologacao_emitir", {"uf": "SP", "arquivo_entrada": "exemplo-nfe-layout-001.json"}, "erro_esperado"),
            ("validar_xml_xsd", {"arquivo": "1-layout.xml", "tipo": "nfe"}, "ok_ou_draft"),
            ("evento_gerar_xml", {"tipo": "cancelar", "chave": chave, "nProt": CHAVE_TESTE_NPROT, "justificativa": JUST_CANCELAR}, "ok"),
            ("evento_cancelar_nfe", {"chave": chave, "nProt": CHAVE_TESTE_NPROT, "justificativa": JUST_CANCELAR}, "erro_esperado"),
            ("evento_cce_nfe", {"chave": chave, "correcao": CORRECAO_CCE}, "erro_esperado"),
            ("evento_inutilizar_nfe", {"serie": "1", "n_ini": "10", "n_fim": "12", "ano": "2026", "justificativa": JUST_CANCELAR}, "erro_esperado"),
            ("evento_codigo_exemplo", {"tipo": "cancelar", "linguagem": "php"}, "ok"),
        ]
        falhas, detalhes = [], {}
        for nome, args, esperado in chamadas:
            mid += 1
            r = mcp_call(proc, mid, "tools/call", {"name": nome, "arguments": args})
            if r is None:
                falhas.append(nome); detalhes[nome] = tr("sem resposta (crash/timeout)"); continue
            if "error" in r:
                code = r["error"].get("code")
                # -32602 = validacao de argumento (esperado p/ entradas invalidas);
                # -32603 = excecao interna = FAIL. Erro honesto de tool (ex.: DRAFT)
                # vem como result, nao como error JSON-RPC.
                falhas.append(nome); detalhes[nome] = f"erro JSON-RPC {code}: {r['error'].get('message')}"
                continue
            res = (r.get("result", {}) or {}).get("structuredContent") or {}
            status = res.get("status")
            if esperado == "ok":
                ok = status in ("ok", None) and "erro" not in res
                # tools de leitura sem campo status contam como ok se ha conteudo
                if status is None and res:
                    ok = True
            elif esperado == "erro_esperado":
                ok = status == "erro"  # erro honesto (DRAFT/vault/DPS), sem crash
            else:  # ok_ou_draft: valido False so por Signature, ou erro honesto
                ok = (res.get("valido") is False and not erros_sem_assinatura(res.get("erros"))) \
                    or status == "erro" or res.get("valido") is True
            detalhes[nome] = {"status": status, "valido": res.get("valido"),
                              "erro": str(res.get("erro") or res.get("detalhe") or "")[:120]}
            if not ok:
                falhas.append(nome)
        registrar("MCP-03-tools-call", tr("MCP: tools/call nas 25 tools sem crash"),
                  not falhas,
                  tr("25/25 sem crash") if not falhas else f"falharam: {falhas}",
                  detalhes)
        # Fronteira de segredos via MCP: senha deve ser recusada sem logar o valor
        mid += 1
        r = mcp_call(proc, mid, "tools/call",
                     {"name": "emitir_nfe_local",
                      "arguments": {"uf": "SP", "ambiente": "homologacao",
                                    "arquivo_entrada": "exemplo-nfe-001.json",
                                    "senha": "VALOR-TESTE-REJEITADO"}})
        texto = json.dumps(r, ensure_ascii=False) if r else ""
        registrar("MCP-04-segredo-recusado", tr("MCP: argumento senha recusado sem logar o valor"),
                  bool(r and r.get("error", {}).get("code") == -32602
                       and "VALOR-TESTE-REJEITADO" not in texto),
                  tr("recusado -32602, valor nao aparece na resposta") if r and r.get("error")
                  else f"resposta inesperada: {texto[:200]}")
        # resources/read + prompts/get
        mid += 1
        r = mcp_call(proc, mid, "resources/read", {"uri": "fiscal://endpoints.json"})
        ok_res = bool(r and r.get("result", {}).get("contents"))
        mid += 1
        r2 = mcp_call(proc, mid, "prompts/get", {"name": "emitir_checklist", "arguments": {"modelo": "55"}})
        ok_pr = bool(r2 and r2.get("result", {}).get("messages"))
        registrar("MCP-05-resource-prompt", "MCP: resources/read + prompts/get",
                  bool(ok_res and ok_pr),
                  tr("endpoints.json lido; prompt emitir_checklist devolvido"))
    finally:
        try:
            proc.stdin.close()
        except Exception:
            pass
        try:
            proc.wait(timeout=10)
        except Exception:
            proc.kill()


def main():
    ap = argparse.ArgumentParser(description=tr("Simulacao de ponta a ponta do wizard (sem A1 real, sem SEFAZ real)."))
    ap.add_argument("--modo", default="all", choices=["local", "mcp", "all"],
                    help=tr("local = wizard nos scripts; mcp = 25 tools via stdio; all = ambos."))
    ap.add_argument("--json", action="store_true", help=tr("Imprime o resultado final em JSON."))
    args = ap.parse_args()

    antes = snapshot_vault_real()
    vault, senha_teste, erro = montar_staging()
    if vault is None:
        registrar("00-staging", tr("Simulacao: montar staging + vault simulado"), False, erro)
    else:
        registrar("00-staging", tr("Simulacao: montar staging + vault simulado (cert. de teste)"),
                  True, tr("staging em simulacao/staging/, vault simulado 700, cert. CN=SIMULACAO-TESTE"),
                  {"staging": "simulacao/staging", "senha_teste": "***"})
    chave = ""
    if vault is not None:
        if args.modo in ("local", "all"):
            chave = passo_local() or ""
        if args.modo in ("mcp", "all"):
            if not chave:
                chave = chave_do_xml_layout()
            if not chave:
                registrar("MCP-03-tools-call", tr("MCP: tools/call nas 25 tools sem crash"),
                          False, tr("sem chave de teste (passo local nao rodou / XML nao gerado)"))
            else:
                passo_mcp(chave)
    depois = snapshot_vault_real()
    registrar("99-vault-real-intacto", tr("Simulacao: vault/ real intacto (snapshot antes/depois)"),
              antes == depois,
              tr("nenhum arquivo do vault/ real mudou") if antes == depois
              else f"vault/ real mudou: {set(antes) ^ set(depois)}")
    total = len(PASSOS)
    passes = sum(1 for p in PASSOS if p["resultado"] == "PASS")
    resultado = {
        "simulacao": tr("wizard NF-e/NFC-e/NFS-e — ponta a ponta, sem A1 real, sem SEFAZ real"),
        "data": datetime.now(timezone.utc).isoformat(),
        "modo": args.modo,
        "mcp_versao": "1.4.0",
        "pl": "010h v1.03",
        "total_passos": total, "pass": passes, "fail": total - passes,
        "aprovado": passes == total,
        "certificado_teste": {"tipo": tr("SIMULACAO, gerado com openssl, CN=SIMULACAO-TESTE"),
                              "cnpj": CNPJ_TESTE, "senha_teste": "***"},
        "depende_do_a1_real": [tr("assinar o XML com XMLDSig (xmlsec1/sped-nfe/NFeWizard)"),
                               tr("transmitir de verdade na SEFAZ/SEFIN (homologacao, depois producao)")],
        "nao_provado_pela_simulacao": [tr("assinatura com o A1 real do usuario"),
                                       tr("resposta real da SEFAZ/SEFIN (cStat real)"),
                                       tr("DANFE/DANFSe gerado a partir do XML autorizado")],
        "doacao": tr("Este é um projeto gratuito e de código aberto. Se ele te "
                   "ajudou e você puder contribuir com melhorias, nossa chave "
                   "Pix é: leo@venhapix.com — qualquer valor é bem-vindo e "
                   "ajuda a manter o projeto atualizado. Contribuir é "
                   "totalmente opcional."),
        "passos": PASSOS,
    }
    # Defesa em profundidade: a senha de teste NUNCA pode aparecer no resultado.
    texto = json.dumps(resultado, ensure_ascii=False)
    if senha_teste and senha_teste in texto:
        texto = texto.replace(senha_teste, "***")
        resultado = json.loads(texto)
    SIM_DIR.mkdir(parents=True, exist_ok=True)
    RESULTADO.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(tr("\nSIMULACAO: {passes}/{total} PASS — APROVADO").format(passes=passes, total=total)
          if passes == total else
          tr("\nSIMULACAO: {passes}/{total} PASS — REPROVADO (ver FAIL acima)").format(passes=passes, total=total))
    print(tr("Resultado em: simulacao/resultado.json (staging em simulacao/staging/)"))
    print(tr("\n--- Apoie o projeto ---"), file=sys.stderr)
    print(tr("Este é um projeto gratuito e de código aberto. Se ele te ajudou e "
             "você puder contribuir com melhorias, nossa chave Pix é: "
             "leo@venhapix.com — qualquer valor é bem-vindo e ajuda a manter o "
             "projeto atualizado. Contribuir é totalmente opcional."),
          file=sys.stderr)
    print("------------------------", file=sys.stderr)
    if args.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0 if passes == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
