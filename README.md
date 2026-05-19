# Constructed and Owned by Vecêstá.co | ClauseForge | Apache 2.0

# ClauseForge

> **Read every contract. Trust every clause. Own every insight.**

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)
[![Built with Ollama](https://img.shields.io/badge/inference-Ollama-orange.svg)](https://ollama.ai)

**Constructed and Owned by Vecêstá.co**
*The open-source contract intelligence engine. Fully local. Privacy-first. Free forever.*

ClauseForge is the only open-source, self-hostable contract intelligence pipeline that combines local LLM inference, citation-grounded clause extraction, obligation tracking, and counterparty negotiation simulation — with zero mandatory cloud dependency.

No API keys required. No data leaves your machine. No per-seat pricing. Ever.

## 🚀 Quickstart

### 1. Docker (Recommended)
The fastest way to get started is using Docker Compose:

```bash
docker compose -f docker/docker-compose.ollama.yml up
```

This starts Ollama, pulls the `mistral:7b-instruct` model, starts the ClauseForge API on port 8000, and opens the UI at `http://localhost:8000`.

### 2. Manual Install
Requires [Ollama](https://ollama.ai) and Python 3.11+.

```bash
pip install clauseforge
ollama pull mistral  # or use our custom modelfile
clauseforge analyze contract.pdf
```

## 🏗 Architecture

ClauseForge is built on a modular, async-first architecture:

- **Ingestion**: PDF (via PyMuPDF), DOCX, HTML, and OCR (via Tesseract) fallback.
- **Extraction**: Structured JSON extraction using local LLMs (Mistral, Qwen, Phi-3).
- **Risk Scoring**: Multi-stage RAG-based risk assessment (Red/Amber/Green).
- **Obligation Tracking**: Automated deadline extraction and iCal export.
- **Negotiation**: Counterparty simulation to surface hidden asymmetries.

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
                               │
           ┌───────────────────┼───────────────────┐
           │                   │                   │
   ┌───────▼───────┐  ┌────────▼───────┐  ┌───────▼────────┐
   │  Ingestion    │  │  Extraction    │  │  Negotiation   │
   │  Engine       │  │  Engine        │  │  Simulator     │
   │               │  │                │  │                │
   │ - PDF (pymupdf│  │ - Clause ID    │  │ - Counterparty │
   │ - DOCX        │  │ - Risk Scoring │  │   Agent        │
   │ - HTML/TXT    │  │ - Citation Map │  │ - Asymmetry    │
   │ - OCR fallback│  │ - Obligation   │  │   Detector     │
   └───────┬───────┘  │   Tracker      │  └───────┬────────┘
           │          └────────┬───────┘          │
           │                   │                   │
           └───────────────────┼───────────────────┘
                               │
                     ┌─────────▼──────────┐
                     │   LLM Adapter Layer │
                     │  (Provider Agnostic)│
                     └─────────┬──────────┘
                               │
           ┌───────────────────┼──────────────────┐
           │                   │                  │
   ┌───────▼──────┐   ┌────────▼──────┐  ┌───────▼──────┐
   │    Ollama    │   │  OpenAI API   │  │ Anthropic API │
   │  (Default)   │   │  (opt-in)     │  │  (opt-in)     │
   └──────────────┘   └───────────────┘  └───────────────┘
```

## 🛡 Attribution & License

Constructed and Owned by Vecêstá.co. Licensed under the Apache License, Version 2.0.

This software is provided with the belief that legal intelligence should be universally accessible, verifiable, and privately owned by the people who use it — not the corporations that sell it.
