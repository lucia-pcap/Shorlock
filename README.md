<p align="center">
  <img src="media/shorlock.svg" alt="Shorlock logo: a deerstalker hat drawn with waves, with a rust-coloured bow" width="240">
</p>

<h1 align="center">Shorlock</h1>

<p align="center">
  <strong>Find the cryptography a quantum computer would break, and what to replace first.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/status-in%20development-b4472c" alt="Status: in development">
</p>

<p align="center">
  <a href="#why">Why</a> ·
  <a href="#planned-features">Planned features</a> ·
  <a href="#how-it-will-work">How it will work</a> ·
  <a href="#see-it-for-yourself">See it for yourself</a> ·
  <a href="#what-counts-as-vulnerable">What counts as vulnerable</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#limitations">Limitations</a>
</p>

---

Shorlock is a Python command-line tool that will scan servers and JavaScript/TypeScript code for quantum-vulnerable cryptography. The name joins Shor's algorithm, which breaks RSA and elliptic curves, with Sherlock, the detective who finds things. The logo joins them too: a detective's hat drawn with waves, for the repeating pattern that Shor's algorithm looks for.


## Why

- **Recorded traffic is already at risk.** Someone can store encrypted traffic today and decrypt it once a large enough quantum computer exists. This is known as "harvest now, decrypt later".
- **There is a deadline.** [NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/final) deprecates RSA and elliptic-curve cryptography after 2030 and disallows it after 2035.
- **You can't replace what you haven't found.** A migration starts with knowing which algorithms are in use, and where.

## Planned features

None of these are implemented yet. The [roadmap](#roadmap) shows the order.

- **Network scanner:** connects to a TLS server and reports its key exchange and certificate signature separately, because each one is migrated on its own.
- **Code scanner:** finds calls to vulnerable algorithms in JavaScript and TypeScript.
- **Priorities:** puts key exchange before signatures, and data that must stay secret for longer before the rest.
- **Standard output:** a table to read, JSON, and a [CycloneDX CBOM](https://cyclonedx.org/capabilities/cbom/), which is an inventory of cryptography.
- **Migration lab:** the same server before and after migrating, with the cost measured.

## How it will work

<p align="center">
  <img src="media/how-it-will-work.svg" alt="Planned flow: a TLS server goes through the network scanner and JavaScript or TypeScript code through the code scanner; Shorlock then classifies each algorithm, sets priorities and reports a table, JSON or CBOM" width="850">
</p>

1. **Scan:** collect the algorithms that a server negotiates or that the code calls.
2. **Classify:** mark each one as vulnerable or not, following [this table](#what-counts-as-vulnerable).
3. **Prioritise:** put first what is most urgent to replace.
4. **Report:** print a table, or export JSON or a CBOM.

The first version should print something like this (mock-up, not real output):

```text
server.lab:443
  Protocol               TLSv1.3
  Key exchange           X25519         VULNERABLE  high priority
  Certificate signature  RSA-2048       VULNERABLE  medium priority
  Encryption             AES-256-GCM    OK
```

## See it for yourself

Until the scanner exists, OpenSSL can show the difference it will look for. You need version 3.5 or later, which you can check with `openssl version`.

Start a local test server. The first line moves to a temporary folder, so the test key stays out of your projects:

```bash
cd "$(mktemp -d)"
openssl req -x509 -newkey rsa:2048 -nodes -keyout key.pem -out cert.pem -days 30 -subj "/CN=localhost"
openssl s_server -accept 4433 -cert cert.pem -key key.pem -www
```

In another terminal, connect twice, first with the default settings and then with classical key exchange only:

```bash
openssl s_client -connect localhost:4433 </dev/null 2>/dev/null | grep -E "Negotiated|Temp Key"
openssl s_client -connect localhost:4433 -groups X25519 </dev/null 2>/dev/null | grep -E "Negotiated|Temp Key"
```

Each connection prints one line:

```text
Negotiated TLS1.3 group: X25519MLKEM768
Peer Temp Key: X25519, 253 bits
```

The first connection uses a hybrid key exchange that includes post-quantum ML-KEM. The second uses X25519 alone, which is vulnerable. The RSA-2048 certificate is vulnerable in both cases, because key exchange and signatures are migrated separately.

Press `Ctrl+C` in the first terminal to stop the server.

## What counts as vulnerable

| Algorithm | Used for | Against a quantum computer | Replacement |
|---|---|---|---|
| DH, ECDH, X25519 | Key exchange | Broken | ML-KEM ([FIPS 203](https://csrc.nist.gov/pubs/fips/203/final)) |
| RSA | Signatures, and key exchange in older TLS | Broken | ML-DSA ([FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)) or SLH-DSA ([FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)) for signatures, ML-KEM for key exchange |
| ECDSA, Ed25519 | Signatures | Broken | ML-DSA or SLH-DSA |
| AES-256 | Encrypting data | Holds | Not needed |
| SHA-256 | Hashing | Holds | Not needed |

## Roadmap

- [ ] Detect the key exchange of a TLS server
- [ ] Read the certificate's key type and size
- [ ] Priorities, table and JSON output (version 0.1)
- [ ] CycloneDX CBOM output
- [ ] Rules for JavaScript and TypeScript
- [ ] Accuracy measured on open source projects
- [ ] Migration lab with nginx

## Limitations

Shorlock will only detect what it knows how to look for. A clean report will not mean that a system is quantum-safe.

## Responsible use

Scan only systems that you own or have permission to test.

## Related projects

- [CBOMkit](https://github.com/cbomkit/cbomkit) generates CBOMs from source code, directories and container images.
- [KEMtrail](https://github.com/Nextron-Labs/KEMtrail) checks the post-quantum readiness of TLS and SSH services.
- [PQCensus](https://github.com/XiantingWu/PQCensus) inventories cryptography in software repositories.
- [testssl.sh](https://github.com/testssl/testssl.sh) checks the TLS configuration of a server.
