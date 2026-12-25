"""
Unit tests for PLD-EXPERT Knowledge Base
"""

import pytest
from expert_system.knowledge_base import KnowledgeBase
from expert_system.models import StationID, Severity


def test_knowledge_base_loading():
    kb = KnowledgeBase()
    assert kb.total_rules_count >= 15
    assert kb.total_questions_count >= 15

    for rule in kb.get_all_rules():
        assert rule.rule_id.startswith("R-")
        assert rule.station in StationID
        assert rule.severity in Severity
        assert len(rule.conditions) > 0
        assert rule.explanation_en != ""
        assert rule.explanation_ar != ""
        assert len(rule.recommendations_en) > 0
        assert len(rule.recommendations_ar) > 0


def test_station_rules_filtering():
    kb = KnowledgeBase()
    conveyor_rules = kb.get_rules_for_station(StationID.CONVEYOR)
    assert len(conveyor_rules) > 0
    for r in conveyor_rules:
        assert r.station == StationID.CONVEYOR


def test_questions_loading():
    kb = KnowledgeBase()
    conveyor_qs = kb.get_questions_for_station(StationID.CONVEYOR)
    assert len(conveyor_qs) > 0
    for q in conveyor_qs:
        assert "fact_key" in q
        assert "text_en" in q
        assert "text_ar" in q
