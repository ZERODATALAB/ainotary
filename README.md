# ainotary — AI Notary 0DATA

**Cryptographic audit logs for AI agents. Hash-only. Zéro contenu révélé.**

Prove what an AI actually did — which model, which context, when — **without ever revealing the prompt or the response**. The content is hashed locally; only SHA-256 fingerprints + metadata leave your machine. 0DATA never sees your data.

```
prompt + context + response
   → SHA-256 (prompt_hash, context_hash, response_hash)
   → canonical signed payload (version, level, chain, timestamp, operator, nonce…)
   → SHA-256(payload) = final_hash
   → secp256k1 signature (r‖s‖v)
   → on-chain anchoring (Hedera HCS)
   → chained audit journal (head anchored periodically)
```

## Install

```bash
pip install ainotary
```

## Usage (3 lines)

```python
from ainotary import Notary

n = Notary("https://api.0data.fr", operator="mon-agent", api_key="…")

p = n.notarize(prompt="…", response="…", model="llm-prive")
print(p["proof_id"], p["anchor_ref"])

n.verify(p["proof_id"])                       # intégrité + signature + ancrage
n.certificate_pdf(p["proof_id"], "cert.pdf")  # certificat PDF (ADN 0DATA)
```

## Principle — hash-only

The SDK hashes content **locally** (`sha256`). Only fingerprints + metadata (model, timestamp, operator) are sent. The server stores nothing in clear text.

- `notarize(prompt, response, model, context, classification)` — hash locally, then notarize.
- `notarize_hashes(...)` — if you already computed the hashes.
- `verify(proof_id)` — integrity + signature + on-chain anchor.
- `certificate_pdf(proof_id, path)` — downloadable certificate.

## Proof levels

| level | meaning |
|---|---|
| `simple` (default) | hash anchoring on Hedera HCS |
| `qualified` | eIDAS qualified timestamping (RFC 3161) — server rejects until the QTSP is wired |

## Why

- **AI Act art. 12** — journalisation des décisions IA, without exposing the content.
- **Agent accountability** — prove which model/context produced which decision.
- **Vendor-neutral** — you own the proof, it survives the editor.

## License

MIT · 0DATA — Zéro accès. Toute la preuve. · [0data.fr/boite-noire-ia.html](https://0data.fr/boite-noire-ia.html)
