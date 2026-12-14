#!/usr/bin/env python3
from _i18n import tr  # noqa: E402
tr("""monitorar.py — monitoramento por hash das fontes fiscais oficiais (P1).

Mecanismo adaptado do catalog.py do pacote externo (GET + SHA-256 do
conteudo normalizado + snapshots.json + changes.json), SEM copiar os
defeitos dele:
  - fonte que falha NAO recebe sha256 de string vazia: fica com
    sha256=None, status 0/erro, e nao gera "mudanca" falsa;
  - o conteudo raspado NAO vira catalogo: mudanca aqui so AVISA;
    endpoint so entra no catalogo apos verificacao (como ja fazemos);
  - sem raspagem de tabelas/linhas sem saneamento.

Uso:
    python3 scripts/local/monitorar.py              # online, todas as fontes
    python3 scripts/local/monitorar.py --offline    # so le snapshots/changes
    python3 scripts/local/monitorar.py --fonte svrs-nfe-servicos
    python3 scripts/local/monitorar.py --json

Grava: data/snapshots.json, data/changes.json, data/last_check.json,
docs/UPDATES.md. Somente leitura publica; nunca transmite nota, nunca
le vault/, nunca usa certificado. Stdlib only.
""")
import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"
SNAPSHOTS_FILE = DATA / "snapshots.json"
CHANGES_FILE = DATA / "changes.json"
LAST_CHECK_FILE = DATA / "last_check.json"
UPDATES_MD = DOCS / "UPDATES.md"

PL_LOCAL = {"pacote": "010h", "versao": "1.03", "data": "13/11/2026"}
USER_AGENT = "fiscal-nfe-nfse-monitor/1.0 (leitura publica; sem certificado)"

