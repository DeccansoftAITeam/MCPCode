"""Rungs 2-4 of the ladder: the TokenVerifier the MCP SDK calls for every request.

The SDK itself handles rung 1 (header present, "Bearer " format) and rung 4 (required scope).
Returning None here makes the SDK answer 401 + WWW-Authenticate: error="invalid_token".
"""
from mcp.server.auth.provider import AccessToken, TokenVerifier

from util import validate_token

USERS = {"User Userson", "Admin Adminson"}


class LabTokenVerifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        claims = validate_token(token)        # rung 2: signature + expiry + issuer + audience
        if claims is None:
            print("-> Invalid or expired token!")
            return None

        if claims.get("name") not in USERS:  # rung 3: known identity
            print("-> User does not exist!")
            return None

        print(f"-> Token OK for {claims['name']} (scopes: {claims.get('scope', '')})")
        return AccessToken(                   # the scopes the SDK checks in rung 4
            token=token,
            client_id=claims.get("client_id", "unknown"),
            scopes=claims.get("scope", "").split(),
            expires_at=claims["exp"],
            resource=claims["aud"],
            subject=claims["sub"],
            claims=claims,
        )
