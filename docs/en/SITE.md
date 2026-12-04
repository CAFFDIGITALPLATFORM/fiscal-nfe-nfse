# Documentation site (GitHub Pages)

The site is a single static file, with no external dependencies and no
JavaScript: `site/index.html` (PT-BR, CAFF colors — cream, ink, orange
and teal). It presents the project, the complete step-by-step guide (download,
install MCP/Skill, wizard + vault + A1, homologation first, issuing,
events, XSD validation, monitoring), links to each document in the
repository, the donation section (Pix key **leo@venhapix.com**) and the
download link for the `main` ZIP.

## URLs

- Site: https://caffdigitalplatform.github.io/fiscal-nfe-nfse/
- Repository: https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse
- Download (main ZIP): https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/archive/refs/heads/main.zip

## How Pages is configured

Source: branch `main`, folder `/` (root), via the GitHub Pages API
(`POST /repos/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/pages` with
`source.branch=main`, `source.path=/`). The Pages API **only accepts**
`/` or `/docs` as a folder — `/site` was rejected with HTTP 422 — so
the real site stays in `site/index.html` and there is an `index.html` at the
root that redirects to `./site/` (the URL
https://caffdigitalplatform.github.io/fiscal-nfe-nfse/site/ also
serves the site directly). GitHub Pages can take
a few minutes to propagate after the first push — if the site still
does not respond, wait and check the status with:

```bash
gh api repos/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/pages --jq '{status, html_url}'
curl -sI https://caffdigitalplatform.github.io/fiscal-nfe-nfse/
```

## How to update

1. Edit `site/index.html` in the local package.
2. Publish to the repository (same process as publishing the package:
   clean tree, no real `vault/`, no `simulacao/staging/`, no `.pfx`).
3. Pages republishes automatically on every push to `main`. There is no
   need to touch the Pages configuration again.

## What the site does NOT do

- It does not execute anything: it is only static documentation, with no backend, no
  form and no data collection.
- It does not load the XML editor or the MCP — those remain local
  (`editor/editor.html`, `mcp/server.py`).
