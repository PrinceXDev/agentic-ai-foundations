# 04 · Workers and Sandboxes

Builds on lesson 03. Two new ideas from the Factory "Workstreams" talk:

- **Sandbox per worker**: each worker gets its own folder and can only touch
  files inside it, so parallel workers never overwrite each other.
- **Workers talk back**: a worker can call `ask_manager`; the manager sees the
  question, answers, and the worker continues.

## What I learned

- Real systems use a cloud VM or git worktree per agent. A temp folder is the
  small version of the same idea: isolation by default.
- `safe()` resolves the path first, so `../` cannot escape the sandbox.
- `ask_manager` blocks the worker's thread on a `Queue` until the manager
  replies (or a timeout hits, so a worker is never stuck forever).
- The manager loops on `wait_for_update`: question → `reply_to_worker` → wait again.

## Flow

```
worker-1 ──ask_manager("Which format?")──► inbox
                                            │
Manager ◄── wait_for_update() ──────────────┘
Manager ──reply_to_worker("Markdown")──► worker-1 continues
```

## Run it

```powershell
python 04_workers_and_sandboxes\workers.py
```

## Try asking

- `Have two workers each write a short note about a different programming language`
- `Create a README and a changelog for an imaginary app, as two tasks`

## Not built yet

Shared folder between workers, automations (cron and webhooks).
