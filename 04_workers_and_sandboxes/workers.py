"""Orchestrator + workers where each worker has its own sandbox and can ask the manager questions."""

import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import count
from pathlib import Path
from queue import Empty, Queue

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_anthropic import ChatAnthropic

load_dotenv()

model = ChatAnthropic(model="claude-opus-5-5", max_tokens=16000)
pool = ThreadPoolExecutor(max_workers=5)
workers: dict[str, dict] = {}  # id -> task, future, sandbox, question, answers
lock = threading.Lock()
_ids = count(1)


# ---------- Worker side: tools limited to its own sandbox folder ----------
def make_worker_tools(worker_id: str, sandbox: Path):
    def safe(path: str) -> Path:
        # Resolve first so "../" tricks can't escape the sandbox.
        target = (sandbox / path).resolve()
        if not target.is_relative_to(sandbox.resolve()):
            raise ValueError("Path is outside your sandbox.")
        return target

    @tool
    def write_file(path: str, content: str) -> str:
        """Write a text file inside your sandbox."""
        target = safe(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"Wrote {path}"

    @tool
    def read_file(path: str) -> str:
        """Read a text file from your sandbox."""
        return safe(path).read_text(encoding="utf-8")

    @tool
    def ask_manager(question: str) -> str:
        """Ask the manager when a decision is unclear. Blocks until the manager answers."""
        workers[worker_id]["question"] = question
        try:
            return workers[worker_id]["answers"].get(timeout=120)
        except Empty:
            return "No reply. Use your best judgment and say what you assumed."
        finally:
            workers[worker_id]["question"] = None

    return [write_file, read_file, ask_manager]


def run_worker(worker_id: str, task: str, sandbox: Path) -> str:
    worker = create_agent(
        model=model,
        tools=make_worker_tools(worker_id, sandbox),
        system_prompt=(
            "You are a worker. Complete your task by writing files in your sandbox. "
            "If the task leaves a real choice open (names, format, scope), call "
            "ask_manager instead of guessing. Finish with one short sentence."
        ),
    )
    result = worker.invoke({"messages": [{"role": "user", "content": task}]})
    return result["messages"][-1].text


# ---------- Orchestrator side ----------
@tool
def create_worker(task: str) -> str:
    """Start a worker on one self-contained task in its own sandbox. Returns its id."""
    with lock:
        worker_id = f"worker-{next(_ids)}"
        sandbox = Path(tempfile.mkdtemp(prefix=f"{worker_id}-"))
        workers[worker_id] = {
            "task": task,
            "sandbox": sandbox,
            "question": None,
            "answers": Queue(),
            "future": pool.submit(run_worker, worker_id, task, sandbox),
        }
    return f"Started {worker_id} (sandbox: {sandbox})"


@tool
def wait_for_update(timeout_seconds: int = 60) -> str:
    """Wait until a worker asks a question or all workers finish. Returns what happened."""
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        questions = [
            f"{wid} asks: {w['question']}" for wid, w in workers.items() if w["question"]
        ]
        if questions:
            return "\n".join(questions)
        if all(w["future"].done() for w in workers.values()):
            return "All workers finished. Call collect_results."
        time.sleep(0.5)
    return "Timed out; workers are still running."


@tool
def reply_to_worker(worker_id: str, answer: str) -> str:
    """Answer a worker's question so it can continue."""
    # Clear here too, so the manager never sees an already-answered question again.
    workers[worker_id]["question"] = None
    workers[worker_id]["answers"].put(answer)
    return f"Sent answer to {worker_id}"


@tool
def collect_results() -> str:
    """Return each worker's final message and the files it created."""
    lines = []
    for wid, w in workers.items():
        files = [str(p.relative_to(w["sandbox"])) for p in w["sandbox"].rglob("*") if p.is_file()]
        lines.append(f"{wid}: {w['future'].result()} | files: {files}")
    return "\n".join(lines)


orchestrator = create_agent(
    model=model,
    tools=[create_worker, wait_for_update, reply_to_worker, collect_results],
    system_prompt=(
        "You are an engineering manager. You never write files or do the work yourself. "
        "Split the request into independent tasks and start one worker per task. Then "
        "loop on wait_for_update: if a worker asks a question, answer it with "
        "reply_to_worker (pick a sensible default, never ask the user); when all are "
        "finished call collect_results and summarise."
    ),
)


def ask(request: str) -> str:
    result = orchestrator.invoke(
        {"messages": [{"role": "user", "content": request}]},
        {"recursion_limit": 60},
    )
    return result["messages"][-1].text


if __name__ == "__main__":
    print("Manager ready. Type a request, or 'exit' to quit.")
    while True:
        request = input("\nYou: ").strip()
        if request.lower() in {"exit", "quit", ""}:
            break
        print("Manager:", ask(request))
