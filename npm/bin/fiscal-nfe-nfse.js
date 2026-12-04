#!/usr/bin/env node
// fiscal-nfe-nfse — CLI wrapper (zero dependencies).
//
// The MCP server itself is Python (stdlib only). This CLI only:
//   - checks that python3 exists,
//   - finds mcp/server.py inside the installed package,
//   - and hands stdio over to it (MCP stdio transport).
//
// Usage:
//   fiscal-nfe-nfse               start the MCP server (stdio)
//   fiscal-nfe-nfse --help        show help
//   fiscal-nfe-nfse --version     print the version (1.4.0)
//   fiscal-nfe-nfse --check       run tools/list and print the 25 tools
//   fiscal-nfe-nfse --simulate    run the end-to-end wizard simulation
//   fiscal-nfe-nfse --lang pt|en  message language (default: pt)
"use strict";

const { spawn, spawnSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const VERSION = "1.4.0";
const PKG_ROOT = path.resolve(__dirname, "..");
const LANGS = ["pt", "en"];

// User-facing strings, by language. Portuguese is the default.
const STRINGS = {
  pt: {
    pythonNotFound:
      "fiscal-nfe-nfse: python3 não encontrado.\n" +
      "O servidor MCP é Python (stdlib, sem dependências). Instale o Python 3.10+ e tente novamente:\n" +
      "  https://www.python.org/downloads/\n" +
      "  (no Debian/Ubuntu: sudo apt install python3)",
    serverNotFound:
      "fiscal-nfe-nfse: mcp/server.py não encontrado no pacote instalado.",
    scriptNotFound:
      "fiscal-nfe-nfse: scripts/local/simular_wizard.py não encontrado no pacote instalado.",
    startFailed: (m) => `fiscal-nfe-nfse: falha ao iniciar o MCP: ${m}`,
    mcpExited: (c) => `fiscal-nfe-nfse: o MCP saiu com código ${c}.`,
    invalidResponse: (m) =>
      `fiscal-nfe-nfse: resposta inválida do MCP: ${m}`,
    toolsMismatch: (n) =>
      `\nAtenção: esperava 25 tools, encontrei ${n}.`,
    checkOk: "\nOK: 25 tools, MCP funcionando.",
    simulateFailed: (m) =>
      `fiscal-nfe-nfse: falha ao rodar a simulação: ${m}`,
    unknownOption: (a) =>
      `fiscal-nfe-nfse: opção desconhecida: ${a}\nUse --help.`,
    invalidLang: (v) =>
      `fiscal-nfe-nfse: idioma inválido: ${v}. Valores válidos: pt, en.\nUse --lang pt ou --lang en.`,
    missingLangValue:
      "fiscal-nfe-nfse: --lang precisa de um valor (pt ou en).\nUse --lang pt ou --lang en.",
  },
  en: {
    pythonNotFound:
      "fiscal-nfe-nfse: python3 not found.\n" +
      "The MCP server is Python (stdlib, no dependencies). Install Python 3.10+ and try again:\n" +
      "  https://www.python.org/downloads/\n" +
      "  (on Debian/Ubuntu: sudo apt install python3)",
    serverNotFound:
      "fiscal-nfe-nfse: mcp/server.py not found in the installed package.",
    scriptNotFound:
      "fiscal-nfe-nfse: scripts/local/simular_wizard.py not found in the installed package.",
    startFailed: (m) => `fiscal-nfe-nfse: failed to start the MCP: ${m}`,
    mcpExited: (c) => `fiscal-nfe-nfse: the MCP exited with code ${c}.`,
    invalidResponse: (m) =>
      `fiscal-nfe-nfse: invalid response from the MCP: ${m}`,
    toolsMismatch: (n) =>
      `\nWarning: expected 25 tools, found ${n}.`,
    checkOk: "\nOK: 25 tools, MCP working.",
    simulateFailed: (m) =>
      `fiscal-nfe-nfse: failed to run the simulation: ${m}`,
    unknownOption: (a) =>
      `fiscal-nfe-nfse: unknown option: ${a}\nUse --help.`,
    invalidLang: (v) =>
      `fiscal-nfe-nfse: invalid language: ${v}. Valid values: pt, en.\nUse --lang pt or --lang en.`,
    missingLangValue:
      "fiscal-nfe-nfse: --lang needs a value (pt or en).\nUse --lang pt or --lang en.",
  },
};

// Parse --lang (both "--lang en" and "--lang=en"), default pt.
// Any other argument is passed through untouched to the original dispatch.
let lang = "pt";
const rest = [];
const argv = process.argv.slice(2);
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === "--lang") {
    if (i + 1 >= argv.length) {
      console.error(STRINGS[lang].missingLangValue);
      process.exit(1);
    }
    lang = argv[++i];
  } else if (a.startsWith("--lang=")) {
    lang = a.slice("--lang=".length);
  } else {
    rest.push(a);
  }
  if (!LANGS.includes(lang)) {
    // The requested language is invalid, so report it in the default (pt).
    console.error(STRINGS.pt.invalidLang(lang));
    process.exit(1);
  }
}
const T = STRINGS[lang];