# Fontes monitoradas. URLs so das ja verificadas no nosso pacote ou das
# listadas no sources.json interno do pacote externo (comparacao §2/P2).
# Nenhuma URL inventada: Servicos/Documentos/Avisos seguem o padrao
# dfe-portal.svrs.rs.gov.br/<Familia>/<Servicos|Documentos|Avisos>.
FONTES = [
    {"id": "nfe-schemas", "familia": "NF-e/NFC-e", "kind": "schemas_pl",
     "url": "https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=BMPFMBoln3w=",
     "nota": tr("Pagina de Schemas XML do portal NF-e (PL corrente 010h v1.03).")},
    {"id": "nfe-webservices", "familia": "NF-e/NFC-e", "kind": "official_catalog",
     "url": "https://www.nfe.fazenda.gov.br/portal/webservices.aspx",
     "nota": tr("Relacao de Servicos Web (so producao, 15 autorizadores).")},
    {"id": "nfe-homologacao-portal", "familia": "NF-e/NFC-e", "kind": "official_catalog",
     "url": "https://hom.nfe.fazenda.gov.br/portal/webServices.aspx?tipoConteudo=OUC/YVNWZfo=",
     "nota": tr("Portal de homologacao NF-e (pagina de servicos). Fonte do pacote externo.")},
    {"id": "nfe-docs", "familia": "NF-e/NFC-e", "kind": "official_docs",
     "url": "https://www.nfe.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=ndIjl+iEFdE=",
     "nota": tr("Lista de Manuais do portal NF-e.")},
    {"id": "nfe-notes", "familia": "NF-e/NFC-e", "kind": "official_news",
     "url": "https://www.nfe.fazenda.gov.br/portal/informe.aspx?ehCTG=false&page=0&pagesize=30",
     "nota": tr("Informes do portal NF-e. Fonte do pacote externo.")},
    {"id": "svrs-nfe-servicos", "familia": "NF-e/NFC-e", "kind": "official_catalog",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfe/Servicos",
     "nota": tr("Portal SVRS NF-e: producao + homologacao, 160 linhas.")},
    {"id": "cte-svrs", "familia": "CT-e", "kind": "official_catalog",
     "url": "https://dfe-portal.svrs.rs.gov.br/Cte/Servicos",
     "nota": tr("Portal SVRS CT-e (servicos).")},
    {"id": "mdfe-svrs", "familia": "MDF-e", "kind": "official_catalog",
     "url": "https://dfe-portal.svrs.rs.gov.br/Mdfe/Servicos",
     "nota": tr("Portal SVRS MDF-e (servicos).")},
    {"id": "bpe-svrs", "familia": "BP-e", "kind": "official_catalog",
     "url": "https://dfe-portal.svrs.rs.gov.br/Bpe/Servicos",
     "nota": tr("Portal SVRS BP-e (servicos).")},
    {"id": "nfse-docs", "familia": "NFS-e nacional", "kind": "official_docs",
     "url": "https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual",
     "nota": tr("Documentacao tecnica NFS-e (gov.br). Fonte do pacote externo.")},
    {"id": "nfse-api-matrix", "familia": "NFS-e nacional", "kind": "official_catalog",
     "url": "https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/apis-prod-restrita-e-producao",
     "nota": tr("Matriz de APIs NFS-e (prod. restrita e producao). Fonte do pacote externo.")},
    {"id": "sefin-docs", "familia": "NFS-e nacional", "kind": "openapi_index",
     "url": "https://sefin.nfse.gov.br/SefinNacional/docs/index",
     "nota": tr("Swagger SEFIN Nacional (producao).")},
    {"id": "sefin-docs-restrita", "familia": "NFS-e nacional", "kind": "openapi_index",
     "url": "https://sefin.producaorestrita.nfse.gov.br/API/SefinNacional/docs/index",
     "nota": tr("Swagger SEFIN Nacional (producao restrita / testes).")},
    {"id": "adn-docs", "familia": "NFS-e nacional", "kind": "openapi_index",
     "url": "https://adn.nfse.gov.br/docs/index.html",
     "nota": tr("Swagger ADN (producao). Fonte do pacote externo.")},
    {"id": "adn-docs-restrita", "familia": "NFS-e nacional", "kind": "openapi_index",
     "url": "https://adn.producaorestrita.nfse.gov.br/docs/index.html",
     "nota": tr("Swagger ADN (producao restrita). Fonte do pacote externo.")},
    {"id": "sefin-v2-docs", "familia": "NFS-e nacional", "kind": "openapi_index",
     "url": "https://sefin.nfse.gov.br/v2/docs/index",
     "nota": tr("Swagger SEFIN Nacional v2 (NT009, layout 1.02, producao).")},
    {"id": "adn-v2-docs", "familia": "NFS-e nacional", "kind": "openapi_index",
     "url": "https://adn.nfse.gov.br/v2/docs/index.html",
     "nota": tr("Swagger ADN v2 (NT009, layout 1.02, producao).")},
    {"id": "receita-rtc", "familia": "Reforma Tributaria", "kind": "official_news",
     "url": "https://www.gov.br/receitafederal/pt-br/assuntos/noticias/2026/julho/receita-federal-e-comite-gestor-do-ibs-publicam-o-cronograma-de-implementacao-dos-documentos-fiscais-eletronicos-da-reforma-tributaria-do-consumo",
     "nota": tr("Cronograma RTC (Receita/CGIBS). Fonte do pacote externo.")},
    {"id": "cte-notes", "familia": "CT-e", "kind": "official_docs",
     "url": "https://www.cte.fazenda.gov.br/portal/listaConteudo.aspx?tipoConteudo=Y0nErnoZpsg=",
     "nota": tr("Notas tecnicas CT-e. Fonte do pacote externo.")},
    # P2 — NFCom / NF3e / NFAg / NFGas (SVRS: Servicos, Documentos, Avisos).
    {"id": "nfcom-services", "familia": "NFCom", "kind": "official_catalog",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfcom/Servicos",
     "nota": tr("P2: portal SVRS NFCom — servicos.")},
    {"id": "nfcom-docs", "familia": "NFCom", "kind": "official_docs",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfcom/Documentos",
     "nota": tr("P2: portal SVRS NFCom — documentos.")},
    {"id": "nfcom-avisos", "familia": "NFCom", "kind": "official_news",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfcom/Avisos",
     "nota": tr("P2: portal SVRS NFCom — avisos.")},
    {"id": "nf3e-services", "familia": "NF3e", "kind": "official_catalog",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nf3e/Servicos",
     "nota": tr("P2: portal SVRS NF3e — servicos.")},
    {"id": "nf3e-docs", "familia": "NF3e", "kind": "official_docs",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nf3e/Documentos",
     "nota": tr("P2: portal SVRS NF3e — documentos.")},
    {"id": "nf3e-avisos", "familia": "NF3e", "kind": "official_news",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nf3e/Avisos",
     "nota": tr("P2: portal SVRS NF3e — avisos.")},
    {"id": "nfag-services", "familia": "NFAg", "kind": "official_catalog",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfag/Servicos",
     "nota": tr("P2: portal SVRS NFAg — servicos.")},
    {"id": "nfag-docs", "familia": "NFAg", "kind": "official_docs",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfag/Documentos",
     "nota": tr("P2: portal SVRS NFAg — documentos.")},
    {"id": "nfag-avisos", "familia": "NFAg", "kind": "official_news",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfag/Avisos",
     "nota": tr("P2: portal SVRS NFAg — avisos.")},
    {"id": "nfgas-services", "familia": "NFGas", "kind": "official_catalog",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfgas/Servicos",
     "nota": tr("P2: portal SVRS NFGas — servicos.")},
    {"id": "nfgas-docs", "familia": "NFGas", "kind": "official_docs",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfgas/Documentos",
     "nota": tr("P2: portal SVRS NFGas — documentos.")},
    {"id": "nfgas-avisos", "familia": "NFGas", "kind": "official_news",
     "url": "https://dfe-portal.svrs.rs.gov.br/Nfgas/Avisos",
     "nota": tr("P2: portal SVRS NFGas — avisos.")},
]


