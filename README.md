# FloorCare

Portfolio project: an AI assistant for **FloorCare**, a fictional B2B dealer of
industrial floor-cleaning equipment (walk-behind and ride-on scrubbers). The
dealer sells machines and spare parts, installs machines, and repairs them under
warranty or for a fee.

Reference documentation: Tennant T260 walk-behind scrubber (operator manual and
parts manual). FloorCare is not affiliated with Tennant. The manuals are not
part of this repository.

## Layers

| Layer | Pattern | What it does |
|---|---|---|
| 1. Manuals RAG | Retrieval pipeline | Answers questions from equipment manuals with citations, or abstains |
| 2. Dealer agent | Agent: the model decides which tools to call | Machine selection, spare parts, quotes, installation and repair requests, escalation |
| 3. Service workflow | Deterministic graph (LangGraph) with human approval steps | Service ticket from intake to closure |

Each layer runs and is evaluated on its own. Layer 2 uses layer 1 as a tool and
creates tickets that layer 3 processes.

## Stack

Python, PyMuPDF, Qdrant, BM25, reranker, Claude API, MCP, LangGraph, FastAPI,
Postgres, Langfuse.

## Order of work

1. Layer 1 — RAG with evaluation (Recall@K, MRR, faithfulness, abstention).
2. Seed data and Postgres schema.
3. Layer 3 — service workflow.
4. Layer 2 — agent on top of RAG and the workflow.

## Non-goals

Real payments, real email/SMS, user authentication beyond an API key,
multi-tenancy, ERP integration, production deployment.

## Docs

- `docs/overview.md` — system overview
- `floorcare_rag_requirements_and_risks.md` — layer 1 requirements and risks
- `docs/agent-plan.md` — layer 2
- `docs/service-workflow-plan.md` — layer 3
