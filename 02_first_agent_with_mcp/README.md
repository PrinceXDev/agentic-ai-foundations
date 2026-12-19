# 02 · First Agent with MCP

Course: **Oracle Agentic AI Foundations** - Model Context Protocol (MCP).

The same calculator agent as lesson 01, but `add`, `multiply` and `divide`
now live in an **MCP server** instead of local `@tool` functions.

## What I learned

- **MCP server** (`mcp_math_server.py`): exposes tools with `@mcp.tool` using
  FastMCP. Any MCP-aware AI app can use them.
- **MCP client** (`first_agent_with_mcp.py`): `MultiServerMCPClient` starts the
  server and loads its tools as LangChain tools.
- **Key takeaway**: the agent code barely changed. Only *where the tools live*
  changed - from the agent file to a shared server.

## Flow

```
Agent ──► MCP client ──stdio──► math server (add, multiply, divide)
```

## Run it

From the repository root. The agent starts the server itself:

```powershell
python 02_first_agent_with_mcp\first_agent_with_mcp.py
```

## Try asking

- `What is 42 plus 58?`
- `What is 15 multiplied by 8, then divided by 3?`
- `What is 100 divided by 0?`

## Note

`langchain-mcp-adapters` needs `mcp` 1.x, so `fastmcp` is kept on 3.x.
FastMCP 4 needs `mcp` 2.x and will not work with it yet.
