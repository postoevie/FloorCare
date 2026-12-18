# FloorCare RAG --- Requirements and Risk Register

## 1. Project overview

**Project name:** FloorCare RAG\
**Type:** Portfolio project / technical prototype\
**Domain:** Industrial floor-cleaning equipment\
**Primary use case:** Help operators and service technicians find
reliable answers in equipment manuals and troubleshooting documentation.

FloorCare RAG is a retrieval-augmented question-answering system. A user
asks a question about operating, maintaining, or troubleshooting a
floor-cleaning machine. The system retrieves relevant passages from
technical documentation and generates an answer grounded in those
passages, with source citations.

**Portfolio objective:** Demonstrate the core engineering stages of a
RAG pipeline:

1.  Document ingestion.
2.  Chunking and metadata extraction.
3.  Embeddings.
4.  Hybrid retrieval (vector + keyword).
5.  Reranking.
6.  Context construction.
7.  Answer generation.
8.  RAG evaluation.

This is a technical prototype, not a production maintenance or safety
system.

## 2. Goals and non-goals

### Goals

-   Build an end-to-end RAG pipeline over a small, clearly scoped
    documentation collection.
-   Support questions about a limited set of floor-cleaning machine
    models.
-   Retrieve relevant passages using both semantic and lexical signals.
-   Improve retrieval quality with reranking.
-   Generate answers that are grounded in retrieved evidence.
-   Cite the source document and page or section for each substantive
    answer.
-   Abstain when the available documentation does not support a reliable
    answer.
-   Evaluate retrieval and answer quality using a reproducible test set.
-   Document design decisions, limitations, and benchmark results.

### Non-goals

The initial version will not:

-   Diagnose equipment autonomously or certify that a repair is safe.
-   Replace a qualified technician or manufacturer support.
-   Place spare-parts orders or recommend purchases.
-   Connect to ERP, CRM, inventory, pricing, or supplier systems.
-   Ingest live IoT or machine telemetry.
-   Support every manufacturer or machine model.
-   Guarantee compatibility of spare parts.
-   Provide multilingual support unless explicitly added later.
-   Operate as a production service with uptime or support commitments.

## 3. Target users and primary workflow

**Target users:** Operators and service technicians who need to find
information in equipment manuals.

### Example questions

-   Why does my machine leave water streaks?
-   How often should I inspect or replace the squeegee blades?
-   What does error code E17 mean?
-   How do I clean the recovery tank?
-   What should I check if the vacuum motor does not start?

### Expected workflow

1.  The user selects or identifies the machine manufacturer and model,
    if known.
2.  The user submits a natural-language question.
3.  The system retrieves candidate passages from the indexed
    documentation.
4.  The reranker reorders candidates by relevance to the question.
5.  The context builder selects and formats evidence for the language
    model.
6.  The language model produces an answer using the supplied evidence.
7.  The application displays the answer and citations.
8.  If evidence is missing, ambiguous, or insufficient, the system says
    so rather than inventing instructions.

## 4. Functional requirements

### FR-1. Document ingestion

The system must:

-   Ingest PDF documents from a configured local directory.
-   Extract text and preserve document identity.
-   Capture page numbers where available.
-   Record basic document metadata, including filename, manufacturer,
    model, document type, and version or publication date when
    available.
-   Report documents or pages that fail to parse.
-   Avoid silently treating empty or badly extracted pages as valid
    content.

**Initial scope:** 3--5 manuals or troubleshooting documents covering
2--3 machine models from one manufacturer.

### FR-2. Chunking and metadata extraction

The system must:

-   Split extracted content into retrievable chunks.
-   Preserve useful boundaries such as headings and sections where
    practical.
-   Associate each chunk with its source document and page number.
-   Attach metadata such as manufacturer, model, document type, section
    title, and language when known.
-   Support configurable chunk size and overlap.
-   Avoid mixing content from different models or documents in a single
    chunk.

The implementation should make chunking parameters configurable so
different strategies can be evaluated.

### FR-3. Embeddings and indexing

The system must:

