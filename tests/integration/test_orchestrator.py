# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================


import pytest

from clauseforge.core.orchestrator import ContractOrchestrator


@pytest.mark.asyncio
async def test_orchestrator_analyze(tmp_path, sample_contract_text, mock_adapter, monkeypatch):
    # Mock LLM calls to return specific JSON
    mock_adapter.complete.side_effect = [
        '{"parties": ["Company A", "Employee B"], "defined_terms": {}}', # Global Context Extraction
        '[{"clause_type": "TERMINATION", "raw_text": "This agreement may be terminated by either party with 30 days notice.", "normalized_text": "30-day notice for termination"}]', # Extraction
        '{"analysis_steps": ["Analyzed terms"], "risk_score": 0.3, "risk_level": "AMBER", "rationale": "Notice period is standard but needs review."}', # Risk Scoring
        '[]' # Obligation Extraction
    ]

    # Mock the adapter factory
    monkeypatch.setattr("clauseforge.core.orchestrator.get_adapter", lambda p, c: mock_adapter)

    file_path = tmp_path / "test.txt"
    file_path.write_text(sample_contract_text)

    orchestrator = ContractOrchestrator()
    result = await orchestrator.analyze(file_path)

    assert result.document_name == "test.txt"
    assert len(result.clauses) == 1
    assert result.clauses[0].clause_type == "TERMINATION"
    assert result.overall_risk_score == 0.3
