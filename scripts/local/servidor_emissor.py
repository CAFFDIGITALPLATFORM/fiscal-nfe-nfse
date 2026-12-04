#!/usr/bin/env python3
"""servidor_emissor.py — servidor localhost do emissor fiscal (LOCAL).

Serve o editor visual (editor/editor.html) e uma API minima para gerar
XML NF-e em homologacao a partir dos arquivos em vault/entrada/ e dos
layouts em vault/layouts/. Roda SOMENTE em 127.0.0.1 — nunca exponha
esta porta para fora da maquina.

Uso:
    python3 scripts/local/servidor_emissor.py [--porta 8765]
    # abrir http://127.0.0.1:8765  — parar com Ctrl+C

Variaveis de ambiente:
    FISCAL_PORTA   porta (padrao 8765; --porta tem prioridade)
    FISCAL_LANG    pt|en (padrao pt) — idioma das mensagens

Fronteira de segredos (igual aos demais scripts em scripts/local/):
este servidor roda LOCALMENTE, fora do contexto da IA, e PODE ler
vault/, mas NUNCA devolve, loga ou expoe senha, token CSC, conteudo
de .pfx/.p12, chave privada, CNPJ/CPF completo ou XML assinado — so
resumos mascarados (helpers de _vault_common.py). O log de acesso
registra metodo, rota e status — nunca corpos de requisicao.

DRY-RUN POR PADRAO — este servidor NUNCA transmite e NUNCA assina com
certificado real. O endpoint /api/gerar so gera XML DRAFT (sem
<Signature>) em vault/saida/ e o valida contra o XSD do PL 010h.
NAO existe flag de producao neste servidor. Transmissao real so pelos
scripts send_nfe.py / send_nfse.py no terminal, com vault completo e
FISCAL_ALLOW_TRANSMISSION=1. Homologacao (tpAmb=2) e o padrao.

Endpoints:
    GET  /                    editor visual (editor.html ou editor.en.html)
    GET  /editor.html         editor em portugues
    GET  /editor.en.html      editor em ingles
    GET  /api/status          status do servidor + vault mascarado
    GET  /api/layouts         nomes dos layouts em vault/layouts/
    GET  /api/layouts/<nome>  layout JSON (nome validado, sem traversal)
    GET  /api/entradas        nomes dos arquivos em vault/entrada/
    POST /api/upload          multipart (campo "arquivo") ou JSON
                              {"nome": "...", "conteudo": "..."} —
                              so .json/.xml, max 2 MB, salva em vault/entrada/
    POST /api/gerar           {"entrada": "...json", "layout": "...json"}
                              gera XML DRAFT em vault/saida/ + validacao XSD

Stdlib only — sem novas dependencias.
"""
import argparse
import json
import os
import subprocess
import sys
from email.parser import BytesParser
from email.policy import default as email_default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _i18n import LANG, tr  # noqa: E402
from _vault_common import (  # noqa: E402
    ENTRADA, ROOT, SAIDA, VAULT, load_entrada, load_vault_yaml,
    mask_chave, result_erro, result_ok, vault_status,
)
from _seguranca import safe_rel  # noqa: E402
from layout_formulator import (  # noqa: E402
    LAYOUTS, build_xml, load_layout, validate_entrada, validate_layout,
)

tr(__doc__)

PORTA_PADRAO = 8765
TAMANHO_MAXIMO_UPLOAD = 2 * 1024 * 1024  # 2 MB
EXTENSOES_UPLOAD = {".json", ".xml"}
AMBIENTE = "homologacao"  # sempre; este servidor nao tem modo producao

EDITOR_DIR = ROOT / "editor"


def _listar_nomes(diretorio, extensoes=None):
    """So nomes de arquivos (ordenados) — nunca conteudo."""
    if not diretorio.exists():
        return []
    nomes = []
    for item in sorted(diretorio.iterdir()):
        if not item.is_file():
            continue
        if extensoes and item.suffix.lower() not in extensoes:
            continue
        nomes.append(item.name)
    return nomes


def _validar_nome_upload(nome):
    """Nome de arquivo para vault/entrada/: basename .json/.xml, sem traversal."""
    if not nome or not isinstance(nome, str):
        raise ValueError(tr("nome de arquivo invalido"))
    nome = nome.strip()
    if ("/" in nome or "\\" in nome or ".." in nome or "\x00" in nome
            or nome != Path(nome).name):
        raise ValueError(tr("nome de arquivo invalido: use só o nome, sem pastas"))
    sufixo = Path(nome).suffix.lower()
    if sufixo not in EXTENSOES_UPLOAD:
        raise ValueError(tr("extensao nao aceita: use .json ou .xml"))
    # Defesa em profundidade: extensao permitida ja exclui .pfx/.p12/.yaml,
    # mas a rejeicao e explicita para nao depender so da allowlist.
    if sufixo in {".pfx", ".p12", ".yaml", ".yml"}:
        raise ValueError(tr("tipo de arquivo recusado"))
    caminho = safe_rel(f"entrada/{nome}", VAULT)
    if caminho.parent.resolve() != ENTRADA.resolve():
        raise ValueError(tr("nome de arquivo invalido"))
    return caminho


