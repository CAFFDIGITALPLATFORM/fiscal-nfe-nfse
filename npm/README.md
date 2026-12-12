# fiscal-nfe-nfse

Servidor MCP e Skills com todos os endpoints oficiais da Receita Federal / SEFAZ para emitir **NF-e (modelo 55), NFC-e (modelo 65) e NFS-e Nacional** — PL 010h v1.03, validação XSD oficial, eventos NF-e (cancelamento, CC-e, inutilização) e monitoramento de atualizações.

> **Este pacote É um emissor completo de NF-e / NFC-e / NFS-e Nacional.**
> O MCP orquestra a emissão e os scripts locais em `scripts/local/`
> geram o XML, assinam com o seu certificado A1 e transmitem via
> SEFAZ/SEFIN. Você emite pelo [emissor localhost](https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/blob/main/docs/EMISSOR-LOCALHOST.md)
> em http://127.0.0.1:8765 ou depositando a entrada em `vault/entrada/`.
> A emissão real exige o seu certificado digital A1 no `vault/`
> (guiado pelo wizard `vault_setup.py`), sempre em **homologação
> primeiro** (tpAmb=2); produção exige confirmação explícita.

> **Criado por Leonardo Lima Borges — CAFF DIGITAL PLATFORM.**
>
> **Dois modos de uso:** como **emissor**, o pacote emite por você; como
> **implementador**, você constrói o seu próprio emissor **na linguagem
> que quiser** (PHP, TypeScript, Go, Python, Java, C#...) e o MCP/Skill
> guiam a implementação — sem obrigar Python.

- **Repositório:** https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse
- **Documentação (passo a passo):** https://caffdigitalplatform.github.io/fiscal-nfe-nfse/
- **Licença:** [MIT](https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/blob/main/LICENSE)

## Instalação

Requer **Node.js 18+** e **Python 3.10+** (o servidor MCP é Python, só stdlib, sem dependências).

```bash
npm install -g fiscal-nfe-nfse
# ou, sem instalar:
npx fiscal-nfe-nfse --check
```

Verifique a instalação:

```bash
fiscal-nfe-nfse --help
fiscal-nfe-nfse --version   # 1.5.1
fiscal-nfe-nfse --check     # lista as 25 tools do MCP
fiscal-nfe-nfse --simulate  # simulação do wizard, 19 passos, sem A1 real
```

## Uso com Claude Desktop / MCP

Adicione ao arquivo de configuração do MCP (ex.: Claude Desktop):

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

O servidor usa transporte **stdio** e o protocolo MCP **2025-11-25** (negociação de versão, resources e prompts). São **25 tools**, incluindo:

- `list_endpoints`, `resolve_endpoint`, `nfe_servicos`, `nfse_endpoints` — catálogo nacional (394 URLs NF-e/NFC-e, 15 autorizadores)
- `validar_xml_xsd` — validação contra os XSDs oficiais do PL 010h v1.03
- `evento_cancelar_nfe`, `evento_cce_nfe`, `evento_inutilizar_nfe` — eventos NF-e (homologação)
- `check_updates` — monitoramento por hash das fontes oficiais
- `emitir_checklist` — checklist do empreendedor, do zero à primeira nota

A Skill completa (como usar cada tool, endpoints inline e exemplos PHP/TypeScript/Go) está em `skills/nfe-nfse-emissao/SKILL.md` dentro do pacote e no repositório.

## Configuração (wizard)

Depois de instalar, rode o wizard de configuração para preparar o `vault/` local (pasta privada, **nunca** enviada ao repositório, onde ficam o certificado A1 e a senha — só os scripts locais leem o vault, a IA/MCP nunca leem):

```bash
python3 scripts/local/vault_setup.py
```

O passo a passo completo está na [documentação](https://caffdigitalplatform.github.io/fiscal-nfe-nfse/).

## Licença

Este projeto é licenciado sob a **licença MIT** — veja o arquivo [LICENSE](https://github.com/CAFFDIGITALPLATFORM/fiscal-nfe-nfse/blob/main/LICENSE). Copyright (c) 2026 CAFF DIGITAL (Leonardo Lima Borges). Você pode usar, copiar, modificar e distribuir livremente, desde que mantenha o aviso de copyright e o texto da licença.

## Apoie o projeto

Este é um projeto gratuito e de código aberto. Se ele te ajudou e você puder contribuir com melhorias, nossa chave Pix é: **leo@venhapix.com** — qualquer valor é bem-vindo e ajuda a manter o projeto atualizado. Contribuir é totalmente opcional.