// Environment passed to the Python programs this CLI spawns, so their
// output follows --lang too.
function spawnEnv() {
  return { ...process.env, FISCAL_LANG: lang };
}

function findServer() {
  // Installed via npm: <pkg>/mcp/server.py. Dev checkout: repo root has mcp/.
  const candidates = [
    path.join(PKG_ROOT, "mcp", "server.py"),
    path.join(PKG_ROOT, "..", "mcp", "server.py"),
  ];
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  return null;
}

function findScript(rel) {
  const candidates = [path.join(PKG_ROOT, rel), path.join(PKG_ROOT, "..", rel)];
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  return null;
}

function checkPython() {
  const r = spawnSync("python3", ["--version"], { encoding: "utf8" });
  if (r.error || r.status !== 0) {
    console.error(T.pythonNotFound);
    process.exit(1);
  }
  return (r.stdout || r.stderr || "").trim();
}

function printHelp() {
  if (lang === "en") {
    console.log(`fiscal-nfe-nfse ${VERSION} — MCP and Skills for NF-e, NFC-e and NFS-e Nacional
Free and open-source project (MIT license).
Repo: https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse
Docs: https://caffdigitalplatform.github.io/fiscal-nfe-nfse/
Pix (optional donation): leo@venhapix.com

Usage:
  fiscal-nfe-nfse               start the MCP server (stdio transport)
  fiscal-nfe-nfse --help        show this help
  fiscal-nfe-nfse --version     show the version
  fiscal-nfe-nfse --check       list the MCP tools (there should be 25)
  fiscal-nfe-nfse --simulate    run the wizard simulation (19 steps, no real A1)
  fiscal-nfe-nfse --lang pt|en  message language (default: pt)

MCP configuration (e.g.: Claude Desktop):
  {
    "mcpServers": {
      "fiscal-nfe-nfse": {
        "command": "fiscal-nfe-nfse",
        "args": []
      }
    }
  }

Homologation first (tpAmb=2). Production transmission requires the local terminal with --producao-confirmada.`);
    return;
  }
  console.log(`fiscal-nfe-nfse ${VERSION} — MCP e Skills para NF-e, NFC-e e NFS-e Nacional
Projeto gratuito e de código aberto (licença MIT).
Repo: https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse
Docs: https://caffdigitalplatform.github.io/fiscal-nfe-nfse/
Pix (doação opcional): leo@venhapix.com

Uso:
  fiscal-nfe-nfse               inicia o servidor MCP (transporte stdio)
  fiscal-nfe-nfse --help        mostra esta ajuda
  fiscal-nfe-nfse --version     mostra a versão
  fiscal-nfe-nfse --check       lista as tools do MCP (devem ser 25)
  fiscal-nfe-nfse --simulate    roda a simulação do wizard (19 passos, sem A1 real)
  fiscal-nfe-nfse --lang pt|en  idioma das mensagens (padrão: pt)

Configuração MCP (ex.: Claude Desktop):
  {
    "mcpServers": {
      "fiscal-nfe-nfse": {
        "command": "fiscal-nfe-nfse",
        "args": []
      }
    }
  }

Homologação primeiro (tpAmb=2). A transmissão em produção exige o terminal local com --producao-confirmada.`);
}

