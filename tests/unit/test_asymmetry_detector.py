# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import pytest

from clauseforge.extraction.schemas import NegotiationPoint, PartyFavored
from clauseforge.negotiation.asymmetry_detector import AsymmetryDetector


def test_asymmetry_detector_balanced():
    points = [
        NegotiationPoint(clause_reference="P1", party_favored=PartyFavored.PARTY_A, asymmetry_score=0.5, counterparty_argument="", suggested_revision=""),
        NegotiationPoint(clause_reference="P2", party_favored=PartyFavored.PARTY_B, asymmetry_score=0.5, counterparty_argument="", suggested_revision="")
    ]

    detector = AsymmetryDetector()
    results = detector.detect(points)

    assert results["party_a_bias"] == 0.25
    assert results["party_b_bias"] == 0.25
    assert results["balance_score"] == 1.0


def test_asymmetry_detector_biased():
    points = [
        NegotiationPoint(clause_reference="P1", party_favored=PartyFavored.PARTY_A, asymmetry_score=0.9, counterparty_argument="", suggested_revision=""),
    ]

    detector = AsymmetryDetector()
    results = detector.detect(points)

    assert results["party_a_bias"] == pytest.approx(0.9)
    assert results["party_b_bias"] == pytest.approx(0.0)
    assert results["balance_score"] == pytest.approx(0.1)
