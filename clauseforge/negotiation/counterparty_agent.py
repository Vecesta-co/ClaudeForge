# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import json
import logging

from clauseforge.extraction.schemas import (
    ExtractedClause,
    NegotiationPoint,
    PartyFavored,
    RiskLevel,
)
from clauseforge.llm.adapter import LLMAdapter

logger = logging.getLogger(__name__)

COUNTERPARTY_PROMPT = """You are a senior lawyer representing {representing_party}.
Review the following high-risk clause and propose a counter-argument and a revised version that protects your client's interests.

Clause Type: {clause_type}
Original Text: {text}

Output ONLY a JSON object:
{{
  "party_favored": "PARTY_A" | "PARTY_B" | "NEUTRAL",
  "asymmetry_score": float (0.0 to 1.0),
  "counterparty_argument": "string",
  "suggested_revision": "string"
}}
"""

REVIEWER_PROMPT = """You are an objective Senior Legal Auditor. Review a proposed revision to ensure it does NOT hallucinate facts or alter core business terms (e.g. price, duration).
Original Clause: {original_text}
Proposed Revision: {revision_text}

Output ONLY a JSON object:
{{
  "approved": true | false,
  "feedback": "string"
}}
"""


class CounterpartyAgent:
    async def simulate(
        self,
        clauses: list[ExtractedClause],
        adapter: LLMAdapter,
        representing_party: str = "Party B"
    ) -> list[NegotiationPoint]:
        # Filter for high risk clauses
        targets = [c for c in clauses if c.risk_level in [RiskLevel.RED, RiskLevel.AMBER]]

        results = []
        for clause in targets:
            prompt = COUNTERPARTY_PROMPT.format(
                representing_party=representing_party,
                clause_type=clause.clause_type.value,
                text=clause.raw_text
            )
            response = await adapter.complete(prompt, system="You are an adversarial legal negotiator.")

            try:
                data = self._parse_json(response)
                proposed_revision = data.get("suggested_revision", "")

                # Critic Agent Review
                if proposed_revision:
                    reviewer_prompt = REVIEWER_PROMPT.format(
                        original_text=clause.raw_text,
                        revision_text=proposed_revision
                    )
                    review_response = await adapter.complete(reviewer_prompt, system="You audit legal revisions.")
                    review_data = self._parse_json(review_response)
                    
                    if not review_data.get("approved", True):
                        logger.info(f"Reviewer rejected revision: {review_data.get('feedback')}")
                        # Provide a fallback or append the critic feedback
                        proposed_revision = f"[REJECTED BY AUDITOR: {review_data.get('feedback')}] " + proposed_revision

                results.append(NegotiationPoint(
                    clause_reference=clause.citation_path,
                    party_favored=PartyFavored(data.get("party_favored", "NEUTRAL")),
                    asymmetry_score=float(data.get("asymmetry_score", 0.5)),
                    counterparty_argument=data.get("counterparty_argument", ""),
                    suggested_revision=proposed_revision
                ))
            except Exception as e:
                logger.error(f"Negotiation simulation failed for clause: {e}")

        return results

    def _parse_json(self, text: str) -> dict:
        clean_text = text.strip()
        if "```json" in clean_text:
            clean_text = clean_text.split("```json")[1].split("```")[0].strip()
        return json.loads(clean_text)
