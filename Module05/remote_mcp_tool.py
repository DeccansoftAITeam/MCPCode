import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# OpenAI connects to the MCP server itself - it must be a public Streamable HTTP URL
response = client.responses.create(
    model=MODEL,
    tools=[{
        "type": "mcp",
        "server_label": "math",
        "server_url": os.getenv("MCP_SERVER_URL", "https://your-server.example.com/mcp"),
        "require_approval": "never",
    }],
    input="What is 5 + 3?",
)
print(response.output_text)
