# Vault — pasta de segredos (SÓ local, SÓ o usuário)

> **A IA e o MCP NUNCA leem esta pasta.** Nenhum arquivo daqui vai para
> o chat, para log, para o MCP ou para o Git. Só os scripts em
> `scripts/local/` — rodando na sua máquina, fora do contexto da IA —
> leem o vault.

## O que colocar aqui — manualmente, fora do chat

1. `certificado.pfx` — seu certificado digital A1 (e-CNPJ), arquivo `.pfx`.
   Copie o arquivo para cá pelo gerenciador de arquivos / terminal.
   **Nunca** cole o conteúdo dele no chat, nem a senha dele no chat.
2. `vault.yaml` — copie `vault.yaml.EXAMPLE` para `vault.yaml` e preencha
   **no editor de texto local**. A senha do certificado e o token CSC
   ficam só nesse arquivo, nesta pasta.
3. `entrada/*.json` — um JSON por nota a emitir (produto, valor, CFOP,
   descrição). Sem senha, sem certificado, sem token. Exemplo em
   `entrada/exemplo-nfe-001.json` (valores fictícios `999...`).
4. `saida/` — os scripts locais gravam aqui os resultados redigidos
   (status, chave mascarada, protocolo). É a pasta que `gestor.py` lê.
5. `notas/` — guarde aqui os XMLs autorizados, se quiser. Só os scripts
   locais leem.

## O que NUNCA fazer

- Não colar senha, `.pfx`, token CSC, CNPJ/CPF completo ou XML assinado
  no chat, no MCP ou em qualquer ferramenta de IA.
- Não commitar esta pasta (` .gitignore` ignora tudo, exceto este README
  e o `vault.yaml.EXAMPLE`).
- Não compartilhar a pasta por e-mail, Drive ou mensagem.

## Permissão

A pasta deve ficar `700` (só o dono lê/escreve). Confira com:

```bash
python3 scripts/local/vault_setup.py --dry-run
ls -ld vault/
```

## Se o vault estiver vazio

Tudo funciona em modo `--dry-run` e devolve o erro honesto
`vault incompleto` — sem transmitir nota nenhuma, sem vazar nada.
