# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================


from clauseforge.extraction.schemas import NegotiationPoint, PartyFavored


class AsymmetryDetector:
    def detect(self, negotiation_points: list[NegotiationPoint]) -> dict:
        if not negotiation_points:
            return {
                "party_a_bias": 0.0,
                "party_b_bias": 0.0,
                "balance_score": 1.0,
                "most_asymmetric_clause": "None"
            }

        party_a_scores = [p.asymmetry_score for p in negotiation_points if p.party_favored == PartyFavored.PARTY_A]
        party_b_scores = [p.asymmetry_score for p in negotiation_points if p.party_favored == PartyFavored.PARTY_B]

        party_a_bias = sum(party_a_scores) / len(negotiation_points)
        party_b_bias = sum(party_b_scores) / len(negotiation_points)

        balance_score = 1.0 - abs(party_a_bias - party_b_bias)

        most_asymmetric = max(negotiation_points, key=lambda x: x.asymmetry_score, default=None)

        return {
            "party_a_bias": party_a_bias,
            "party_b_bias": party_b_bias,
            "balance_score": balance_score,
            "most_asymmetric_clause": most_asymmetric.clause_reference if most_asymmetric else "None"
        }