def _load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def _save_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _normalizar(texto):
    return re.sub(r"\s+", " ", texto).strip()


def _conteudo_estavel(html):
    tr("""Conteudo estavel de uma pagina para hash.

    O HTML cru muda a cada requisicao sem mudar nada de fiscal
    (ex.: comentario `<!-- SRVPRO963 -->` rotativo no rodape do SVRS,
    hrefs relativos/absolutos do gov.br). Por isso o hash e calculado
    sobre o TEXTO VISIVEL (sem script/style/comentarios) + os links de
    servico (hrefs com .asmx, /ws/, /Servicos, /Documentos, /Avisos ou
    host fiscal) — mudanca de endpoint ou de texto continua detectada,
    ruido de servidor nao.
    """)
    from html.parser import HTMLParser

    class _Parser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.texto = []
            self.links = []
            self._ignorar = 0

        def handle_starttag(self, tag, attrs):
            if tag in ("script", "style"):
                self._ignorar += 1
            if tag == "a":
                href = dict(attrs).get("href", "")
                if href.startswith("http"):
                    self.links.append(href)

        def handle_endtag(self, tag):
            if tag in ("script", "style") and self._ignorar:
                self._ignorar -= 1

        def handle_data(self, data):
            if not self._ignorar:
                self.texto.append(data)

    p = _Parser()
    try:
        p.feed(html)
    except Exception:
        return _normalizar(html)
    texto = _normalizar(" ".join(p.texto))
    fiscal = [u for u in sorted(set(p.links))
              if any(k in u for k in (".asmx", "/ws/", "/Servicos",
                                      "/Documentos", "/Avisos", "sefaz",
                                      "svrs", "nfse", "nfe.fazenda"))]
    return texto + "\n" + "\n".join(fiscal)


def _hash_estavel(texto):
    return hashlib.sha256(_conteudo_estavel(texto).encode("utf-8")).hexdigest()


