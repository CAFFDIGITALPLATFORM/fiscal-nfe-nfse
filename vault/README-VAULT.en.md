# Vault — secrets folder (LOCAL only, user only)

> **The AI and the MCP NEVER read this folder.** No file daqui vai para
> o chat, para log, para o MCP ou para o Git. Only os scripts em
> `scripts/local/` — running on your machine, outside the AI context —
> leem o vault.

## What to put here — manually, outside chat

1. `certificado.pfx` — your A1 digital certificate (e-CNPJ), a `.pfx` file. Copy the file here via the file manager / terminal. **Never** paste its content in chat, nor its password in chat.
2. `vault.yaml` — copy `vault.yaml.EXAMPLE` to `vault.yaml` and fill it in **in the local text editor**. The certificate password and CSC token stay only in that file, in this folder.
3. `entrada/*.json` — one JSON per note to issue (product, value, CFOP, description). No password, no certificate, no token. Example in `entrada/exemplo-nfe-001.json` (fictitious `999...` values).
4. `saida/` — the local scripts write the redacted results here (status, masked key, protocol). This is the folder `gestor.py` reads.
5. `notas/` — keep the authorized XMLs here, if you wish. Only the local scripts read them.

## What NEVER to do

- Do not paste a password, `.pfx`, CSC token, full CNPJ/CPF or signed XML in chat, in the MCP or in any AI tool.
- Do not commit this folder (`.gitignore` ignores everything except this README and `vault.yaml.EXAMPLE`).
- Do not share the folder by email, Drive or message.

## Permissions

The folder must stay `700` (only the owner reads/writes). Check with:

```bash
python3 scripts/local/vault_setup.py --dry-run
ls -ld vault/
```

## If the vault is empty

Everything works in `--dry-run` mode and returns the honest error `incomplete vault` — without transmitting any note, without leaking anything.
