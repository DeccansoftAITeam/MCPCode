"""Calls get_time several times through the public URL and prints which replica answered."""
import asyncio
import os

import httpx2

from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from util import RESOURCE_URL


async def show_auth_errors(response: httpx2.Response) -> None:
    """Print the server's 401/403 challenge so you can see which check failed."""
    if response.status_code in (401, 403):
        print(f"<- HTTP {response.status_code}  WWW-Authenticate: {response.headers.get('www-authenticate')}")


async def main():
    try:
        token = open("token.txt").read().strip()
    except FileNotFoundError:
        print("No token.txt - run: python util.py")
        return
    http = httpx2.AsyncClient(headers={"Authorization": f"Bearer {token}"},
                              event_hooks={"response": [show_auth_errors]})
    try:
        async with http, Client(streamable_http_client(RESOURCE_URL, http_client=http)) as client:
            for i in range(1, int(os.getenv("CALLS", "6")) + 1):
                r = await client.call_tool("get_time", {})
                print(f"call {i}: served_by={r.structured_content['served_by']}  caller={r.structured_content['caller']}")
    except Exception:
        print("Request refused by the server - see the challenge above.")


if __name__ == "__main__":
    asyncio.run(main())
