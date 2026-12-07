import anyio

from mcp import Client

async def main() -> None:
    # Default streamable-http endpoint is /mcp on port 8000.
    async with Client("http://localhost:8000/mcp") as client:
        result = await client.call_tool("add", {"a": 5, "b": 7})
        print("add(5, 7) =", result.content[0].text)

        greeting = await client.read_resource("greeting://Alice")
        print("greeting://Alice =", greeting.contents[0].text)

if __name__ == "__main__":
    anyio.run(main)
