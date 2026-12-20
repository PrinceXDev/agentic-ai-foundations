"""A manager agent (orchestrator) that delegates work to worker agents."""

from concurrent.futures import ThreadPoolExecutor, wait
from itertools import count

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_anthropic import ChatAnthropic

load_dotenv()

model = ChatAnthropic(model="claude-opus-5-5", max_tokens=16000)


# ---------- Worker: the same calculator agent from lesson 01 ----------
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
    if b == 0:
        return "Error: cannot divide by zero."
    return a / b


def run_worker(task: str) -> str:
    # A fresh agent per task keeps workers isolated: no shared chat history.
    worker = create_agent(
        model=model,
        tools=[add, multiply, divide],
        system_prompt="You solve one maths task with the tools. Reply in one short sentence.",
    )
    result = worker.invoke({"messages": [{"role": "user", "content": task}]})
    return result["messages"][-1].text


# ---------- Registry: what the orchestrator knows about its workers ----------
pool = ThreadPoolExecutor(max_workers=5)
workers: dict[str, dict] = {}  # id -> {"task": str, "future": Future}
_ids = count(1)


# ---------- Orchestrator tools ----------
@tool
def create_worker(task: str) -> str:
    """Start a worker agent on one self-contained task. Returns immediately with a worker id."""
    worker_id = f"worker-{next(_ids)}"
    workers[worker_id] = {"task": task, "future": pool.submit(run_worker, task)}
    return f"Started {worker_id}"


@tool
def list_workers() -> str:
    """Show every worker, its task and whether it is running or done."""
    if not workers:
        return "No workers yet."
    return "\n".join(
        f"{wid}: {w['task']} -> {'done' if w['future'].done() else 'running'}"
        for wid, w in workers.items()
    )


@tool
def wait_and_collect() -> str:
    """Wait for all workers to finish, then return every worker's result."""
    wait([w["future"] for w in workers.values()])
    return "\n".join(
        f"{wid}: {w['future'].result()}" for wid, w in workers.items()
    )


orchestrator = create_agent(
    model=model,
    tools=[create_worker, list_workers, wait_and_collect],
    system_prompt=(
        "You are an engineering manager. You never do the work yourself and never "
        "calculate anything. Split the user's request into independent tasks, start "
        "one worker per task with create_worker (all of them before waiting), then "
        "call wait_and_collect and combine the results into a short summary."
    ),
)


def ask(request: str) -> str:
    result = orchestrator.invoke({"messages": [{"role": "user", "content": request}]})
    return result["messages"][-1].text


if __name__ == "__main__":
    print("Orchestrator ready. Type a request, or 'exit' to quit.")
    while True:
        request = input("\nYou: ").strip()
        if request.lower() in {"exit", "quit", ""}:
            break
        print("Manager:", ask(request))