def fetch_fonte(fonte, timeout=20, tentativas=2):
    tr("""GET publico de uma fonte. Falha NAO gera sha256 (fica None).

    Uma nova tentativa apos 5s em 503/429/timeout: o SVRS limita
    requisicoes em rajada (observado em 03/12/2026: HTTP 503 nas
    paginas NF3e/NFAg/NFGas apos 3 rodadas em ~2 min).
    """)
    ultimo = None
    for tentativa in range(tentativas):
        inicio = time.time()
        req = urllib.request.Request(
            fonte["url"],
            headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/json,application/xml,*/*"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                status = getattr(resp, "status", 200)
            texto = raw.decode("utf-8", errors="replace")
            return {"ok": True, "status": status, "bytes": len(raw),
                    "sha256": _hash_estavel(texto),
                    "texto": texto, "erro": None,
                    "elapsed_ms": round((time.time() - inicio) * 1000)}
        except urllib.error.HTTPError as exc:
            try:
                texto = exc.read().decode("utf-8", errors="replace")
            except Exception:
                texto = ""
            ultimo = {"ok": False, "status": exc.code, "bytes": len(texto),
                      "sha256": _hash_estavel(texto) if texto else None,
                      "texto": texto, "erro": f"HTTP {exc.code}",
                      "elapsed_ms": round((time.time() - inicio) * 1000)}
            if exc.code not in (429, 503):
                return ultimo
        except Exception as exc:  # URLError, SSL, timeout, DNS...
            ultimo = {"ok": False, "status": 0, "bytes": 0, "sha256": None,
                      "texto": "", "erro": str(exc)[:200],
                      "elapsed_ms": round((time.time() - inicio) * 1000)}
        if tentativa + 1 < tentativas:
            time.sleep(5)
    return ultimo


def _detectar_pl(texto):
    tr("""PLs mencionados na pagina de schemas + NTs citadas.""")
    pls = sorted(set(re.findall(r"0(10|11)[a-z]", texto, flags=re.IGNORECASE)))
    nts = sorted(set(re.findall(r"NT\s*20\d\d\.\d{3}", texto)))
    return pls, nts


def rodar(online=True, fonte_id=None, timeout=20, delay=1.0):
    tr("""Roda o monitoramento. Devolve o dict do check (serializavel).""")
    agora = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    hoje = date.today().isoformat()
    snapshots = _load_json(SNAPSHOTS_FILE, {})
    changes = _load_json(CHANGES_FILE, [])
    if not isinstance(changes, list):
        changes = []
    fontes = [f for f in FONTES if not fonte_id or f["id"] == fonte_id]
    if fonte_id and not fontes:
        return {"status": "erro", "erro": f"fonte desconhecida: {fonte_id}",
                "fontes_conhecidas": [f["id"] for f in FONTES]}
    sinais, nivel, paginas = [], "OK", {}
    mudancas_novas, pl_visto = [], None
    fontes_ok = fontes_falha = 0
    for i, fonte in enumerate(fontes):
        if online and i > 0 and delay > 0:
            time.sleep(delay)  # nao martelar os portais (rate-limit SVRS)
        if not online:
            snap = snapshots.get(fonte["id"])
            paginas[fonte["id"]] = {"ok": None, "offline": True,
                                    "sha256": (snap or {}).get("sha256"),
                                    "checked_at": (snap or {}).get("checked_at")}
            continue
        res = fetch_fonte(fonte, timeout=timeout)
        texto = res.pop("texto")
        paginas[fonte["id"]] = {"ok": res["ok"], "status": res["status"],
                                "bytes": res["bytes"],
                                "sha256": (res["sha256"] or "")[:16] or None,
                                "erro": res["erro"]}
        if res["ok"]:
            fontes_ok += 1
        else:
            fontes_falha += 1
            sinais.append(f"Fonte {fonte['id']} inacessivel ({fonte['url']}): "
                          f"{res['erro']} — check incompleto para ela.")
            if nivel == "OK":
                nivel = "UNKNOWN"
        # Deteccao de PL/NT na pagina de schemas.
        if fonte["id"] == "nfe-schemas" and res["ok"]:
            pls, nts = _detectar_pl(texto)
            if pls:
                pl_visto = ", ".join("PL_" + p for p in pls)
                for p in pls:
                    if p.lower() > "010h":
                        sinais.append(f"PL novo detectado na pagina schemas: {p} "
                                      f"(local: 010h v1.03) — ATUALIZAR.")
                        nivel = "WARNING"
            if "011a" in texto.lower() or "011k" in texto.lower():
                sinais.append("Pacotes 011a-011k aparecem na pagina de schemas "
                              "(em teste em 10/11/2026). Se sairem de 'em teste', "
                              "atualizar o PL corrente.")
            if nts:
                sinais.append(f"NTs mencionadas na pagina schemas: {', '.join(nts[:10])}.")
        # Comparacao com snapshot anterior.
        anterior = snapshots.get(fonte["id"])
        if res["ok"] and res["sha256"]:
            if anterior is None:
                mudancas_novas.append({
                    "source_id": fonte["id"], "familia": fonte["familia"],
                    "url": fonte["url"], "kind": "baseline",
                    "previous_sha256": None, "current_sha256": res["sha256"],
                    "detected_at": agora,
                    "resumo": "Primeira observacao desta fonte (baseline, nao e mudanca)."})
            elif anterior.get("sha256") and anterior["sha256"] != res["sha256"]:
                mudancas_novas.append({
                    "source_id": fonte["id"], "familia": fonte["familia"],
                    "url": fonte["url"], "kind": "content_changed",
                    "previous_sha256": anterior["sha256"],
                    "current_sha256": res["sha256"],
                    "detected_at": agora,
                    "resumo": "Conteudo da fonte mudou desde o ultimo check — "
                              "revisar antes de emitir com leiaute novo."})
                sinais.append(f"MUDANCA detectada em {fonte['id']}: conteudo "
                              f"diferente do snapshot anterior.")
                if fonte["id"] in ("nfe-schemas", "svrs-nfe-servicos"):
                    nivel = "WARNING"
            else:
                # Conteudo igual — mas se a ultima entrada dessa fonte era
                # status_changed (ela tinha caido), registra a recuperacao.
                ultimas = [m for m in changes if m.get("source_id") == fonte["id"]]
                if ultimas and ultimas[-1].get("kind") == "status_changed":
                    mudancas_novas.append({
                        "source_id": fonte["id"], "familia": fonte["familia"],
                        "url": fonte["url"], "kind": "recovered",
                        "previous_sha256": anterior.get("sha256"),
                        "current_sha256": res["sha256"],
                        "detected_at": agora,
                        "resumo": "Fonte voltou a responder apos falha anterior."})
            snapshots[fonte["id"]] = {"sha256": res["sha256"], "status": res["status"],
                                      "bytes": res["bytes"], "checked_at": agora}
        elif not res["ok"]:
            # Falha nao sobrescreve o ultimo snapshot valido nem gera
            # mudanca falsa (defeito do catalog.py externo, corrigido aqui).
            if anterior and anterior.get("status") not in (None, 0):
                mudancas_novas.append({
                    "source_id": fonte["id"], "familia": fonte["familia"],
                    "url": fonte["url"], "kind": "status_changed",
                    "previous_sha256": anterior.get("sha256"),
                    "current_sha256": None,
                    "detected_at": agora,
                    "resumo": f"Fonte ficou inacessivel (antes HTTP "
                              f"{anterior.get('status')}, agora: {res['erro']})."})
    if online:
        changes = (changes + mudancas_novas)[-1000:]
        _save_json(SNAPSHOTS_FILE, snapshots)
        _save_json(CHANGES_FILE, changes)
    if not online:
        sinais.append("Check offline: sem acesso as fontes; estado lido de "
                      "data/snapshots.json e data/changes.json.")
        nivel = "UNKNOWN"
    if nivel == "OK":
        sinais.append("Nenhuma mudanca de conteudo e nenhum PL novo detectado: "
                      "PL_010h v1.03 continua sendo a versao corrente conhecida.")
    check = {
        "data": hoje, "nivel": nivel,
        "pl_local": dict(PL_LOCAL), "pl_visto": pl_visto,
        "paginas": paginas,
        "total_fontes": len(fontes), "fontes_ok": fontes_ok,
        "fontes_falha": fontes_falha,
        "mudancas_detectadas": [m for m in mudancas_novas
                                if m["kind"] in ("content_changed", "status_changed")],
        "recuperacoes": [m for m in mudancas_novas if m["kind"] == "recovered"],
        "mudancas_baseline": [m for m in mudancas_novas if m["kind"] == "baseline"],
        "ultimas_mudancas": changes[-20:],
        "sinais": sinais,
        "recomendacao": (
            "Atualizar o pacote (revisar as fontes que mudaram e as NTs) "
            "antes de emitir com leiaute novo."
            if nivel == "WARNING" else
            "Check incompleto (alguma fonte inacessivel por HTTP direto — "
            "o portal da Fazenda bloqueia clientes nao-navegador; conferir "
            "a pagina de schemas no navegador). Nada confirmado como "
            "atualizado; repetir o check."
            if nivel == "UNKNOWN" else
            "Nada a atualizar. Repetir o check semanalmente."),
    }
    if online and fonte_id is None:
        # Rodada parcial (--fonte) atualiza snapshots/changes daquela fonte,
        # mas NAO sobrescreve o last_check/UPDATES da rodada completa.
        _save_json(LAST_CHECK_FILE, check)
        UPDATES_MD.parent.mkdir(parents=True, exist_ok=True)
        UPDATES_MD.write_text(render_updates_md(check), encoding="utf-8")
    return check


def render_updates_md(check):
    linhas = [tr("# Atualizacoes — ultimo check (monitoramento por hash)"),
              "",
              f"Data do check: {check['data']}",
              f"Status: **{check['nivel']}**",
              f"PL local: {check['pl_local']['pacote']} v{check['pl_local']['versao']} "
              f"({check['pl_local']['data']})",
              f"PL visto no portal: {check.get('pl_visto') or 'nao detectado'}",
              f"Fontes: {check.get('total_fontes')} monitoradas, "
              f"{check.get('fontes_ok')} OK, {check.get('fontes_falha')} com falha",
              ""]
    mud = check.get("mudancas_detectadas") or []
    if mud:
        linhas.append(tr("## Mudancas detectadas nesta rodada"))
        for m in mud:
            linhas.append(f"- **{m['source_id']}** ({m['kind']}, {m['detected_at']}): "
                          f"{m['resumo']}")
        linhas.append("")
    ultimas = check.get("ultimas_mudancas") or []
    if ultimas:
        linhas.append(tr("## Ultimas mudancas registradas (data/changes.json)"))
        for m in ultimas[-10:]:
            linhas.append(f"- {m['detected_at']} — **{m['source_id']}** "
                          f"({m['kind']}): {m['resumo']}")
        linhas.append("")
    linhas.append(tr("## Sinais"))
    for s in check.get("sinais", []):
        linhas.append(f"- {s}")
    linhas += ["",
               tr("## Como funciona"),
               "",
               "Cada fonte e baixada (GET publico), normalizada (espacos) e o "
               "SHA-256 do conteudo e comparado com `data/snapshots.json`. "
               "Mudanca de conteudo vira entrada em `data/changes.json` "
               "(ate 1000, com hash anterior/novo e data). Fonte que falha "
               "nao gera mudanca falsa e nao apaga o ultimo snapshot valido.",
               tr("Rode semanalmente:"),
               "",
               "    python3 scripts/local/monitorar.py",
               "",
               "ou, no MCP, a tool `check_updates` (live=true roda o monitor; "
               "live=false le o ultimo check gravado).",
               ""]
    return "\n".join(linhas)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=tr("Monitora fontes fiscais oficiais por hash SHA-256."))
    ap.add_argument("--online", action="store_true", default=True,
                    help=tr("Consulta as fontes agora (padrao)."))
    ap.add_argument("--offline", action="store_true",
                    help=tr("So le snapshots/changes, sem rede."))
    ap.add_argument("--fonte", default=None, help=tr("Monitorar so uma fonte (id)."))
    ap.add_argument("--json", action="store_true", help=tr("Imprime o check em JSON."))
    ap.add_argument("--timeout", type=int, default=20, help=tr("Timeout por fonte (s)."))
    ap.add_argument("--delay", type=float, default=1.0, help=tr("Pausa entre fontes (s)."))
    args = ap.parse_args(argv)
    check = rodar(online=not args.offline, fonte_id=args.fonte, timeout=args.timeout,
                  delay=args.delay)
    if args.json:
        print(json.dumps(check, ensure_ascii=False, indent=2))
    else:
        print(f"MONITOR: nivel={check.get('nivel')} "
              f"fontes={check.get('fontes_ok')}/{check.get('total_fontes')} OK "
              f"mudancas={len(check.get('mudancas_detectadas', []))} "
              f"baseline={len(check.get('mudancas_baseline', []))}")
        for s in check.get("sinais", []):
            print(f"  - {s}")
        print("OK: data/snapshots.json, data/changes.json, "
              "data/last_check.json, docs/UPDATES.md")
    return 0 if check.get("nivel") != "WARNING" else 0


if __name__ == "__main__":
    raise SystemExit(main())
