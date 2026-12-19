# 01 · First Agent with LangChain

Course: **Oracle Agentic AI Foundations** - Building your first agent using LangChain.

A calculator agent that answers maths questions by calling three tools:
`add`, `multiply` and `divide`.

## What I learned

- **Tool**: a normal Python function marked with `@tool`. The model reads its
  name, inputs and docstring to decide when to use it.
- **Agent**: a model plus tools. `create_agent` runs the loop for you.
- **Agent loop**: the model picks a tool → the tool runs → the result goes back
  to the model → repeat until it can answer.
- **System prompt**: tells the agent how to behave (here: always use the tools
  for arithmetic).
- **Handling errors in tools**: `divide` returns a message for divide-by-zero
  instead of crashing, so the agent can explain the problem.

## Flow

```
User: "What is (12 + 8) * 3 / 4?"
  │
  ▼
Model ──► add(12, 8)      = 20
      ──► multiply(20, 3) = 60
      ──► divide(60, 4)   = 15
  │
  ▼
Agent: "The answer is 15."
```

## Run it

From the repository root (after the setup in the main README):

```powershell
python 01_first_agent_langchain\calculator_agent.py
```

## Try asking

- `What is 25 * 4 + 10?`
- `Divide 100 by 8, then multiply by 3`
- `What is 5 divided by 0?`
