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
"use strict";

const { spawn, spawnSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const VERSION = "1.4.0";
const PKG_ROOT = path.resolve(__dirname, "..");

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
    console.error(
      "fiscal-nfe-nfse: python3 não encontrado.\n" +
        "O servidor MCP é Python (stdlib, sem dependências). Instale o Python 3.10+ e tente novamente:\n" +
        "  https://www.python.org/downloads/\n" +
        "  (no Debian/Ubuntu: sudo apt install python3)"
    );
    process.exit(1);
  }
  return (r.stdout || r.stderr || "").trim();
}

function printHelp() {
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

Configuração MCP (ex.: Claude Desktop):
  {
    "mcpServers": {
      "fiscal-nfe-nfse": {
        "command": "fiscal-nfe-nfse",
        "args": []
      }
    }
  }

Homologação primeiro (tpAmb=2). Este pacote não transmite nota em produção.`);
}

function runCheck() {
  checkPython();
  const server = findServer();
  if (!server) {
    console.error("fiscal-nfe-nfse: mcp/server.py não encontrado no pacote instalado.");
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

  const child = spawn("python3", [server], { stdio: ["pipe", "pipe", "inherit"] });
  let out = "";
  child.stdout.on("data", (d) => { out += d.toString(); });
  child.on("error", (err) => {
    console.error(`fiscal-nfe-nfse: falha ao iniciar o MCP: ${err.message}`);
    process.exit(1);
  });
  child.on("close", (code) => {
    if (code !== 0) {
      console.error(`fiscal-nfe-nfse: o MCP saiu com código ${code}.`);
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
        console.error(`\nAtenção: esperava 25 tools, encontrei ${tools.length}.`);
        process.exit(1);
      }
      console.log("\nOK: 25 tools, MCP funcionando.");
    } catch (err) {
      console.error(`fiscal-nfe-nfse: resposta inválida do MCP: ${err.message}`);
      process.exit(1);
    }
  });
  child.stdin.end(input);
}

function runSimulate() {
  checkPython();
  const script = findScript(path.join("scripts", "local", "simular_wizard.py"));
  if (!script) {
    console.error("fiscal-nfe-nfse: scripts/local/simular_wizard.py não encontrado no pacote instalado.");
    process.exit(1);
  }
  const child = spawn("python3", [script, "--modo", "all"], { stdio: "inherit" });
  child.on("error", (err) => {
    console.error(`fiscal-nfe-nfse: falha ao rodar a simulação: ${err.message}`);
    process.exit(1);
  });
  child.on("close", (code) => process.exit(code || 0));
}

function runServer() {
  checkPython();
  const server = findServer();
  if (!server) {
    console.error("fiscal-nfe-nfse: mcp/server.py não encontrado no pacote instalado.");
    process.exit(1);
  }
  const child = spawn("python3", [server], { stdio: "inherit" });
  child.on("error", (err) => {
    console.error(`fiscal-nfe-nfse: falha ao iniciar o MCP: ${err.message}`);
    process.exit(1);
  });
  child.on("close", (code) => process.exit(code || 0));
}

const arg = process.argv[2];
if (arg === "--help" || arg === "-h") printHelp();
else if (arg === "--version" || arg === "-v") console.log(VERSION);
else if (arg === "--check") runCheck();
else if (arg === "--simulate") runSimulate();
else if (arg && arg.startsWith("-")) {
  console.error(`fiscal-nfe-nfse: opção desconhecida: ${arg}\nUse --help.`);
  process.exit(1);
} else runServer();