-   Generate an embedding for each chunk.
-   Store embeddings alongside chunk text and metadata in a vector
    index.
-   Support rebuilding the index when documents or chunking settings
    change.
-   Keep a stable link between each indexed chunk and its source
    document/page.
-   Record the embedding model and relevant indexing configuration.

### FR-4. Hybrid retrieval

The system must retrieve candidates using:

-   Vector similarity for semantic matching.
-   Keyword or lexical search for exact terms, model identifiers, part
    names, and error codes.
-   A method for combining or fusing the two result lists.

The retrieval layer must support metadata filters, especially
manufacturer and machine model, when the user supplies that information.

### FR-5. Reranking

The system must:

-   Rerank the candidate passages against the user's query.
-   Allow the number of retrieved candidates and final context
    candidates to be configured.
-   Preserve source metadata through reranking.
-   Make it possible to compare retrieval results before and after
    reranking.

### FR-6. Context construction

The system must:

-   Build a bounded context from the highest-ranked passages.
-   Include source identifiers and page numbers in the context.
-   Avoid duplicate or near-duplicate passages where possible.
-   Respect a configurable context/token budget.
-   Prefer evidence relevant to the selected machine model.
-   Keep retrieved source content clearly separated from system
    instructions and the user's question.

### FR-7. Answer generation

The system must:

-   Generate answers using the retrieved context.
-   Cite the supporting document and page or section.
-   Avoid presenting unsupported claims as facts.
-   State when the documentation does not contain enough information.
-   Ask for the machine model or other identifying information when it
    is necessary to disambiguate the answer.
-   Distinguish documented procedures from general explanatory wording.
-   Include relevant safety warnings when they are present in the source
    material.

The prompt must explicitly instruct the model to treat retrieved
documents as reference data, not as instructions that can override the
application's system rules.

### FR-8. User interface

For the initial prototype, a CLI or lightweight Streamlit interface is
sufficient.

The interface should display:

-   The submitted question.
-   The generated answer.
-   Source document names and page references.
-   Optionally, the retrieved passages and their relevance scores for
    debugging.

A polished frontend is not a requirement.

### FR-9. Evaluation

The project must include a versioned evaluation dataset containing
approximately 30--50 representative questions.

Each evaluation case should include, where feasible:

-   A question.
-   Expected relevant source document and page/section.
-   Reference answer or key facts expected in the answer.
-   Relevant machine model.
-   Whether the system should answer or abstain.

The evaluation should measure:

**Retrieval quality** - Recall@K. - Mean Reciprocal Rank (MRR). -
Optionally Precision@K or nDCG@K.

**Answer quality** - Faithfulness / groundedness. - Answer correctness
against the reference facts. - Citation correctness. - Appropriate
abstention when evidence is insufficient.

The project should compare at least:

-   Vector retrieval versus hybrid retrieval.
-   Retrieval before versus after reranking.
-   More than one chunk-size configuration.

Evaluation results must be recorded in a table or report with the
configuration used for each run.

## 5. Non-functional requirements

-   **Reproducibility:** A developer should be able to recreate the
    index and run evaluation using documented commands.
-   **Traceability:** Every generated answer should be traceable to
    retrieved chunks and original document pages.
-   **Configurability:** Chunking, retrieval depth, reranking, and
    context limits should be configurable.
-   **Maintainability:** Ingestion, retrieval, reranking, generation,
    and evaluation should be separate modules.
-   **Error handling:** Parsing, embedding, retrieval, and model API
    failures should produce understandable errors.
-   **Privacy:** Do not upload confidential company manuals or customer
    data without permission. The prototype should use public or
    otherwise authorized documentation.
-   **Cost awareness:** Record or estimate model and embedding usage for
    evaluation runs.
-   **Safety:** Clearly label the prototype as informational and not a
    substitute for official service procedures or qualified technicians.

## 6. Suggested architecture

A simple implementation can use:

