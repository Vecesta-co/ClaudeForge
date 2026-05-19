# Constructed and Owned by Vecêstá.co | ClauseForge | Apache 2.0

# Architecture Deep Dive

## Component Diagram
```text
┌─────────────────────────────────────────────────────────────────┐
│                        ClauseForge Stack                        │
│                  Constructed and Owned by Vecêstá.co            │
└─────────────────────────────────────────────────────────────────┘

   ┌──────────────┐     ┌──────────────┐     ┌──────────────────┐
   │   Web UI     │     │   REST API   │     │   CLI Interface  │
   │ (HTMX+Jinja) │     │  (FastAPI)   │     │    (Typer)       │
   └──────┬───────┘     └──────┬───────┘     └────────┬─────────┘
          │                    │                       │
          └────────────────────┼───────────────────────┘
                               │
                     ┌─────────▼──────────┐
                     │   Core Orchestrator │
                     │  (clauseforge.core) │
                     └─────────┬──────────┘
```

## Data Flow
1. **Ingestion**: The document is uploaded and processed by the `IngestionEngine`. If text extraction fails, Tesseract OCR is triggered.
2. **Chunking**: The document text is divided into overlapping windows to ensure no clauses are missed at the boundaries.
3. **Extraction**: Each chunk is sent to the configured LLM provider (Ollama by default). The LLM extracts specific clause types into a validated JSON structure.
4. **Scoring**: The `RiskScorer` evaluates each clause using both rule-based heuristics and LLM-based reasoning.
5. **Mapping**: The `CitationMapper` uses regex and offset tracking to find the exact location of the clause in the original document.
6. **Negotiation**: If enabled, the `CounterpartyAgent` reviews high-risk clauses and proposes alternative language.
7. **Export**: Results are formatted for CLI, JSON, Markdown, or iCal.
