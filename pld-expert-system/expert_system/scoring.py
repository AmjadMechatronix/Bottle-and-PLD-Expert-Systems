"""
PLD-EXPERT: Transparent Evidence Scoring Engine
Calculates rule confidence based on weighted condition matches without arbitrary numbers.
Evidence weights:
  - Strong evidence (+3)
  - Medium evidence (+2)
  - Weak evidence (+1)
  - Contradiction (-2)
"""

from typing import Any, Dict, List, Tuple
from .models import Condition, EvidenceItem, Rule


class ScoringEngine:
    STRONG_WEIGHT = 3
    MEDIUM_WEIGHT = 2
    WEAK_WEIGHT = 1
    CONTRADICTION_PENALTY = -2

    @classmethod
    def evaluate_rule(
        cls, rule: Rule, facts: Dict[str, Any]
    ) -> Tuple[int, int, float, str, List[EvidenceItem], List[str]]:
        """
        Evaluates a rule against known facts.
        Returns:
            (earned_score, max_possible_score, match_percentage, confidence_level, evidence_list, missing_facts)
        """
        earned_score = 0
        max_possible_score = 0
        evidence_list: List[EvidenceItem] = []
        missing_facts: List[str] = []

        for condition in rule.conditions:
            weight = condition.weight
            max_possible_score += weight

            if condition.fact_key not in facts:
                missing_facts.append(condition.fact_key)
                continue

            actual_val = facts[condition.fact_key]
            is_match = condition.evaluate(facts)

            # Generate bilingual descriptions for evidence trail
            desc_en = f"{condition.fact_key} {condition.operator} {condition.expected_value}"
            desc_ar = f"المتغير {condition.fact_key} {condition.operator} {condition.expected_value}"

            evidence_item = EvidenceItem(
                fact_key=condition.fact_key,
                description_en=desc_en,
                description_ar=desc_ar,
                actual_value=actual_val,
                is_matched=is_match,
                weight=weight
            )
            evidence_list.append(evidence_item)

            if is_match:
                earned_score += weight
            else:
                # Penalty for conflicting evidence
                earned_score += cls.CONTRADICTION_PENALTY

        # Evaluate explicit contradictions
        for contra in rule.contradictions:
            if contra.fact_key in facts and contra.evaluate(facts):
                earned_score += cls.CONTRADICTION_PENALTY * 2

        if max_possible_score > 0:
            percentage = max(0.0, min(100.0, (earned_score / max_possible_score) * 100))
        else:
            percentage = 0.0

        # Determine Confidence Level
        if percentage >= 85.0 and len(missing_facts) == 0:
            confidence_level = "HIGH"
        elif percentage >= 60.0:
            confidence_level = "MEDIUM"
        else:
            confidence_level = "LOW"

        return earned_score, max_possible_score, percentage, confidence_level, evidence_list, missing_facts