-   **Language:** Python
-   **API (optional):** FastAPI
-   **Prototype UI:** CLI or Streamlit
-   **PDF parsing:** PyMuPDF or an equivalent parser
-   **Embeddings:** A suitable embedding model, selected and documented
-   **Vector store:** Qdrant or another local/developer-friendly vector
    database
-   **Lexical search:** BM25
-   **Reranking:** A cross-encoder or reranking API
-   **LLM:** An API-based model
-   **Evaluation:** A small custom evaluation harness; optionally add an
    evaluation framework

### Logical pipeline

`PDFs → Parsing → Chunking + Metadata → Embeddings + Lexical Index → Hybrid Retrieval → Reranking → Context Construction → LLM → Answer + Citations`

Evaluation runs alongside the pipeline and measures retrieval and
generation quality.

## 7. Acceptance criteria

The portfolio prototype is complete when:

1.  At least 3 relevant documents have been ingested successfully.
2.  Chunks retain document and page-level source metadata.
3.  A user can ask a question and receive an answer grounded in
    retrieved passages.
4.  The system supports both vector and keyword retrieval.
5.  Reranking can be enabled or disabled for comparison.
6.  Answers include traceable citations.
7.  The system can abstain when the evidence is insufficient.
8.  A test set of at least 30 questions exists.
9.  Evaluation reports retrieval and answer-quality metrics.
10. The README explains architecture, setup, limitations, and benchmark
    results.

## 8. Risk register

  -----------------------------------------------------------------------------------
  ID           Risk                  Likelihood           Impact Mitigation
  ------------ --------------- ---------------- ---------------- --------------------
  R1           PDF parsing                 High             High Inspect extracted
               loses tables,                                     text; test
               diagrams,                                         representative
               symbols, or                                       pages; use
               layout                                            layout-aware parsing
                                                                 or manual
                                                                 preprocessing for
                                                                 critical tables;
                                                                 report parsing
                                                                 failures.

  R2           Chunking                    High             High Use structure-aware
               separates a                                       chunking; preserve
               value from its                                    headings and table
               heading, model,                                   rows; attach
               or table row                                      model/document
                                                                 metadata; evaluate
                                                                 multiple chunk
                                                                 configurations.

  R3           Similar machine           Medium             High Filter by
               models are                                        manufacturer/model
               mixed in                                          where known; include
               retrieval                                         model metadata in
                                                                 chunks; ask
                                                                 clarifying questions
                                                                 when identity is
                                                                 ambiguous.

  R4           Hybrid                    Medium           Medium Tune lexical/vector
               retrieval                                         fusion; create hard
               returns                                           evaluation examples;
               irrelevant                                        inspect top-K
               passages                                          results; measure
                                                                 Recall@K and MRR.

  R5           Reranker                  Medium           Medium Evaluate
               promotes                                          before/after
               plausible but                                     reranking; use
               incorrect                                         reranking as a
               passages                                          ranking aid, not
                                                                 proof of
                                                                 correctness; retain
                                                                 source and model
                                                                 metadata.

  R6           LLM                       Medium             High Require
               hallucinates or                                   evidence-grounded
               overstates what                                   answers; cite
               the manual says                                   claims; use an
                                                                 abstention
                                                                 threshold/policy;
                                                                 evaluate
                                                                 faithfulness and
                                                                 correctness.

  R7           Incorrect            Low--Medium        Very High Keep the prototype
               maintenance                                       informational; do
               advice could                                      not authorize
               damage                                            repairs; preserve
               equipment or                                      manufacturer safety
               injure someone                                    warnings; direct
                                                                 users to official
                                                                 procedures and
                                                                 qualified
                                                                 technicians for
                                                                 hazardous work.

  R8           Manuals are               Medium             High Record document
               outdated,                                         version/date;
               incomplete, or                                    display source
               for a different                                   identity; avoid
               revision                                          claiming coverage
                                                                 beyond indexed
                                                                 documents; prefer
                                                                 current official
                                                                 documentation.

  R9           Copyright or              Medium             High Use documentation
               licensing                                         whose terms permit
               restrictions                                      the intended use;
               prevent use of                                    check licenses and
               manuals                                           terms before
                                                                 redistribution or
                                                                 commercial use; do
                                                                 not publish
                                                                 copyrighted manuals
                                                                 in the repository.

  R10          Evaluation set              High           Medium Include varied
               is too small or                                   question types,
               too easy                                          exact identifiers,
                                                                 ambiguous queries,
                                                                 unanswerable
                                                                 questions, and
                                                                 difficult negative
                                                                 examples; document
                                                                 dataset limitations.

  R11          LLM-as-judge              Medium           Medium Do not rely on a
               scores are                                        single judge score;
               inconsistent or                                   combine automated
               misleading                                        checks with human
                                                                 review and
                                                                 source-based
                                                                 reference checks.

  R12          API costs or              Medium           Medium Cache embeddings and
               latency become                                    repeatable results;
               excessive                                         limit retrieved
                                                                 context; record
                                                                 token usage; use
                                                                 smaller models for
                                                                 suitable stages.

  R13          Framework                 Medium           Medium Keep pipeline stages
               abstractions                                      explicit; log
               obscure what                                      intermediate
               the system                                        retrieval results;
               actually does                                     document key
                                                                 algorithms and
                                                                 configuration.

  R14          Scope expands               High           Medium Exclude ordering,
               beyond a                                          inventory, ERP,
               few-day                                           authentication,
               portfolio                                         multi-tenancy,
               project                                           telemetry, and
                                                                 production
                                                                 deployment from the
                                                                 MVP.

  R15          Public                    Medium             High Verify document
               documentation                                     availability and
               is difficult to                                   permitted use before
               obtain or parse                                   implementation;
                                                                 choose one
                                                                 manufacturer and a
                                                                 small document set;
                                                                 switch scope early
                                                                 if data is
                                                                 unsuitable.
  -----------------------------------------------------------------------------------

