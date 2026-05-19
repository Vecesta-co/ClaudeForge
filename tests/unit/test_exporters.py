# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import datetime
import json

from clauseforge.export.json_exporter import JSONExporter
from clauseforge.export.markdown_exporter import MarkdownExporter
from clauseforge.extraction.schemas import (
    AnalysisResult,
    ClauseType,
    ExtractedClause,
    RiskLevel,
)


def test_json_exporter():
    result = AnalysisResult(
        document_name="test.pdf",
        analyzed_at=datetime.datetime.now(),
        clauses=[],
        obligations=[],
        negotiation_points=[],
        overall_risk_score=0.0,
        summary="Test"
    )
    exporter = JSONExporter()
    output = exporter.export(result)
    data = json.loads(output)
    assert data["document_name"] == "test.pdf"


def test_markdown_exporter():
    result = AnalysisResult(
        document_name="test.pdf",
        analyzed_at=datetime.datetime.now(),
        clauses=[
            ExtractedClause(clause_type=ClauseType.TERMINATION, raw_text="Exit here.", normalized_text="Termination", risk_level=RiskLevel.GREEN, risk_score=0.1)
        ],
        obligations=[],
        negotiation_points=[],
        overall_risk_score=0.1,
        summary="Test summary"
    )
    exporter = MarkdownExporter()
    output = exporter.export(result)
    assert "# Contract Analysis Report: test.pdf" in output
    assert "## Executive Summary" in output
    assert "Exit here." in output
