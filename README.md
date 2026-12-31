# Settlement Desk Copilot (SDC)

A multi-step AI copilot that helps Northbridge Securities' settlement ops analysts clear
**trade breaks** faster without adding risk. It triages a break, grounds the answer in SOPs
(cited), looks up trade and SSI data through MCP tools, drafts a resolution and **waits for
human approval** before anything goes out.

Brief: [`docs/Evolving_Project_Settlement_Desk_Copilot.pdf`](docs/Evolving_Project_Settlement_Desk_Copilot.pdf)

## Team and roles

| Member | Sprint 1 | Sprint 2 | Sprint 3 | Sprint 4 |
|---|---|---|---|---|
| M1 | Client Lead | Trust and Eval | Platform | Builder |
| M2 | Architect | Client Lead | Trust and Eval | Platform |
| M3 | Builder | Architect | Client Lead | Trust and Eval |
| M4 | Platform | Builder | Architect | Client Lead |
| M5 | Trust and Eval | Platform | Builder | Architect |

_Replace M1–M5 with names. Nobody holds the same role twice._

## Layout

```
backend/                 Python 3.12, uv, ruff, pytest
  src/sdc/
    api/                 FastAPI front door for the ops console
    agent/               LangGraph: state.py, graph.py, nodes/ (understand, ground, decide, control, act)
    rag/                 SOP retrieval (local keyword stub + Bedrock Knowledge Base), ingest
    mcp_servers/         trade_lookup/, ssi_lookup/ (read-only MCP servers)
    integrations/        settlement_batch.py (legacy core: batch file in, response file out)
    guardrails/          redaction (account numbers never in logs)
    observability/       logging with redaction; Langfuse later
    llm/                 Bedrock Converse wrapper (tokens + cost per call)
    mock/                in-memory trade/SSI/break data (replace with data pack services)
    datagen/             synthetic data pack generator (`uv run sdc-datagen`)
  tests/unit, tests/integration
  evals/                 golden_set.jsonl, run_evals.py (CI eval gate)
frontend/                React + TS + Vite, Vitest + Testing Library
docs/01-discovery … 07-runbook, role-logs/
data/                    synthetic data pack: SSIs, trades, break tickets (see data/README.md)
infra/                   CDK or Terraform (Sprint 4)
.github/workflows/ci.yml lint + test + eval gate on every PR
```

## Quick start

```bash
cp .env.example backend/.env      # adjust model / KB id
make install
make dev-backend                  # http://localhost:8000/docs
make dev-frontend                 # http://localhost:5173
make check                        # lint + tests + evals
cd backend && uv run sdc-hello-bedrock   # increment 1.0: first Converse call
```

## What is stubbed (and where it gets real)

| Piece | Now | Increment |
|---|---|---|
| Triage (`agent/nodes/understand.py`) | keyword heuristic | 2.1 Bedrock structured JSON |
| SOP retrieval (`rag/retriever.py`) | keyword over 4 fake SOPs | 2.3 Bedrock Knowledge Base |
| Lookups (`agent/nodes/ground.py`) | direct function calls | 2.7 via MCP servers |
| Draft (`agent/nodes/decide.py`) | template | 2.6 Bedrock, grounded |
| Human approval | LangGraph `interrupt()` + API + UI | 2.8 (done, extend) |
| Checkpointer | in-memory | 3.1 AgentCore Memory |
| Batch write | CSV render/parse | 3.4 S3 drop/response folders |
| Tracing | redacted logs | 4.3 Langfuse |

## Conventions

- Small PRs, one per increment, reviewed by someone in a **different role**.
- Disclose AI-assisted commits in the PR description; the author must be able to explain every line.
- No real client data, no secrets in the repo, no model keys in notebooks or logs.
- From Sprint 4, every PR that changes prompts or retrieval must pass the offline eval.
