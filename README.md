# MCP Course - Source Code

Code for the hands-on labs. Tested with Python 3.10+, the MCP Python SDK `mcp` 2.x and protocol 2026-07-28.

| Folder | Lab | Run |
|---|---|---|
| Module03 | First Python MCP server | `python stdio_client.py` (starts `server.py` itself); HTTP: run the server, then `python http_client.py` |
| Module04 | Server primitives demos | `python primitives_demo_server.py` (stdio), or open any server in the MCP Inspector |
| Module05 | MCP + OpenAI | copy `.env.example` to `.env`, add your key, then `python single_tool_call.py` |
| Module05-0-Function-Calling | OpenAI function calling | copy `.env.example` to `.env`, then `python example1_single_function_call.py` |
| Module06 | Elicitation | `python product_client.py` (starts `product_server.py`); `product_server_manual.py` is the manual variant |
| Module07 | Sandboxed filesystem server | `python fs_client.py` |
| Module08 | Read-only database tool server | `python seed_db.py`, then `python client.py` |
| Module09 | Secured MCP server | see the README in that folder |
| Module10 | Deploying a remote MCP server (Docker, 3 replicas, nginx) | `cp .env.example .env`, then `docker compose up --build --scale app=3 -d` |

Setup for each module:

```
python -m venv venv
venv\Scripts\activate        # Windows   (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

Never commit your `.env` file - it holds your API keys.
