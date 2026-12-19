"""The lesson 01 calculator agent, but its tools come from an MCP server."""

import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

client = MultiServerMCPClient(
    {
        "math": {
            "command": sys.executable,
            "args": [str(Path(__file__).parent / "mcp_math_server.py")],
            "transport": "stdio",
        }
    }
)

# The only change from lesson 01: tools are fetched from the MCP server
# instead of being defined locally with @tool.
tools = asyncio.run(client.get_tools())

model = ChatAnthropic(model="claude-opus-5-5", max_tokens=16000)

agent = create_agent(
    model=model,
    tools=tools,
    system_prompt=(
        "You are a calculator assistant. Use the add, multiply and divide tools "
        "for every arithmetic step instead of computing in your head. "
        "Give the final answer in one short sentence."
    ),
)


async def ask_async(question: str) -> str:
    result = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})
    return result["messages"][-1].text


def ask(question: str) -> str:
    return asyncio.run(ask_async(question))


if __name__ == "__main__":
    print("Tools from MCP server:", [t.name for t in tools])
    print("Calculator agent (MCP) ready. Type a question, or 'exit' to quit.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit", ""}:
            break
        print("Agent:", ask(question))
