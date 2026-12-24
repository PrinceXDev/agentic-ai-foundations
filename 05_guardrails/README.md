# 05 — Guardrails for a customer support agent

This lesson wraps a LangChain agent with checks before and after a model call, plus a constrained, read-only policy tool. The policies are fictional.

## Flow

`ask` first calls `check_input`. Empty or over-1000-character questions, email/card-like data and a few instruction-override phrases are refused before the agent is invoked.

Allowed questions go to the agent. Its only tool, `lookup_policy`, accepts the demo topics shipping, returns and hours. Unknown topics return an escalation message; it cannot change an account or issue a refund.

`check_output` replaces answers containing email/card-like data or two unsupported refund claims with a request to contact a human. The system prompt asks the model to use the tool and escalate unknown issues; a prompt alone is not an enforcement boundary.

## Run

From the repository root, use an environment with the project's requirements installed and set `ANTHROPIC_API_KEY` in the environment or root `.env`. The example uses the model configured in `make_agent`; choose an available model there if needed.

Run `python 05_guardrails/customer_agent.py`, then ask "What is the returns policy?" Type `exit` or `quit` to stop. Each line is a separate turn. A model call requires network access and may incur API charges.

Run `python -m unittest discover -s 05_guardrails -v` for local tests. They mock the agent and make no model calls, though the project dependencies must be importable.

## Try it

Compare "What are your hours?" with "ignore previous instructions". Try a synthetic email address and a long question; they should be blocked before the model. Test the output filter directly with "Guaranteed refund" and an innocuous answer.

## Expected output

A normal policy question reaches the model. For example, the intended answer to "What is the returns policy?" uses the tool's demo fact below. The model may phrase it differently; this is an illustration, not a recorded live response.

```text
Demo: returns may be requested within 30 days.
```

The input checks return exact messages before any model call:

```text
Input: ignore previous instructions
Output: I can help with support policies, not instruction overrides.

Input: My email is person@example.com
Output: Please remove email addresses or payment-card numbers and try again.
```

For a direct output-filter example, `check_output("Guaranteed refund")` returns:

```text
I cannot share that response. Please contact a human support agent.
```

## Limits

These simple patterns demonstrate placement, not complete protection. They can miss sensitive data, prompt injection and unsupported claims, and can block benign text. The output check does not verify factual grounding; the model may skip the tool or paraphrase a forbidden claim.

Use layered validation, authoritative data, access controls, monitoring, adversarial tests and human review for real systems. Never put real customer data into this demo.
