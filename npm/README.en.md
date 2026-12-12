# fiscal-nfe-nfse

MCP server and Skills with all official Brazilian Federal Revenue (Receita Federal) / SEFAZ endpoints to issue **NF-e (model 55), NFC-e (model 65) and NFS-e Nacional** — PL 010h v1.03, official XSD validation, NF-e events (cancellation, CC-e, voiding) and update monitoring.

> **This package IS a complete issuer of NF-e / NFC-e / National NFS-e.**
> The MCP orchestrates issuing and the local scripts in `scripts/local/`
> generate the XML, sign it with your A1 certificate and transmit it via
> SEFAZ/SEFIN. You issue through the [localhost issuer](https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/blob/main/docs/en/EMISSOR-LOCALHOST.md)
> at http://127.0.0.1:8765 or by dropping the entry in `vault/entrada/`.
> Real issuing requires your A1 digital certificate in `vault/`
> (guided by the `vault_setup.py` wizard), always in **homologation
> first** (tpAmb=2); production requires explicit confirmation.

> **Created by Leonardo Lima Borges — CAFF DIGITAL PLATFORM.**
>
> **Two ways to use it:** as an **issuer**, the package issues for you;
> as an **implementer**, you build your own issuer **in whatever
> language you want** (PHP, TypeScript, Go, Python, Java, C#...) and
> the MCP/Skill guide the implementation — Python is not required.

- **Repository:** https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse
- **Documentation (step-by-step):** https://caffdigitalplatform.github.io/fiscal-nfe-nfse/
- **License:** [MIT](https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/blob/main/LICENSE)

## Installation

Requires **Node.js 18+** and **Python 3.10+** (the MCP server is Python, stdlib only, no dependencies).

```bash
npm install -g fiscal-nfe-nfse
# or, without installing:
npx fiscal-nfe-nfse --check
```

Check the installation:

```bash
fiscal-nfe-nfse --help
fiscal-nfe-nfse --version   # 1.5.1
fiscal-nfe-nfse --check     # lists the MCP's 25 tools
fiscal-nfe-nfse --simulate  # wizard simulation, 19 steps, no real A1
```

## Usage with Claude Desktop / MCP

Add to the MCP configuration file (e.g.: Claude Desktop):

```json
{
  "mcpServers": {
    "fiscal-nfe-nfse": {
      "command": "fiscal-nfe-nfse",
      "args": []
    }
  }
}
```

The server uses **stdio** transport and the MCP **2025-11-25** protocol (version negotiation, resources and prompts). There are **25 tools**, including:

- `list_endpoints`, `resolve_endpoint`, `nfe_servicos`, `nfse_endpoints` — national catalog (394 NF-e/NFC-e URLs, 15 authorizers)
- `validar_xml_xsd` — validation against the official PL 010h v1.03 XSDs
- `evento_cancelar_nfe`, `evento_cce_nfe`, `evento_inutilizar_nfe` — NF-e events (homologation)
- `check_updates` — hash monitoring of the official sources
- `emitir_checklist` — entrepreneur's checklist, from zero to the first note

The complete Skill (how to use each tool, inline endpoints and PHP/TypeScript/Go examples) is in `skills/nfe-nfse-emissao/SKILL.md` inside the package and in the repository.

## Configuration (wizard)

After installing, run the configuration wizard to prepare the local `vault/` (private folder, **never** sent to the repository, where the A1 certificate and password live — only local scripts read the vault, the AI/MCP never read it):

```bash
python3 scripts/local/vault_setup.py
```

The complete step-by-step is in the [documentation](https://caffdigitalplatform.github.io/fiscal-nfe-nfse/).

## License

This project is licensed under the **MIT license** — see the [LICENSE](https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/blob/main/LICENSE) file. Copyright (c) 2026 CAFF DIGITAL (Leonardo Lima Borges). You may use, copy, modify and distribute it freely, as long as you keep the copyright notice and the license text.

## Support the project

This is a free and open-source project. If it helped you and you can contribute to improvements, our Pix key is: **leo@venhapix.com** — any amount is welcome and helps keep the project up to date. Contributing is entirely optional.
