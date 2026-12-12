// prepack.js — syncs the publishable parts of the fiscal package into npm/
// before `npm pack` / `npm publish`, and postpack.js removes them after.
//
// The package.json lives in npm/ (so the repo root stays the source of
// truth), but npm can only pack files inside the package directory. This
// script copies mcp/, scripts/, data/, docs/, editor/, site/, the Skill and
// LICENSE from the repo root into npm/, so the published tarball is
// self-contained. It never touches vault/ (real secrets) or simulacao/
// (which holds a fake test .pfx) — those are excluded by design.
"use strict";

const fs = require("fs");
const path = require("path");

const NPM_DIR = __dirname;
const ROOT = path.resolve(NPM_DIR, "..");
const SKILL_SRC = path.resolve(
  process.env.HOME || "~",
  "workspace/custom-skills/nfe-nfse-emissao/SKILL.md"
);

const DIRS = ["mcp", "scripts", "data", "docs", "editor", "site"];
const COPIED_MARKER = ".npm-copied.json";

// Templates do vault (placeholders, sem segredos) — a simulação precisa
// deles (vault/entrada/*.json e vault/layouts/empresa-padrao.json). NUNCA
// copiar vault.yaml, notas/, saida/ ou .pfx/.p12.
const VAULT_TEMPLATES = [
  "README-VAULT.md",
  "vault.yaml.EXAMPLE",
  "layouts/empresa-padrao.json",
  "layouts/README-LAYOUTS.md",
  "entrada/exemplo-nfe-001.json",
  "entrada/exemplo-nfse-001.json",
  "entrada/exemplo-nfe-layout-001.json",
];

function copyDir(src, dest) {
  fs.mkdirSync(dest, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    const s = path.join(src, entry.name);
    const d = path.join(dest, entry.name);
    if (entry.name === "__pycache__" || entry.name.endsWith(".pyc")) continue;
    if (entry.name === "vault" || entry.name === "simulacao") continue;
    if (entry.isDirectory()) copyDir(s, d);
    else if (entry.isFile()) fs.copyFileSync(s, d);
  }
}

function main() {
  const copied = [];
  for (const dir of DIRS) {
    const src = path.join(ROOT, dir);
    if (!fs.existsSync(src)) {
      console.warn(`[prepack] aviso: ${dir}/ não encontrado, pulando`);
      continue;
    }
    copyDir(src, path.join(NPM_DIR, dir));
    copied.push(dir);
  }
  // Vault: só os templates com placeholders (a simulação usa
  // vault/entrada/*.json e vault/layouts/empresa-padrao.json).
  const vaultSrc = path.join(ROOT, "vault");
  for (const rel of VAULT_TEMPLATES) {
    const src = path.join(vaultSrc, rel);
    const dest = path.join(NPM_DIR, "vault", rel);
    if (!fs.existsSync(src)) {
      console.warn(`[prepack] aviso: vault/${rel} não encontrado, pulando`);
      continue;
    }
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.copyFileSync(src, dest);
    copied.push(`vault/${rel}`);
  }
  // Skill: prefer the canonical Skill file; fall back to skills/ in the repo.
  const skillDest = path.join(NPM_DIR, "skills", "nfe-nfse-emissao");
  if (fs.existsSync(SKILL_SRC)) {
    fs.mkdirSync(skillDest, { recursive: true });
    fs.copyFileSync(SKILL_SRC, path.join(skillDest, "SKILL.md"));
    copied.push("skills/nfe-nfse-emissao/SKILL.md");
  } else {
    const repoSkill = path.join(ROOT, "skills", "nfe-nfse-emissao", "SKILL.md");
    if (fs.existsSync(repoSkill)) {
      fs.mkdirSync(skillDest, { recursive: true });
      fs.copyFileSync(repoSkill, path.join(skillDest, "SKILL.md"));
      copied.push("skills/nfe-nfse-emissao/SKILL.md");
    } else {
      console.warn("[prepack] aviso: SKILL.md não encontrada, seguindo sem ela");
    }
  }
  // English Skill (bilingual package, v1.5.0): always from the repo.
  const repoSkillEn = path.join(ROOT, "skills", "nfe-nfse-emissao", "SKILL.en.md");
  if (fs.existsSync(repoSkillEn)) {
    fs.mkdirSync(skillDest, { recursive: true });
    fs.copyFileSync(repoSkillEn, path.join(skillDest, "SKILL.en.md"));
    copied.push("skills/nfe-nfse-emissao/SKILL.en.md");
  } else {
    console.warn("[prepack] aviso: SKILL.en.md não encontrada, seguindo sem ela");
  }
  // LICENSE (root of the repo is the source of truth).
  const lic = path.join(ROOT, "LICENSE");
  if (fs.existsSync(lic)) {
    fs.copyFileSync(lic, path.join(NPM_DIR, "LICENSE"));
    copied.push("LICENSE");
  }
  fs.writeFileSync(path.join(NPM_DIR, COPIED_MARKER), JSON.stringify(copied, null, 2));
  console.log(`[prepack] sincronizado para publicação: ${copied.join(", ")}`);
}

main();
