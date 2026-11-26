#!/usr/bin/env python3
"""AI Notary 0DATA — SDK Python (hash côté client, zéro dépendance externe).

Le contenu (prompt, réponse, contexte) est hashé LOCALEMENT. Seules des empreintes
SHA-256 + métadonnées (modèle, horodatage, opérateur) quittent votre machine.
0DATA ne voit jamais le contenu.

Usage (3 lignes) :
    from ainotary import Notary
    n = Notary("https://api.0data.fr")
    p = n.notarize(prompt="...", response="...", model="gpt-4o")
    print(p["proof_id"], p["anchor_ref"])
"""
import hashlib
import json
import urllib.request
import urllib.error

__all__ = ["Notary", "sha256"]


def sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


class Notary:
    """Client d'ancrage de preuves IA — hash-only."""

    def __init__(self, api_url="https://api.0data.fr", operator="client", api_key=None, timeout=60):
        self.api_url = api_url.rstrip("/")
        self.operator = operator
        self.api_key = api_key
        self.timeout = timeout

    # ── HTTP bas-niveau ──
    def _request(self, method, path, body=None, raw=False):
        data = json.dumps(body).encode() if body is not None else None
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["X-0DATA-Key"] = self.api_key
        req = urllib.request.Request(
            self.api_url + path, data=data, method=method,
            headers=headers,
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return r.read() if raw else json.loads(r.read())
        except urllib.error.HTTPError as e:
            if raw:
                return e.read()
            try:
                return json.loads(e.read())
            except Exception:
                return {"error": "HTTP %d" % e.code}
        except urllib.error.URLError as e:
            return {"error": "injoignable: %s" % e.reason}

    # ── API ──
    def health(self):
        return self._request("GET", "/health")

    def notarize(self, prompt, response, model, context="", classification="INTERNE",
                 nonce=None):
        """Notarise une interaction IA. Le contenu est hashé ici, jamais envoyé."""
        return self.notarize_hashes(
            prompt_hash=sha256(prompt),
            response_hash=sha256(response),
            context_hash=sha256(context or ""),
            model=model,
            classification=classification,
            nonce=nonce,
        )

    def notarize_hashes(self, prompt_hash, response_hash, context_hash, model,
                        model_hash=None, classification="INTERNE", nonce=None,
                        operator=None):
        """Notarise à partir d'empreintes déjà calculées (ou fournies par le client)."""
        body = {
            "prompt_hash": prompt_hash.lower(),
            "response_hash": response_hash.lower(),
            "context_hash": context_hash.lower(),
            "model": model,
            "model_hash": (model_hash or sha256(model)).lower(),
            "operator": operator or self.operator,
            "classification": classification,
        }
        if nonce:
            body["nonce"] = nonce
        return self._request("POST", "/v1/proofs/from-hashes", body)

    def verify(self, proof_id):
        return self._request("GET", "/v1/proofs/%s/verify" % proof_id)

    def certificate(self, proof_id):
        return self._request("GET", "/v1/proofs/%s/certificate" % proof_id)

    def certificate_pdf(self, proof_id, out_path):
        """Télécharge le certificat PDF et l'enregistre. Renvoie le chemin."""
        data = self._request("GET", "/v1/proofs/%s/certificate.pdf" % proof_id, raw=True)
        if isinstance(data, dict):  # erreur
            return data
        with open(out_path, "wb") as f:
            f.write(data)
        return out_path

    def audit(self, proof_id):
        return self._request("GET", "/v1/proofs/%s/audit" % proof_id)


if __name__ == "__main__":
    import sys
    api = sys.argv[1] if len(sys.argv) > 1 else "https://api.0data.fr"
    n = Notary(api, operator="demo-sdk")
    print("health:", n.health())
    p = n.notarize(prompt="Quelle est la procédure de conformité AI Act ?",
                   response="Voici la procédure…", model="gpt-4o",
                   classification="INTERNE")
    print("preuve:", p)
    if p.get("proof_id"):
        print("verify:", n.verify(p["proof_id"]))
        print("certificat:", n.certificate(p["proof_id"]))
