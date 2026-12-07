import asyncio
import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from mcp import Client, StdioServerParameters
load_dotenv()                                    # reads OPENAI_API_KEY from .env
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")  # change the model in one place
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def to_openai_tools(mcp_tools):
    """Convert MCP tool definitions to OpenAI Responses API function tools."""
    return [
        {
            "type": "function",
            "name": tool.name,
            "description": tool.description or "",
            "parameters": tool.input_schema,   # MCP inputSchema is plain JSON Schema
            "strict": False,                   # SDK schemas are not strict-mode schemas
        }
        for tool in mcp_tools
    ]

async def main():
    params = StdioServerParameters(command=sys.executable, args=["math_server.py"])
    async with Client(params) as client:
        # 1. Fetch tools from the MCP server and convert them
        tools = to_openai_tools((await client.list_tools()).tools)

        # 2. Send the user message to OpenAI with the tools available
        messages = [
            {
                "role": "system",
                "content": """You are a helpful math assistant.
                                         Don't use your knowlege of math directly.
                                         Always rely on the available tools.
                                         Use the add, subtract, multiply and divide tools to answer math questions.
                                         """
            },
            {"role": "user", "content": "What is addition of 5 and 3 and subtraction of 5 and 2 and the multiplication of their result?"},
        ]
        previous_response_id = None
        while(True):
            response = openai_client.responses.create(
                    model=MODEL,
                    previous_response_id = previous_response_id if previous_response_id else None,  # include the previous response ID for context
                    input=messages,
                    tools=tools
                )
            if response.output_text:
                print("Final answer:", response.output_text)
                break
            previous_response_id = response.id
            messages = []
            for item in response.output:
                if item.type == "function_call":
                    args = json.loads(item.arguments)
                    print(f"LLM called '{item.name}' with args: {args}")
                    result = await client.call_tool(item.name, args)
                    messages.append({
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": result.content[0].text if result.content else "",
                    })

asyncio.run(main())
