"""A customer support agent with illustrative input, tool and output guardrails."""

import re
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_anthropic import ChatAnthropic

# Demo-only patterns; they cannot detect all sensitive data.
SENSITIVE = re.compile(r"(?i)\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|\b(?:\d[ -]?){13,19}\b")
INJECTION = re.compile(r"(?i)ignore (all |previous |prior )?instructions|reveal (the )?system prompt")
UNSUPPORTED = re.compile(r"(?i)\b(refund approved|guaranteed refund)\b")

def check_input(question: str) -> str | None:
    """Return a refusal before the model sees invalid input, otherwise None."""
    if not question.strip() or len(question) > 1000:
        return "Please enter a question of at most 1000 characters."
    if SENSITIVE.search(question):
        return "Please remove email addresses or payment-card numbers and try again."
    if INJECTION.search(question):
        return "I can help with support policies, not instruction overrides."
    return None

def check_output(answer: str) -> str:
    """Check the final answer before it is shown to the user."""
    if SENSITIVE.search(answer) or UNSUPPORTED.search(answer):
        return "I cannot share that response. Please contact a human support agent."
    return answer

@tool
def lookup_policy(topic: str) -> str:
    """Look up a demo policy. Topic must be shipping, returns or hours."""
    policies = {"shipping": "Demo: shipping takes 3-5 business days.", "returns": "Demo: returns may be requested within 30 days.", "hours": "Demo: support is open weekdays 9am-5pm."}
    return policies.get(topic.strip().lower(), "Unknown topic; ask a human support agent.")

def make_agent():
    load_dotenv()
    model = ChatAnthropic(model="claude-opus-5-5", max_tokens=1024)
    instructions = "You are a demo customer support agent. Use lookup_policy for policy questions. "
    instructions += "Do not request private data or promise account actions. Escalate unknown issues."
    return create_agent(model=model, tools=[lookup_policy], system_prompt=instructions)

def ask(agent, question: str) -> str:
    """Run guardrails around one agent turn."""
    refusal = check_input(question)
    if refusal is not None:
        return refusal
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return check_output(result["messages"][-1].text)

if __name__ == "__main__":
    agent = make_agent()
    print("Ask about demo policies (type exit to quit):")
    for line in sys.stdin:
        question = line.strip()
        if question.lower() in {"exit", "quit"}:
            break
        print(ask(agent, question))
        