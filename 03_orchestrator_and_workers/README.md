# 03 · Orchestrator and Workers

Inspired by the Factory "Workstreams" talk: instead of one agent doing
everything, a **manager agent** delegates to **worker agents**.

## What I learned

- **Orchestrator**: an agent whose only tools are about managing other agents
  (`create_worker`, `list_workers`, `wait_and_collect`). It does not do the work.
- **Worker**: a normal agent (the calculator from lesson 01) that solves one task.
- **Parallel work**: workers run in threads, so three tasks take about as long as one.
- **Isolation**: each worker is a fresh agent with its own history.

## Flow

```
You: "Do 12*8, 100/4 and 7+15 separately"
  │
  ▼
Orchestrator ──► create_worker(...) x3   (starts all at once)
             ──► wait_and_collect()
  │                 │
  │      worker-1 ─ worker-2 ─ worker-3   (running in parallel)
  ▼
Manager: "96, 25 and 22."
```

## Run it

```powershell
python 03_orchestrator_and_workers\orchestrator.py
```

## Try asking

- `Calculate 12*8, 100/4 and 7+15 as three separate tasks`
- `Compute (3+4)*5 and 81/9 in parallel, then tell me which is larger`

## Not built yet (later lessons)

Workers talking back to the manager, a shared folder, automations.
