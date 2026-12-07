"""Module 9's protected MCP server, made deployable: everything environment-specific comes from env vars."""
import os
import socket
from datetime import datetime
from urllib.parse import urlparse

from pydantic import BaseModel
from starlette.requests import Request
from starlette.responses import JSONResponse

from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.settings import AuthSettings
from mcp.server.transport_security import TransportSecuritySettings

from token_verifier import LabTokenVerifier
from util import ISSUER, PUBLIC_URL, RESOURCE_URL

HOST = os.getenv("HOST", "0.0.0.0")          # 0.0.0.0 = reachable from outside the container
PORT = int(os.getenv("PORT", "8000"))
INSTANCE = os.getenv("INSTANCE_NAME", socket.gethostname())   # shows WHICH replica answered

mcp = MCPServer(
    name="MCP Resource Server",
    instructions="Returns the server time to callers holding the Admin.Write scope.",
    token_verifier=LabTokenVerifier(),
    auth=AuthSettings(issuer_url=ISSUER, resource_server_url=RESOURCE_URL,
                      required_scopes=["Admin.Write"], validate_token_resource=True),
)


class TimeResult(BaseModel):
    current_time: str
    caller: str
    served_by: str


@mcp.tool()
async def get_time() -> TimeResult:
    """Return the server's current time, who asked, and which replica answered."""
    token = get_access_token()
    caller = token.claims["name"] if token and token.claims else "unknown"
    return TimeResult(current_time=datetime.now().isoformat(timespec="seconds"),
                      caller=caller, served_by=INSTANCE)


@mcp.custom_route("/health", methods=["GET"])      # no auth: load balancers and Docker call this
async def health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "instance": INSTANCE})


if __name__ == "__main__":
    # Only accept requests addressed to our public name (DNS-rebinding protection).
    public = urlparse(PUBLIC_URL)
    security = TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=[public.netloc, f"localhost:{PORT}", f"127.0.0.1:{PORT}"],
        allowed_origins=[PUBLIC_URL],
    )
    print(f"[{INSTANCE}] serving {RESOURCE_URL} (listening on {HOST}:{PORT})", flush=True)
    mcp.run(transport="streamable-http", host=HOST, port=PORT, transport_security=security)
