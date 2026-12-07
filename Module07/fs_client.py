import asyncio
import sys

from mcp import Client, MCPError, StdioServerParameters

server = StdioServerParameters(command=sys.executable, args=["fs_server.py"])


async def main():
    async with Client(server) as client:
        # Discover what the server offers
        templates = await client.list_resource_templates()
        print("Templates:", [t.uri_template for t in templates.resource_templates])

        # Resource access - inside the sandbox, should succeed
        readme = await client.read_resource("docs://readme.txt")
        print("Resource:", readme.contents[0].text)

        # Tool access - inside the sandbox, should succeed
        listing = await client.call_tool("list_documents", {})
        print("List:", listing.structured_content)
        listing = await client.call_tool("list_documents", {"subdir": "notes"})
        print("List notes:", listing.structured_content["documents"])
        content = await client.call_tool("read_file", {"filepath": "notes/todo.txt"})
        print("Read:", content.content[0].text)

        # Path containment - attempts to escape the sandbox, should fail
        for args in ({"filepath": "../not-in-documents/todo.txt"}, {"filepath": "/etc/passwd"}):
            result = await client.call_tool("read_file", args)
            print("Blocked:", result.is_error, "-", result.content[0].text)
        result = await client.call_tool("list_documents", {"subdir": "not-in-documents"})
        print("Blocked:", result.is_error, "-", result.content[0].text)

        # A missing resource is a protocol error (-32602), not a tool result
        try:
            await client.read_resource("docs://missing.txt")
        except MCPError as exc:
            print("Missing resource:", exc.error.code, exc.error.message)


asyncio.run(main())
