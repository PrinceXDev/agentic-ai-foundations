"""A small LangChain agent that can add, multiply and divide numbers."""

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_anthropic import ChatAnthropic

load_dotenv()


@tool
def add(a: float, b: float) -> float:
    """Add two numbers and return the sum."""
    return a + b


@tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers and return the product."""
    return a * b


@tool
def divide(a: float, b: float) -> float | str:
    """Divide a by b and return the quotient."""
    # Returning a message instead of raising lets the agent explain the problem to the user.
    if b == 0:
        return "Error: cannot divide by zero."
    return a / b


model = ChatAnthropic(model="claude-opus-5-5", max_tokens=16000)

agent = create_agent(
    model=model,
    tools=[add, multiply, divide],
    system_prompt=(
        "You are a calculator assistant. Use the add, multiply and divide tools "
        "for every arithmetic step instead of computing in your head. "
        "Give the final answer in one short sentence."
    ),
)


def ask(question: str) -> str:
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return result["messages"][-1].text


if __name__ == "__main__":
    print("Calculator agent ready. Type a question, or 'exit' to quit.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit", ""}:
            break
        print("Agent:", ask(question))
