# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import json
import logging

import dateparser

from clauseforge.extraction.schemas import ClauseType, ExtractedClause, Obligation
from clauseforge.llm.adapter import LLMAdapter

logger = logging.getLogger(__name__)

OBLIGATION_PROMPT = """Extract specific legal obligations from the following clauses. 
Focus on payment deadlines, notice periods, and performance requirements.

Clauses:
{clauses_json}

For each obligation, provide:
1. description: What must be done?
2. deadline: A date or relative timeframe (e.g. "within 30 days of execution")
3. responsible_party: Who must perform it?
4. severity: LOW, MEDIUM, or HIGH

Output ONLY a JSON array of objects.
JSON:"""


class ObligationTracker:
    async def extract(self, clauses: list[ExtractedClause], adapter: LLMAdapter) -> list[Obligation]:
        # Filter for relevant clauses
        relevant_types = {
            ClauseType.PAYMENT_TERMS,
            ClauseType.TERMINATION,
            ClauseType.AUTO_RENEWAL,
            ClauseType.FORCE_MAJEURE
        }
        target_clauses = [c for c in clauses if c.clause_type in relevant_types]

        if not target_clauses:
            return []

        clauses_data = [{"type": c.clause_type, "text": c.raw_text} for c in target_clauses]
        prompt = OBLIGATION_PROMPT.format(clauses_json=json.dumps(clauses_data))

        response = await adapter.complete(prompt, system="You are a legal operations analyst.")

        try:
            raw_obligations = self._parse_json(response)
            obligations = []
            for item in raw_obligations:
                # Normalize date
                deadline_str = item.get("deadline")
                deadline_date = None
                if deadline_str:
                    deadline_date = dateparser.parse(
                        deadline_str,
                        settings={'PREFER_DATES_FROM': 'future'}
                    )
                    if deadline_date:
                        deadline_date = deadline_date.date()

                obligations.append(Obligation(
                    description=item.get("description", ""),
                    deadline=deadline_date,
                    responsible_party=item.get("responsible_party", "Unknown"),
                    clause_reference=item.get("description", "")[:50],
                    severity=item.get("severity", "MEDIUM")
                ))
            return obligations
        except Exception as e:
            logger.error(f"Obligation extraction failed: {e}")
            return []

    def _parse_json(self, text: str) -> list[dict]:
        clean_text = text.strip()
        if "```json" in clean_text:
            clean_text = clean_text.split("```json")[1].split("```")[0].strip()
        return json.loads(clean_text)