function runCheck() {
  checkPython();
  const server = findServer();
  if (!server) {
    console.error(T.serverNotFound);
    process.exit(1);
  }
  const input = [
    JSON.stringify({
      jsonrpc: "2.0",
      id: 1,
      method: "initialize",
      params: {
        protocolVersion: "2025-11-25",
        capabilities: {},
        clientInfo: { name: "fiscal-nfe-nfse-cli", version: VERSION },
      },
    }),
    JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }),
    JSON.stringify({ jsonrpc: "2.0", id: 2, method: "tools/list" }),
  ].join("\n") + "\n";

  const child = spawn("python3", [server], {
    stdio: ["pipe", "pipe", "inherit"],
    env: spawnEnv(),
  });
  let out = "";
  child.stdout.on("data", (d) => { out += d.toString(); });
  child.on("error", (err) => {
    console.error(T.startFailed(err.message));
    process.exit(1);
  });
  child.on("close", (code) => {
    if (code !== 0) {
      console.error(T.mcpExited(code));
      process.exit(code || 1);
    }
    try {
      const lines = out.split("\n").filter(Boolean).map((l) => JSON.parse(l));
      const toolsMsg = lines.find((m) => m.id === 2);
      const tools = toolsMsg && toolsMsg.result ? toolsMsg.result.tools : [];
      const serverMsg = lines.find((m) => m.id === 1);
      const ver = serverMsg && serverMsg.result ? serverMsg.result.serverInfo.version : "?";
      console.log(`fiscal-nfe-nfse MCP v${ver} — ${tools.length} tools:`);
      for (const t of tools) console.log(`  - ${t.name}`);
      if (tools.length !== 25) {
        console.error(T.toolsMismatch(tools.length));
        process.exit(1);
      }
      console.log(STRINGS[lang].checkOk);
    } catch (err) {
      console.error(T.invalidResponse(err.message));
      process.exit(1);
    }
  });
  child.stdin.end(input);
}

function runSimulate() {
  checkPython();
  const script = findScript(path.join("scripts", "local", "simular_wizard.py"));
  if (!script) {
    console.error(T.scriptNotFound);
    process.exit(1);
  }
  const child = spawn("python3", [script, "--modo", "all"], {
    stdio: "inherit",
    env: spawnEnv(),
  });
  child.on("error", (err) => {
    console.error(T.simulateFailed(err.message));
    process.exit(1);
  });
  child.on("close", (code) => process.exit(code || 0));
}

function runServer() {
  checkPython();
  const server = findServer();
  if (!server) {
    console.error(T.serverNotFound);
    process.exit(1);
  }
  const child = spawn("python3", [server], {
    stdio: "inherit",
    env: spawnEnv(),
  });
  child.on("error", (err) => {
    console.error(T.startFailed(err.message));
    process.exit(1);
  });
  child.on("close", (code) => process.exit(code || 0));
}

const arg = rest[0];
if (arg === "--help" || arg === "-h") printHelp();
else if (arg === "--version" || arg === "-v") console.log(VERSION);
else if (arg === "--check") runCheck();
else if (arg === "--simulate") runSimulate();
else if (arg && arg.startsWith("-")) {
  console.error(T.unknownOption(arg));
  process.exit(1);
} else runServer();
