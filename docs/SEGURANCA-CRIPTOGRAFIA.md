# Segurança: criptografia ponta a ponta na custódia do certificado

> **Criado por Leonardo Lima Borges — CAFF DIGITAL PLATFORM.**
> Regra obrigatória deste projeto, para os dois modos de uso (emissor e
> implementador). O MCP a impõe nas instruções do handshake, no resource
> `fiscal://seguranca-criptografia` e no checklist de pré-emissão.

## Por que isso importa

O certificado A1 (a chave privada) e a sua senha são a **identidade fiscal
da empresa**: quem tem o certificado emite, cancela e assina documentos em
nome dela, com validade jurídica.

Sistemas que guardam os certificados dos clientes **em claro** no servidor
(banco de dados, pasta de arquivos, `.env`) transformam uma invasão em
**roubo em massa**: o invasor leva os certificados de todos os clientes de
uma vez e passa a emitir em nome de todos eles. É o tipo de vazamento que
destrói o sistema e os clientes juntos.

A defesa é **criptografia ponta a ponta**: o servidor nunca consegue ler a
chave. Mesmo invadido, ele só entrega texto cifrado inútil sem o segredo do
cliente.

## A regra

1. **Preferência: a chave nunca sai do cliente.** É o desenho deste
   pacote: o certificado fica no `vault/` local do usuário, e a IA e o MCP
   nunca o leem — só os scripts locais, fora do contexto da IA.
2. **Se a chave for ficar no lado do servidor** (por exemplo, um SaaS que
   emite para muitas empresas), é **obrigatório** criptografia ponta a
   ponta:
   - **Criptografar no cliente**, com uma chave que **só o cliente
     conhece** — derivada da senha do usuário com KDF forte, ou selada
     para a chave pública do cliente.
   - O servidor guarda **somente o texto cifrado**. Nunca a chave privada
     em claro, nunca a senha do certificado em claro, nunca a chave de
     descriptografia.
   - **Descriptografar sempre no lado do cliente.** A chave em claro só
     existe na memória do cliente, pelo tempo necessário para assinar. O
     servidor nunca descriptografa e nunca assina com uma chave que ele
     consegue ler.
3. **Se o servidor precisa do documento assinado**, o cliente
   descriptografa e assina localmente e envia **só o XML assinado**. O
   servidor recebe o resultado, nunca a chave.

## Arquitetura de referência

```
Cliente (navegador/app)                     Servidor
───────────────────────                     ────────
certificado A1 + senha
        │
        ▼  cifra no cliente
chave = Argon2id(senha do usuário, salt único)
texto_cifrado = AES-256-GCM(chave, certificado, nonce único)
        │  envia só o texto cifrado
        └──────────────────────────────────▶  banco: texto_cifrado,
                                              salt, nonce, parâmetros
                                              (nada em claro)

Na emissão:
        ◀───────────────────────────────────  devolve o texto cifrado
descriptografa no cliente (senha do usuário)
assina o XML localmente
        │  envia só o XML assinado
        └───────────────────────────────────▶  transmite à SEFAZ/SEFIN
```

Variação assimétrica: o cliente gera um par de chaves, a chave pública
sela o certificado (sealed box) e a chave privada nunca sai do cliente.

## Algoritmos e bibliotecas

- **Cifra autenticada:** AES-256-GCM ou XChaCha20-Poly1305, com **nonce
  único por registro** e **salt único por usuário**.
- **Derivação de chave (KDF):** Argon2id (preferido), scrypt ou
  PBKDF2-HMAC-SHA256 com muitas iterações.
- **Bibliotecas:** libsodium (sealed box, secretstream) em PHP, Go,
  Python, Node e outras; WebCrypto no navegador; equivalentes na
  linguagem que o usuário escolher — a regra vale em qualquer linguagem.
- **Alternativa regulada:** HSM/KMS com política estrita de uso da chave.
  Mesmo assim, nunca banco de dados com certificado legível pelo
  servidor.

## O que nunca fazer

- ❌ Certificado ou senha **em claro** em banco de dados, arquivo ou
  `.env`.
- ❌ Cifrar com uma chave guardada **no próprio servidor** (variável de
  ambiente, arquivo de configuração, outro registro do banco): quem
  invade o servidor leva o cofre **e** a chave juntos. Isso não é
  criptografia ponta a ponta — é ofuscação.
- ❌ Confiar só no **TLS**: TLS protege o caminho entre cliente e
  servidor, não protege o servidor invadido nem o banco vazado.
- ❌ Registrar chave ou senha em **log**, ou manter a chave em claro em
  memória além do tempo da assinatura.
- ❌ Enviar a chave ou a senha para a IA/MCP: neste pacote, o `vault/` é
  local e nunca é lido pela IA.

## Checklist para quem implementa

- [ ] A chave pode ficar só no cliente? Se sim, ela nunca sobe.
- [ ] Se sobe, sobe **cifrada no cliente**, com chave que o servidor não
      conhece?
- [ ] O banco guarda só texto cifrado + salt + nonce + parâmetros?
- [ ] A descriptografia acontece **sempre no cliente**?
- [ ] O servidor assina alguma coisa com chave que ele consegue ler? Se
      sim, redesenhe: quem assina é o cliente.
- [ ] Logs, backups e dumps não contêm chave nem senha em claro?
- [ ] O usuário foi **ensinado** sobre o porquê: evitar o roubo do
      certificado dele se o sistema for invadido?

---

Projeto gratuito e open source (MIT). Contribua com melhorias — Pix:
**leo@venhapix.com**.
