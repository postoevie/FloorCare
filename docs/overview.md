# FloorCare — System Overview

## 1. Business

**FloorCare** is a fictional dealer of industrial floor-cleaning equipment
(walk-behind and ride-on scrubbers). It sells machines and spare parts,
installs and commissions machines, and repairs them under warranty or for a fee.

Customers are B2B: cleaning contractors, warehouses, shopping centres, hospitals.

Reference documentation: Tennant T260 walk-behind scrubber
(`TN7100042.pdf` operator manual, `9030083.pdf` parts manual). FloorCare is not
affiliated with Tennant. The manuals stay out of the repository (see R9 in
`../floorcare_rag_requirements_and_risks.md`).

## 2. Actors

| Actor | What they do |
|---|---|
| Customer | Asks about machines, parts, prices; requests installation or repair |
| Operator / technician (customer side) | Asks how to operate, maintain, troubleshoot a machine |
| Sales manager | Approves quotes with discounts above the threshold |
| Dispatcher | Confirms technician visits |
| Field technician | Performs visits, writes service reports |

## 3. Use cases

| ID | Use case | Handled by |
|---|---|---|
| UC-1 | Manual question: "what does this error mean", "how to clean the recovery tank" | RAG (layer 1) |
| UC-2 | Machine selection: area, floor type, power, budget → recommended models | Agent (layer 2) |
| UC-3 | Spare parts: find a part by model / serial number, check compatibility and stock | Agent |
| UC-4 | Purchase quote for machines or parts; discount above threshold needs manager approval | Agent |
| UC-5 | Installation / commissioning request for a new machine | Agent → Workflow |
| UC-6 | Repair request: symptom → manual troubleshooting → service ticket if not fixed | Agent → Workflow |
| UC-7 | Escalation to a human: complaints, non-standard requests, large deals | Agent |
| UC-8 | Service ticket lifecycle: warranty check, quote, technician, visit, report, parts, closure | Workflow (layer 3) |

## 4. Layers

| Layer | Pattern | Doc |
|---|---|---|
| 1. Manuals RAG | Retrieval pipeline | `../floorcare_rag_requirements_and_risks.md` |
| 2. Dealer agent | Agent: model decides which tools to call | `agent-plan.md` |
| 3. Service workflow | Deterministic graph (LangGraph) with human approval steps | `service-workflow-plan.md` |

Each layer runs and is evaluated on its own. Layer 2 uses layer 1 as a tool.
Layer 2 creates tickets that layer 3 processes.

## 5. Architecture

```
                 ┌──────────────────────────── Chat UI / CLI ──────────────────────────┐
                 │                                                                     │
                 ▼                                                                     │
        ┌─────────────────┐   MCP    ┌──────────────────────┐                          │
        │  Dealer agent   │────────▶│  Dealer MCP server   │                          │
        │  (layer 2)      │          │  catalog, parts,     │                          │
        └─────────────────┘          │  serials, quotes,    │                          │
                                     │  tickets, escalation │                          │
                                     └──────┬───────┬───────┘                          │
                                            │       │                                  │
                         search_manuals     │       │ create_service_ticket            │
                                            ▼       ▼                                  │
                              ┌──────────────┐   ┌──────────────────────┐   approvals  │
                              │  RAG service │   │  Service workflow    │◀─────────────┘
                              │  (layer 1)   │   │  (layer 3, LangGraph)│  dispatcher,
                              └──────┬───────┘   └──────────┬───────────┘  customer
                                     │                      │
                           ┌─────────┴───┐        ┌─────────┴──────────────┐
                           │ Qdrant+BM25 │        │ Postgres               │
                           │ (chunks)    │        │ business data +        │
                           └─────────────┘        │ LangGraph checkpoints  │
                                                  └────────────────────────┘

                 All LLM calls and tool calls are traced to Langfuse.
```

### Components

| Component | Tech | Responsibility |
|---|---|---|
| RAG service | Python, FastAPI, PyMuPDF, Qdrant, BM25, reranker | `POST /ask` → answer + citations or abstention |
| Dealer MCP server | Python MCP SDK | Business tools over Postgres and the RAG service |
| Dealer agent | Claude API, tool use via MCP | Conversation, tool choice, approval gates |
| Service workflow | LangGraph, Postgres checkpointer, FastAPI | Ticket state machine, human approval steps, retries |
| Postgres | — | Catalog, parts, customers, sold machines, technicians, schedule, quotes, tickets |
| Langfuse | self-hosted | Traces, token cost, eval run results |

### Shared data (synthetic seed, except parts)

| Table | Source |
|---|---|
| `machines` — ~10 models with specs and prices | synthetic; only T260 has manuals |
| `parts`, `part_compatibility` | part numbers and names from the T260 parts manual; prices and stock synthetic |
| `customers`, `sold_machines` (serial, sale date, warranty end) | synthetic |
| `technicians` (region, certified models), `schedule_slots` | synthetic |
| `quotes`, `service_tickets`, `ticket_events` | written by layers 2 and 3 |

A seed script rebuilds all synthetic data deterministically.

## 6. Repository layout (target)

```
FloorCare/
  docs/
  data/            seed scripts, eval datasets (no manuals)
  rag/             layer 1
  dealer_mcp/      MCP server
  agent/           layer 2
  workflow/        layer 3
  evals/           harnesses per layer, results
  docker-compose.yml   postgres, qdrant, langfuse, rag, mcp, agent, workflow
```

## 7. Cross-cutting requirements

- **One command start:** `docker compose up` plus a seed command.
- **Tracing:** every LLM call, tool call and graph step goes to Langfuse with a session / ticket id.
- **Evals in CI:** deterministic checks run on every push; LLM-graded evals run on demand.
- **Prompt injection:** retrieved text and customer messages are data, never instructions.
- **Cost:** token usage per eval run is recorded in the results table.

## 8. Non-goals

Real payments, real email/SMS (notifications are logged), user authentication
beyond an API key, multi-tenancy, ERP integration, production deployment.

## 9. Order of work

1. Layer 1 — RAG with eval results (Recall@K, MRR, faithfulness, abstention).
2. Seed data + Postgres schema (needed by layers 2 and 3).
3. Layer 3 — workflow (deterministic, easier to test; gives the agent a real ticket API).
4. Layer 2 — agent on top of RAG and the workflow.
5. README with architecture, eval tables, known failure modes.