def _resumo_validacao_xsd(nome_xml):
    """Roda validate_xsd.py --json e devolve so um resumo seguro."""
    try:
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).resolve().parent / "validate_xsd.py"),
             "--xml", nome_xml, "--json"],
            capture_output=True, text=True, timeout=60)
        dados = json.loads((proc.stdout or "").strip() or "{}")
    except Exception:
        return {"status": "erro",
                "erro": tr("validate_xsd.py nao executou")}
    if not isinstance(dados, dict):
        return {"status": "erro",
                "erro": tr("validate_xsd.py devolveu saida inesperada")}
    erros = dados.get("erros") or []
    if isinstance(erros, list):
        erros = [{"linha": e.get("linha"), "mensagem": str(e.get("mensagem", ""))[:300]}
                 for e in erros[:10] if isinstance(e, dict)]
    else:
        erros = []
    return {
        "status": dados.get("status", "erro"),
        "valido": bool(dados.get("valido")) if "valido" in dados else None,
        "xsd_usado": dados.get("xsd_usado"),
        "modo": dados.get("modo"),
        "erros": erros,
        "quantidade_erros": len(erros),
    }


class EmissorHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    # --- utilidades -------------------------------------------------
    def log_message(self, fmt, *args):
        """Log de acesso sem corpos: metodo, rota e status apenas."""
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _json(self, codigo, obj):
        corpo = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _erro(self, codigo, motivo):
        self._json(codigo, result_erro(motivo))

    def _ler_corpo(self, limite=TAMANHO_MAXIMO_UPLOAD):
        tamanho = int(self.headers.get("Content-Length") or 0)
        if tamanho <= 0:
            return b""
        if tamanho > limite:
            raise ValueError(tr("corpo maior que o limite permitido"))
        return self.rfile.read(tamanho)

    def _json_corpo(self):
        dados = self._ler_corpo()
        if not dados:
            raise ValueError(tr("corpo JSON vazio"))
        try:
            obj = json.loads(dados.decode("utf-8"))
        except Exception:
            raise ValueError(tr("corpo nao e JSON valido"))
        if not isinstance(obj, dict):
            raise ValueError(tr("corpo JSON deve ser um objeto"))
        return obj

    # --- paginas ----------------------------------------------------
    def _servir_editor(self, nome):
        caminho = (EDITOR_DIR / nome).resolve()
        if caminho.parent != EDITOR_DIR.resolve() or not caminho.exists():
            self._erro(404, tr("pagina nao encontrada"))
            return
        dados = caminho.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    # --- GET --------------------------------------------------------
    def do_GET(self):
        rota = urlparse(self.path).path
        try:
            if rota == "/":
                nome = "editor.en.html" if LANG == "en" else "editor.html"
                self._servir_editor(nome)
            elif rota in ("/editor.html", "/editor.en.html"):
                self._servir_editor(rota.lstrip("/"))
            elif rota == "/api/status":
                self._json(200, result_ok(
                    servidor="fiscal-nfe-nfse localhost",
                    porta=self.server.server_port,
                    ambiente=AMBIENTE,
                    idioma=LANG,
                    dry_run=True,
                    transmite=False,
                    vault=vault_status(),
                    entradas=_listar_nomes(ENTRADA, {".json", ".xml"}),
                    saidas=_listar_nomes(SAIDA, {".xml"}),
                    layouts=_listar_nomes(LAYOUTS, {".json"}),
                ))
            elif rota == "/api/layouts":
                self._json(200, result_ok(layouts=_listar_nomes(LAYOUTS, {".json"})))
            elif rota.startswith("/api/layouts/"):
                nome = unquote(rota[len("/api/layouts/"):])
                try:
                    layout, _ = load_layout(nome)
                    validate_layout(layout)
                except FileNotFoundError:
                    self._erro(404, tr("layout nao encontrado"))
                    return
                except Exception:
                    self._erro(400, tr("layout invalido"))
                    return
                self._json(200, result_ok(layout=nome, conteudo=layout))
            elif rota == "/api/entradas":
                self._json(200, result_ok(
                    entradas=_listar_nomes(ENTRADA, {".json", ".xml"})))
            else:
                self._erro(404, tr("rota nao encontrada"))
        except Exception:
            self._erro(500, tr("erro interno do servidor"))

    # --- POST -------------------------------------------------------
    def do_POST(self):
        rota = urlparse(self.path).path
        try:
            if rota == "/api/upload":
                self._upload()
            elif rota == "/api/gerar":
                self._gerar()
            else:
                self._erro(404, tr("rota nao encontrada"))
        except ValueError as exc:
            self._erro(400, str(exc))
        except Exception:
            self._erro(500, tr("erro interno do servidor"))

    def _upload(self):
        tipo = (self.headers.get("Content-Type") or "").lower()
        nome = None
        conteudo = None
        if tipo.startswith("multipart/form-data"):
            corpo = self._ler_corpo()
            # Parser stdlib de multipart via email.parser.
            cabecalho = f"Content-Type: {self.headers.get('Content-Type')}\r\nMIME-Version: 1.0\r\n\r\n".encode()
            msg = BytesParser(policy=email_default).parsebytes(cabecalho + corpo)
            for parte in msg.iter_attachments():
                if parte.get_param("name", header="content-disposition") != "arquivo":
                    continue
                nome = parte.get_filename()
                conteudo = parte.get_payload(decode=True)
                break
            if nome is None or conteudo is None:
                raise ValueError(tr("envie o arquivo no campo \"arquivo\""))
        elif tipo.startswith("application/json"):
            dados = self._json_corpo()
            nome = dados.get("nome")
            conteudo = dados.get("conteudo")
            if not isinstance(nome, str) or not isinstance(conteudo, str):
                raise ValueError(tr("JSON deve ter \"nome\" e \"conteudo\" como texto"))
            conteudo = conteudo.encode("utf-8")
        else:
            raise ValueError(tr("Content-Type deve ser multipart/form-data ou application/json"))
        if len(conteudo) > TAMANHO_MAXIMO_UPLOAD:
            raise ValueError(tr("arquivo maior que 2 MB"))
        caminho = _validar_nome_upload(nome)
        ENTRADA.mkdir(parents=True, exist_ok=True)
        caminho.write_bytes(conteudo)
        self._json(200, result_ok(
            arquivo=caminho.name,
            tamanho_bytes=len(conteudo),
            destino="vault/entrada/",
            aviso=tr("Arquivo recebido em homologacao. Nada foi transmitido."),
        ))

    def _gerar(self):
        dados = self._json_corpo()
        nome_entrada = dados.get("entrada")
        nome_layout = dados.get("layout") or "empresa-padrao.json"
        if not isinstance(nome_entrada, str) or not nome_entrada:
            raise ValueError(tr("\"entrada\" e obrigatorio: nome do JSON em vault/entrada/"))
        if not isinstance(nome_layout, str) or not nome_layout:
            raise ValueError(tr("\"layout\" invalido"))
        try:
            entrada, _ = load_entrada(nome_entrada)
            validate_entrada(entrada)
        except FileNotFoundError:
            self._erro(404, tr("arquivo_entrada nao encontrado em vault/entrada/"))
            return
        except Exception as exc:
            self._erro(400, str(exc))
            return
        try:
            layout, _ = load_layout(nome_layout)
            validate_layout(layout)
        except FileNotFoundError:
            self._erro(404, tr("layout nao encontrado"))
            return
        except Exception as exc:
            self._erro(400, str(exc))
            return
        cfg = load_vault_yaml()
        try:
            xml_texto, chave, resumo, total = build_xml(layout, entrada, cfg)
        except Exception as exc:
            self._erro(400, str(exc))
            return
        numero = int(entrada.get("numero", 1))
        nome_saida = f"{numero}-layout.xml"
        if "/" in nome_saida or ".." in nome_saida:
            self._erro(400, tr("nome de saida invalido"))
            return
        SAIDA.mkdir(parents=True, exist_ok=True)
        (SAIDA / nome_saida).write_text(
            tr("<!-- DRAFT — XML NAO ASSINADO. Assine com xmlsec1/sped-nfe/NFeWizard antes de transmitir. -->\n")
            + xml_texto, encoding="utf-8")
        validacao = _resumo_validacao_xsd(nome_saida)
        self._json(200, result_ok(
            modo="DRAFT",
            dry_run=True,
            transmitido=False,
            assinado=False,
            entrada=nome_entrada,
            layout=nome_layout,
            arquivo=nome_saida,
            chave_mascarada=mask_chave(chave),
            valor_total=total,
            resumo=resumo,
            validacao_xsd=validacao,
            aviso=tr("XML NAO ASSINADO (DRAFT). Valide contra o XSD do PL_010h e assine antes de transmitir. Este servidor nunca transmite."),
        ))

    # Metodos nao usados devolvem JSON, nao a pagina de erro padrao.
    def do_PUT(self):
        self._erro(405, tr("metodo nao permitido"))

    def do_DELETE(self):
        self._erro(405, tr("metodo nao permitido"))

    def do_PATCH(self):
        self._erro(405, tr("metodo nao permitido"))


def main():
    ap = argparse.ArgumentParser(
        description=tr("Servidor localhost do emissor fiscal (homologacao, dry-run)."))
    ap.add_argument("--porta", type=int, default=None,
                    help=tr("Porta local (padrao 8765; FISCAL_PORTA tambem vale)"))
    args = ap.parse_args()
    porta = args.porta or int(os.environ.get("FISCAL_PORTA", PORTA_PADRAO))
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), EmissorHandler)
    print(tr("Servidor emissor local em http://127.0.0.1:") + str(porta)
          + "  [" + tr("homologacao, dry-run — nunca transmite") + "]", flush=True)
    print(tr("Idioma: ") + LANG + "  |  " + tr("Parar com Ctrl+C"), flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\n" + tr("Servidor encerrado."), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
