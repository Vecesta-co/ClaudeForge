# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import datetime
from enum import Enum

from pydantic import BaseModel, Field


class ClauseType(str, Enum):
    INDEMNITY = "INDEMNITY"
    LIABILITY_CAP = "LIABILITY_CAP"
    AUTO_RENEWAL = "AUTO_RENEWAL"
    TERMINATION = "TERMINATION"
    IP_ASSIGNMENT = "IP_ASSIGNMENT"
    JURISDICTION = "JURISDICTION"
    FORCE_MAJEURE = "FORCE_MAJEURE"
    PAYMENT_TERMS = "PAYMENT_TERMS"
    CONFIDENTIALITY = "CONFIDENTIALITY"
    DISPUTE_RESOLUTION = "DISPUTE_RESOLUTION"
    NON_COMPETE = "NON_COMPETE"
    GOVERNING_LAW = "GOVERNING_LAW"
    UNKNOWN = "UNKNOWN"


class RiskLevel(str, Enum):
    RED = "RED"
    AMBER = "AMBER"
    GREEN = "GREEN"
    UNSCORED = "UNSCORED"


class ExtractedClause(BaseModel):
    clause_type: ClauseType
    raw_text: str
    normalized_text: str
    start_char: int = 0
    end_char: int = 0
    page_number: int = 1
    risk_level: RiskLevel = RiskLevel.UNSCORED
    risk_score: float = 0.0
    risk_rationale: str = ""
    citation_path: str = ""


class Obligation(BaseModel):
    description: str
    deadline: datetime.date | None = None
    responsible_party: str
    clause_reference: str
    severity: str = "MEDIUM"


class PartyFavored(str, Enum):
    PARTY_A = "PARTY_A"
    PARTY_B = "PARTY_B"
    NEUTRAL = "NEUTRAL"


class NegotiationPoint(BaseModel):
    clause_reference: str
    party_favored: PartyFavored
    asymmetry_score: float = Field(ge=0, le=1)
    counterparty_argument: str
    suggested_revision: str


class AnalysisResult(BaseModel):
    document_name: str
    analyzed_at: datetime.datetime
    clauses: list[ExtractedClause]
    obligations: list[Obligation]
    negotiation_points: list[NegotiationPoint]
    overall_risk_score: float
    summary: str
