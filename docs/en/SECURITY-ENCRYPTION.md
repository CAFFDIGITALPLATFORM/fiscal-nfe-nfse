# Security: end-to-end encryption for certificate custody

> **Created by Leonardo Lima Borges — CAFF DIGITAL PLATFORM.**
> A mandatory rule of this project, for both usage modes (issuer and
> implementer). The MCP enforces it in the handshake instructions, in the
> `fiscal://seguranca-criptografia` resource and in the pre-issuing
> checklist.

## Why this matters

The A1 certificate (the private key) and its password are the company's
**fiscal identity**: whoever holds the certificate issues, cancels and
signs documents in its name, with legal validity.

Systems that store clients' certificates **in clear** on the server
(database, file folder, `.env`) turn a breach into **mass theft**: the
attacker takes every client's certificate at once and starts issuing in
all of their names. It is the kind of leak that destroys the system and
its clients together.

The defense is **end-to-end encryption**: the server can never read the
key. Even breached, it only hands over ciphertext that is useless without
the client's secret.

## The rule

1. **Preferred: the key never leaves the client.** That is this package's
   design: the certificate stays in the user's local `vault/`, and the AI
   and the MCP never read it — only the local scripts, outside the AI's
   context.
2. **If the key will stay on the server side** (for example, a SaaS that
   issues for many companies), end-to-end encryption is **mandatory**:
   - **Encrypt on the client**, with a key **only the client knows** —
     derived from the user's password with a strong KDF, or sealed to the
     client's public key.
   - The server stores **only the ciphertext**. Never the private key in
     clear, never the certificate password in clear, never the decryption
     key.
   - **Decrypt always on the client side.** The clear key exists only in
     the client's memory, for as long as signing takes. The server never
     decrypts and never signs with a key it can read.
3. **If the server needs the signed document**, the client decrypts and
   signs locally and sends **only the signed XML**. The server receives
   the result, never the key.

## Reference architecture

```
Client (browser/app)                        Server
────────────────────                        ──────
A1 certificate + password
        │
        ▼  encrypt on the client
key = Argon2id(user password, unique salt)
ciphertext = AES-256-GCM(key, certificate, unique nonce)
        │  sends only the ciphertext
        └──────────────────────────────────▶  database: ciphertext,
                                              salt, nonce, parameters
                                              (nothing in clear)

When issuing:
        ◀───────────────────────────────────  returns the ciphertext
decrypt on the client (user password)
sign the XML locally
        │  sends only the signed XML
        └───────────────────────────────────▶  transmits to SEFAZ/SEFIN
```

Asymmetric variation: the client generates a key pair, the public key
seals the certificate (sealed box) and the private key never leaves the
client.

## Algorithms and libraries

- **Authenticated encryption:** AES-256-GCM or XChaCha20-Poly1305, with a
  **unique nonce per record** and a **unique salt per user**.
- **Key derivation (KDF):** Argon2id (preferred), scrypt or
  PBKDF2-HMAC-SHA256 with a high iteration count.
- **Libraries:** libsodium (sealed box, secretstream) in PHP, Go, Python,
  Node and others; WebCrypto in the browser; equivalents in whatever
  language the user chooses — the rule holds in every language.
- **Regulated alternative:** HSM/KMS with a strict key-use policy. Even
  then, never a database with a server-readable certificate.

## Never do

- ❌ Certificate or password **in clear** in a database, file or `.env`.
- ❌ Encrypt with a key kept **on the server itself** (environment
  variable, config file, another database record): whoever breaches the
  server takes the vault **and** the key together. That is not end-to-end
  encryption — it is obfuscation.
- ❌ Rely on **TLS** alone: TLS protects the path between client and
  server, not a breached server or a leaked database.
- ❌ Log keys or passwords, or keep the clear key in memory longer than
  signing takes.
- ❌ Send the key or password to the AI/MCP: in this package, `vault/` is
  local and is never read by the AI.

## Implementer checklist

- [ ] Can the key stay only on the client? If yes, it never goes up.
- [ ] If it goes up, does it go **encrypted on the client**, with a key
      the server does not know?
- [ ] Does the database store only ciphertext + salt + nonce +
      parameters?
- [ ] Does decryption happen **always on the client**?
- [ ] Does the server sign anything with a key it can read? If yes,
      redesign: the client signs.
- [ ] Do logs, backups and dumps contain no clear key or password?
- [ ] Was the user **taught** why: to prevent their certificate being
      stolen if the system is breached?

---

Free and open-source project (MIT). Contribute to improvements — Pix:
**leo@venhapix.com**.
