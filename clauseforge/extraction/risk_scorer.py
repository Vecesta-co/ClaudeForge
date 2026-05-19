# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import json
import logging
from typing import Any

from clauseforge.extraction.schemas import ExtractedClause, RiskLevel
from clauseforge.llm.adapter import LLMAdapter

logger = logging.getLogger(__name__)

RISK_SCORING_PROMPT = """Analyze the following contract clause for legal risk. 
Clause Type: {clause_type}
Clause Text: {text}

Rate the risk from 0.0 (No Risk/Standard) to 1.0 (Critical Risk/Highly Unusual).
Provide a short rationale for the score.

Output ONLY a JSON object:
{{
  "analysis_steps": ["step 1 (identify key terms)", "step 2 (compare to standard)"],
  "risk_score": float,
  "risk_level": "RED" | "AMBER" | "GREEN",
  "rationale": "string"
}}
"""

CLAUSE_RISK_HEURISTICS: dict[str, dict[str, Any]] = {
    "unlimited liability": {"risk_score": 0.9, "risk_level": RiskLevel.RED, "rationale": "Unlimited liability is a critical risk factor."},
    "automatic renewal": {"risk_score": 0.5, "risk_level": RiskLevel.AMBER, "rationale": "Auto-renewal can lead to unwanted costs."},
    "net 30": {"risk_score": 0.1, "risk_level": RiskLevel.GREEN, "rationale": "Standard payment terms."},
}


class RiskScorer:
    async def score(self, clause: ExtractedClause, adapter: LLMAdapter) -> ExtractedClause:
        # 1. Check Heuristics
        for keyword, heuristic in CLAUSE_RISK_HEURISTICS.items():
            if keyword in clause.raw_text.lower():
                # If we have a definitive RED or GREEN, we might skip LLM
                if heuristic["risk_level"] in [RiskLevel.RED, RiskLevel.GREEN]:
                    clause.risk_score = heuristic["risk_score"]
                    clause.risk_level = heuristic["risk_level"]
                    clause.risk_rationale = heuristic["rationale"]
                    return clause

                # If AMBER, we proceed to LLM for more detail but could use heuristic as prior
                break

        # 2. LLM Scoring
        prompt = RISK_SCORING_PROMPT.format(
            clause_type=clause.clause_type.value,
            text=clause.raw_text
        )
        response = await adapter.complete(prompt, system="You are a senior legal counsel assessing risk.")

        try:
            data = self._parse_json(response)
            clause.risk_score = min(max(float(data.get("risk_score", 0.0)), 0.0), 1.0)
            clause.risk_level = RiskLevel(data.get("risk_level", "UNSCORED"))
            clause.risk_rationale = data.get("rationale", "")
        except Exception as e:
            logger.error(f"Risk scoring failed: {e}")
            clause.risk_level = RiskLevel.UNSCORED

        return clause

    def _parse_json(self, text: str) -> dict[str, Any]:
        clean_text = text.strip()
        if "```json" in clean_text:
            clean_text = clean_text.split("```json")[1].split("```")[0].strip()
        return json.loads(clean_text)
