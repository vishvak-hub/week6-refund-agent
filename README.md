# Customer Refund Agent (Week 6)

## How to run
    python -m venv .venv ; .venv\Scripts\Activate.ps1 ; pip install fastapi uvicorn openai python-dotenv httpx
    python task1_demo.py    # agent loop + audit trail (BRAIN=mock in .env, or BRAIN=llm with a key)
    python task2_demo.py    # asyncio.gather timing, flaky tool, bounded retries
    python task3a_demo.py   # pending actions, approve / reject
    python task3b_demo.py   # guards, prompt injection, rate limit (429)
    python task4_demo.py    # router accuracy, parallel sub-agents

## Design decisions
- Tool registry: each tool has a schema and a risk level (READ, WRITE, SEND, DELETE).
- READ runs automatically, WRITE runs and notifies, SEND/DELETE (issue_refund) never runs without approval.
- Agent loop stops on final answer, on a terminal signal (pending approval) or after 8 iterations.
- Audit log (audit.jsonl): one JSON line per step, emails masked.
- Errors are returned to the model as observations; each tool gets at most 2 retries.
- Pending actions are stored in sqlite with the full agent state, so the run resumes after approve/reject.
- Prompt injection defence has 3 layers: tool output is treated as untrusted data, suspicious text is
  removed, and a hard code check blocks any refund above the order total (even if the model is fooled).
- Rate limit is kept in memory (5 runs per user per hour). Production would use Redis.
- BRAIN=mock gives a deterministic scripted brain for tests; BRAIN=llm uses a real model.

## Orchestrator and sub-agents (6 lines)
1. The orchestrator receives the request, splits it into sub-tasks and finds which ones are independent.
2. Sub-agents: lookup (get_order, get_customer, check_policy), policy/FAQ, communication (draft_email), and a refund-action agent holding the only risky tool.
3. Independent sub-agents run in parallel with asyncio.gather and return small structured results.
4. The orchestrator aggregates the results into one answer and is the only part that talks to the user and the approval queue.
5. Each sub-agent has a narrow prompt and few tools, so it is cheaper, easier to test and safer (least privilege).
6. It is worth it when tasks are independent, tool sets grow large or risk levels must be isolated; for short linear flows one agent is simpler, cheaper and faster.
