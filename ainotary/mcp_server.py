#!/usr/bin/env python3
"""AI Notary 0DATA — serveur MCP (hash-only).

Expose les outils de preuve pour agents IA (Claude, Cursor, Windsurf…).
Le contenu (prompt, réponse, contexte) est hashé LOCALEMENT par le SDK —
seules des empreintes SHA-256 quittent la machine. 0DATA ne voit jamais le contenu.

Usage (Claude Desktop / Cursor) :
    {"mcpServers": {"0data-proof": {
        "command": "uvx", "args": ["ainotary-mcp"],
        "env": {"ODATA_API_KEY": "…", "ODATA_OPERATOR": "mon-agent"}}}}
"""
import json
import os

from mcp.server.mcpserver import MCPServer
from ainotary import Notary

mcp = MCPServer(
    name="0data-proof",
    title="0DATA Proof & AI Notary",
    description="Zero-access cryptographic audit logs, Hedera HCS anchoring, and eIDAS qualified timestamping for AI agents.",
    version="0.1.0",
)


def _notary() -> Notary:
    api_url = os.environ.get("ODATA_API_URL", "https://api.0data.fr")
    operator = os.environ.get("ODATA_OPERATOR", "mcp-agent")
    api_key = os.environ.get("ODATA_API_KEY", "")
    return Notary(api_url, operator=operator, api_key=api_key)


@mcp.tool(description="Notarize an AI interaction. Prompt/response are hashed locally (never sent). Returns proof_id + anchor_ref.")
def notarize_interaction(prompt: str, response: str, model: str,
                         context: str = "", classification: str = "INTERNE") -> str:
    p = _notary().notarize(prompt=prompt, response=response, model=model,
                           context=context, classification=classification)
    return json.dumps(p, ensure_ascii=False)


@mcp.tool(description="Verify a proof: integrity + signature + on-chain anchoring status.")
def verify_proof(proof_id: str) -> str:
    return json.dumps(_notary().verify(proof_id), ensure_ascii=False)


@mcp.tool(description="Validate the continuous cryptographic integrity of an entire audit chain.")
def verify_audit_chain() -> str:
    return json.dumps(_notary()._request("GET", "/v1/audit/verify-chain"), ensure_ascii=False)


@mcp.tool(description="Generate a standalone, third-party verifiable certificate for a proof.")
def generate_certificate(proof_id: str) -> str:
    return json.dumps(_notary().certificate(proof_id), ensure_ascii=False)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
