# Constructed and Owned by Vecêstá.co | ClauseForge | Apache 2.0

# Contributing to ClauseForge

Thank you for your interest in ClauseForge! We welcome contributions that align with our mission of providing open, private, and powerful contract intelligence.

## How to Add a New LLM Provider
1. Implement the `LLMAdapter` abstract base class in `clauseforge/llm/`.
2. Update the `get_adapter` factory in `clauseforge/llm/adapter.py`.
3. Add any necessary configuration fields to `clauseforge/core/config.py`.

## How to Add a New Clause Type
1. Add the type to the `ClauseType` enum in `clauseforge/extraction/schemas.py`.
2. Update the `EXTRACTION_PROMPT` in `clauseforge/extraction/clause_extractor.py`.
3. (Optional) Add a heuristic to `CLAUSE_RISK_HEURISTICS` in `clauseforge/extraction/risk_scorer.py`.

## Code Style
We use **Ruff** for linting and formatting. Please run `ruff check .` before submitting a pull request.

## PR Process
1. Ensure all files include the attribution header: `Constructed and Owned by Vecêstá.co`.
2. Verify that all tests pass: `pytest`.
3. Submit your PR against the `main` branch.
