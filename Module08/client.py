import asyncio
import sys

from mcp import Client, StdioServerParameters

server = StdioServerParameters(command=sys.executable, args=["db_server.py"])


def show(result) -> None:
    """Print rows for a successful query, or the error message the model would see."""
    if result.is_error:
        print("Blocked:", result.content[0].text)
    elif result.structured_content and "rows" in result.structured_content:
        for row in result.structured_content["rows"]:
            print(row)
    else:
        print(result.structured_content)


async def main():
    async with Client(server) as client:
        print("\n=== Available Tools ===")
        for tool in (await client.list_tools()).tools:
            print(tool.name)

        print("\n=== 1. List Tables ===")
        show(await client.call_tool("list_tables", {}))

        print("\n=== 2. Describe a Table ===")
        show(await client.call_tool("describe_table", {"table": "products"}))

        print("\n=== 3. SELECT Query ===")
        show(await client.call_tool("query", {"sql": "SELECT name, price FROM products ORDER BY price DESC"}))

        print("\n=== 4. Parameterized Query ===")
        show(await client.call_tool("query", {
            "sql": "SELECT * FROM products WHERE category = ?",
            "params": ["hardware"],
        }))

        print("\n=== 5. Write Attempt (should be blocked) ===")
        show(await client.call_tool("query", {"sql": "INSERT INTO products(name) VALUES ('x')"}))

        print("\n=== 6. Stacked Query Injection (should be blocked) ===")
        show(await client.call_tool("query", {"sql": "SELECT 1; DROP TABLE products"}))

        print("\n=== 7. Table Name Injection (should be blocked) ===")
        show(await client.call_tool("describe_table", {"table": "products; DROP TABLE products"}))

        print("\n=== 8. Write hidden in a WITH (blocked by the read-only connection) ===")
        show(await client.call_tool("query", {
            "sql": "WITH x AS (SELECT 1) DELETE FROM products WHERE id IN (SELECT * FROM x)",
        }))


if __name__ == "__main__":
    asyncio.run(main())
