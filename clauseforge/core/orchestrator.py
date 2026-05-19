# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import asyncio
import datetime
from pathlib import Path

from clauseforge.core.config import settings
from clauseforge.extraction.citation_mapper import CitationMapper
from clauseforge.extraction.clause_extractor import ClauseExtractor
from clauseforge.extraction.obligation_tracker import ObligationTracker
from clauseforge.extraction.risk_scorer import RiskScorer
from clauseforge.extraction.schemas import AnalysisResult, ExtractedClause
from clauseforge.ingestion.docx_reader import DOCXReader
from clauseforge.ingestion.pdf_reader import PDFReader
from clauseforge.ingestion.text_reader import TextReader
from clauseforge.llm.adapter import get_adapter
from clauseforge.negotiation.counterparty_agent import CounterpartyAgent


class ContractOrchestrator:
    def __init__(self) -> None:
        self.pdf_reader = PDFReader()
        self.docx_reader = DOCXReader()
        self.text_reader = TextReader()
        self.extractor = ClauseExtractor()
        self.risk_scorer = RiskScorer()
        self.citation_mapper = CitationMapper()
        self.obligation_tracker = ObligationTracker()
        self.negotiation_agent = CounterpartyAgent()

    async def analyze(
        self,
        file_path: Path,
        provider_override: str | None = None,
        simulate_negotiation: bool = False
    ) -> AnalysisResult:
        # 1. Ingestion (Offload to thread to avoid blocking event loop)
        extension = file_path.suffix.lower()
        if extension == ".pdf":
            text = await asyncio.to_thread(self.pdf_reader.read, file_path)
        elif extension == ".docx":
            text = await asyncio.to_thread(self.docx_reader.read, file_path)
        else:
            text = await asyncio.to_thread(self.text_reader.read, file_path)

        # 2. LLM Adapter
        provider = provider_override or settings.LLM_PROVIDER
        adapter = get_adapter(provider, settings)

        # 3. Extraction
        clauses = await self.extractor.extract(text, adapter)

        # 4 & 5. Concurrent Risk Scoring and Citation Mapping
        semaphore = asyncio.Semaphore(3)  # Limit concurrent LLM calls

        async def process_clause(clause: ExtractedClause) -> ExtractedClause:
            async with semaphore:
                scored = await self.risk_scorer.score(clause, adapter)
                return self.citation_mapper.map(scored, text)

        scored_clauses = await asyncio.gather(*(process_clause(c) for c in clauses))

        # 5.5 Citation-based Deduplication (Post-Mapping)
        final_clauses = self._deduplicate_by_citation(scored_clauses)

        # 6. Obligation Tracking
        obligations = await self.obligation_tracker.extract(final_clauses, adapter)

        # 7. Negotiation Simulation
        negotiation_points = []
        if simulate_negotiation:
            negotiation_points = await self.negotiation_agent.simulate(final_clauses, adapter)

        # 8. Overall Risk Score
        overall_risk = 0.0
        if final_clauses:
            overall_risk = sum(c.risk_score for c in final_clauses) / len(final_clauses)

        return AnalysisResult(
            document_name=file_path.name,
            analyzed_at=datetime.datetime.now(),
            clauses=final_clauses,
            obligations=obligations,
            negotiation_points=negotiation_points,
            overall_risk_score=overall_risk,
            summary=f"Analysis of {file_path.name} complete with {len(final_clauses)} clauses identified."
        )

    def _deduplicate_by_citation(self, clauses: list[ExtractedClause]) -> list[ExtractedClause]:
        """Merge clauses that have overlapping citation spans."""
        if not clauses:
            return []
        
        # Sort by start character
        sorted_clauses = sorted(clauses, key=lambda x: x.start_char)
        unique_clauses = []
        
        for current in sorted_clauses:
            if not unique_clauses:
                unique_clauses.append(current)
                continue
            
            last = unique_clauses[-1]
            # If same type and overlap, skip (or merge)
            if current.clause_type == last.clause_type and current.start_char < last.end_char:
                # Keep the one with higher risk score as a heuristic, or keep existing
                if current.risk_score > last.risk_score:
                    unique_clauses[-1] = current
                continue
            
            unique_clauses.append(current)
            
        return unique_clauses
