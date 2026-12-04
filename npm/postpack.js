// postpack.js — removes the directories/files that prepack.js copied into
// npm/ so the repo stays clean after `npm pack` / `npm publish`.
"use strict";

const fs = require("fs");
const path = require("path");

const NPM_DIR = __dirname;
const MARKER = path.join(NPM_DIR, ".npm-copied.json");

function main() {
  if (!fs.existsSync(MARKER)) return;
  let copied = [];
  try {
    copied = JSON.parse(fs.readFileSync(MARKER, "utf8"));
  } catch {
    copied = [];
  }
  // Remove in reverse order, longest paths first, so nested entries go first.
  const targets = [...new Set(copied.map((p) => p.split("/")[0]))]
    .filter((t) => t !== "LICENSE") // LICENSE is committed in npm/ too; keep it.
    .sort((a, b) => b.length - a.length);
  for (const t of targets) {
    const full = path.join(NPM_DIR, t);
    if (fs.existsSync(full)) {
      fs.rmSync(full, { recursive: true, force: true });
      console.log(`[postpack] removido: ${t}/`);
    }
  }
  // LICENSE is a committed file in npm/ too; prepack only overwrote it with
  // the identical root copy, so keep it.
  fs.rmSync(MARKER, { force: true });
}

main();
