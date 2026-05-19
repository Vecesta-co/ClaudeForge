# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import pytest
from pydantic import ValidationError

from clauseforge.extraction.schemas import ClauseType, ExtractedClause, RiskLevel


def test_extracted_clause_valid():
    clause = ExtractedClause(
        clause_type=ClauseType.INDEMNITY,
        raw_text="Test text",
        normalized_text="Normalized text",
        risk_level=RiskLevel.GREEN,
        risk_score=0.1
    )
    assert clause.clause_type == ClauseType.INDEMNITY


def test_extracted_clause_invalid_enum():
    with pytest.raises(ValidationError):
        ExtractedClause(
            clause_type="INVALID_TYPE",
            raw_text="Test text",
            normalized_text="Normalized text"
        )
