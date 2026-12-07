import sys
import anyio

from mcp import Client, StdioServerParameters

async def main() -> None:
    # Launch the local MCP server over stdio (sys.executable = this Python).
    params = StdioServerParameters(command=sys.executable, args=["server.py"])

    # Client discovers the server and adds _meta to every request.
    async with Client(params) as client:

        result = await client.call_tool("add", {"a": 5, "b": 7})
        print("add(5, 7) =", result.content[0].text)

        greeting = await client.read_resource("greeting://Alice")
        print("greeting://Alice =", greeting.contents[0].text)

        bad = await client.call_tool("divide", {"a": 1, "b": 0})
        print("divide(1, 0) is_error =", bad.is_error, "-", bad.content[0].text)

if __name__ == "__main__":
    anyio.run(main)
