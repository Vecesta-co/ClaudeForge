# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

from clauseforge.extraction.citation_mapper import CitationMapper
from clauseforge.extraction.schemas import ClauseType, ExtractedClause


def test_citation_mapper():
    text = "[PAGE 1]\nIntro text.\n\n[PAGE 2]\nSection 1. This is a termination clause."
    clause = ExtractedClause(
        clause_type=ClauseType.TERMINATION,
        raw_text="This is a termination clause.",
        normalized_text="Termination details"
    )

    mapper = CitationMapper()
    mapped = mapper.map(clause, text)

    assert "Page 2" in mapped.citation_path
    assert "¶2" in mapped.citation_path  # [PAGE 1], Intro, [PAGE 2] -> 2 paragraphs before/at
