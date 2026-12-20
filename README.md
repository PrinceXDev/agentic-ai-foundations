# Agentic AI Foundations

Hands-on code and notes from learning to build AI agents, starting with the
**Oracle Agentic AI Foundations** course. Each numbered folder is one lesson
that runs on its own.

## Lessons

| # | Lesson | Concepts | Status |
|---|--------|----------|--------|
| 01 | [First agent with LangChain](01_first_agent_langchain/) | Tools, `@tool`, `create_agent`, the agent loop | ✅ Done |
| 02 | [First agent with MCP](02_first_agent_with_mcp/) | MCP server, FastMCP, MCP client | ✅ Done |
| 03 | [Orchestrator and workers](03_orchestrator_and_workers/) | Manager agent, delegation, parallel workers | ✅ Done |
| 04 | [Workers and sandboxes](04_workers_and_sandboxes/) | Sandbox per worker, workers asking the manager | ✅ Done |
| 05 | _Next lesson_ | | ⏳ Planned |

## Repository layout

```
agentic-ai-foundations/
├── 01_first_agent_langchain/   # one folder per lesson, numbered in learning order
│   ├── README.md               # what the lesson covers + how to run it
│   └── calculator_agent.py
├── .env.example                # copy to .env and add your keys
├── .gitignore
├── requirements.txt            # shared dependencies for every lesson
└── README.md
```

**Adding a new lesson:** create the next numbered folder
(`02_<short_topic_name>`), add its code and a `README.md`, add any new
packages to `requirements.txt`, and add a row to the table above.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # then put your ANTHROPIC_API_KEY in .env
```

Run any lesson from the repository root, for example:

```powershell
python 01_first_agent_langchain\calculator_agent.py
```

## Tech stack

- Python 3.12
- [LangChain](https://python.langchain.com/) 1.x
- Claude (Anthropic) via `langchain-anthropic`
