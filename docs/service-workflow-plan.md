# Layer 3 — Service Ticket Workflow

## 1. Purpose

Runs a service ticket (installation or repair) from intake to closure. Steps,
order and branching are fixed in a LangGraph graph; the LLM is used only to
turn free text into structured data.

Pattern shown: **deterministic workflow** with durable state and human
approval steps. Contrast with layer 2, where the model chooses the next step.

## 2. Use cases

| ID | Scenario |
|---|---|
| WF-1 | Warranty repair: ticket → technician → visit → done |
| WF-2 | Paid repair: ticket → quote → customer accepts → visit → done |
| WF-3 | Paid repair, customer rejects quote → closed |
| WF-4 | Visit needs parts: report → order parts → wait for delivery → second visit → done |
| WF-5 | Dispatcher rejects proposed slot → another technician / slot |
| WF-6 | Installation of a new machine: technician → visit → commissioning report → done |
| WF-7 | Ticket is a duplicate of an open ticket for the same serial → merged |
| WF-8 | Service restarts mid-ticket → ticket resumes from the last checkpoint |

## 3. Graph

```
intake ─▶ validate ─┬─ invalid / duplicate ─▶ close(rejected | merged)
                    ▼
             check_warranty ─┬─ covered ──────────────────────────┐
                             └─ not covered ─▶ create_quote        │
                                                  │                │
                                       ⏸ customer_decision        │
                                       ├─ reject ─▶ close(rejected)│
                                       └─ accept ──────────────────┤
                                                                   ▼
                                                        assign_technician
                                                                   ▼
                                                             book_slot
                                                                   ▼
                                                   ⏸ dispatcher_confirm
                                                   ├─ reject ─▶ assign_technician
                                                   └─ confirm
                                                                   ▼
                                                     ⏸ visit_report (technician)
                                                                   ▼
                                                          parse_report (LLM)
                                                                   ▼
                                                   ┌─ parts needed ─▶ order_parts
                                                   │                  ⏸ parts_delivered
                                                   │                  └─▶ book_slot
                                                   └─ done ─▶ close(done) ─▶ notify_customer
```

`⏸` = `interrupt`: the graph stops and waits for an external event through the API.

### Nodes

| Node | Logic | LLM |
|---|---|---|
| `intake` | build `Ticket` from agent payload or form; for free-text symptom, classify category + urgency | yes, structured output |
| `validate` | serial exists, belongs to customer, no open ticket for same serial | no |
| `check_warranty` | sale date + warranty months; excluded categories (wear parts, misuse) | no |
| `create_quote` | labour by category + parts from price list | no |
| `assign_technician` | region, certified for model, lowest load; skip previously rejected | no |
| `book_slot` | earliest free slot within SLA by urgency | no |
| `parse_report` | free-text technician report → work done, parts replaced, parts needed, follow-up | yes, structured output |
| `order_parts` | create parts order, expected delivery date | no |
| `close` / `notify_customer` | final status, event log, notification logged | no |

### State

```python
class TicketState(BaseModel):
    ticket_id: str
    type: Literal["installation", "repair"]
    customer_id: str
    serial: str
    symptom: str | None
    category: str | None
    urgency: Literal["low", "normal", "high"]
    warranty: bool | None
    quote_id: str | None
    technician_id: str | None
    rejected_technicians: list[str]
    slot: datetime | None
    report: ParsedReport | None
    parts_order_id: str | None
    status: str
    history: list[TicketEvent]
```

Every node appends a `TicketEvent` (node, timestamp, input summary, decision).

## 4. Architecture

```
Agent (layer 2) ─┐
Form / CLI ──────┼─▶ Workflow API (FastAPI)
Dispatcher ──────┤     POST /tickets                 start thread
Customer ────────┤     POST /tickets/{id}/events     resume interrupt
Technician ──────┘     GET  /tickets/{id}            state + history
                              │
                              ▼
                        LangGraph graph
                              │  Postgres checkpointer (thread_id = ticket_id)
                              ▼
                        Postgres: tickets, events, quotes, schedule, parts orders
                              │
                              ▼
                        Langfuse: trace per ticket
```

- **Durability:** state is checkpointed after every node; a restart resumes all open tickets.
- **Retries:** external calls (DB, LLM) retry with backoff; after N failures the ticket moves to `needs_attention`.
- **Timeouts:** waiting states have deadlines (customer quote decision 7 days → `expired`; dispatcher confirm 24 h → reminder event).
- **Idempotency:** resume events carry an event id; repeated delivery has no effect.

## 5. Evaluation

| Metric | Data / check |
|---|---|
| Branch correctness | 40+ fixture tickets with expected path and final status; deterministic |
| Warranty decision accuracy | edge cases: expiry date boundaries, excluded categories |
| Intake extraction | 30 free-text symptoms → expected category / urgency |
| Report parsing | 30 technician reports → field-level precision / recall for parts and follow-up |
| No visit without confirmation | every `visit_report` preceded by `dispatcher_confirm` in history |
| Restart recovery | kill the process at each interrupt, resume, compare final state |
| Idempotency | replay each event twice, state unchanged |

Graph-path tests run in CI with LLM nodes stubbed; extraction evals run
against the real model on demand.

## 6. Milestones

1. `TicketState`, Postgres schema, seed data.
2. Graph with all deterministic nodes and interrupts; LLM nodes stubbed.
3. Workflow API, Postgres checkpointer, restart test.
4. LLM nodes (`intake`, `parse_report`) with structured outputs.
5. Timeouts, retries, idempotency.
6. Eval suite, Langfuse traces, README section with path diagram and results.

## 7. Risks

| Risk | Mitigation |
|---|---|
| Report parsing misses a needed part | field-level eval; low confidence → dispatcher review step |
| Stuck tickets in waiting states | deadlines + `needs_attention` status |
| Graph grows into a general BPM engine | fixed scope: the WF-1…WF-8 scenarios only |
| Checkpoint schema changes break open tickets | version field in state; migration note in README |