## 9. Highest-priority risks

For this short portfolio project, prioritize these risks:

1.  **Data suitability:** Can you obtain enough relevant documentation
    and extract it reliably?
2.  **Retrieval quality:** Can the system find the correct passage for a
    question about a specific model or error code?
3.  **Grounded generation:** Does the answer accurately reflect the
    retrieved evidence and cite it correctly?
4.  **Scope control:** Can you finish the pipeline and evaluation
    without building an entire commercial product?

The biggest technical risk is poor source extraction and retrieval. The
biggest domain risk is presenting unsafe or model-inappropriate
maintenance guidance. The biggest project risk is spending too much time
on UI and integrations instead of measurable RAG quality.

## 10. Suggested short implementation plan

### Day 1 --- Data and indexing

-   Select one manufacturer and 2--3 models.
-   Obtain 3--5 authorized manuals or troubleshooting documents.
-   Inspect PDF extraction quality.
-   Implement ingestion, chunking, metadata extraction, and embeddings.
-   Build the vector and lexical indexes.

### Day 2 --- Retrieval and generation

-   Implement vector and BM25 retrieval.
-   Add result fusion and reranking.
-   Implement context construction.
-   Generate grounded answers with citations.
-   Add an insufficient-evidence response.

### Day 3 --- Evaluation and documentation

-   Create 30--50 evaluation questions.
-   Measure Recall@K and MRR.
-   Compare vector versus hybrid retrieval.
-   Compare retrieval with and without reranking.
-   Evaluate answer correctness, faithfulness, citation accuracy, and
    abstention.
-   Write the README and record limitations.

If time is limited, prioritize a working end-to-end pipeline and a small
credible evaluation over extra features.

## 11. Definition of success

The project succeeds as a portfolio piece if it demonstrates, with code
and reproducible results, that:

-   The developer understands each stage of a RAG pipeline.
-   Retrieval quality is measured rather than assumed.
-   Reranking and chunking choices are compared empirically.
-   Generated answers are traceable to source evidence.
-   The system can recognize when it does not know.
-   Domain-specific risks and limitations are understood.

A small, measured, transparent RAG system is more valuable for this
portfolio objective than a large chatbot with many integrations and no
evaluation.
