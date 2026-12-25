"""
Unit tests for PLD-EXPERT Scoring & Database
"""

import os
import tempfile
import pytest
from expert_system.knowledge_base import KnowledgeBase
from expert_system.scoring import ScoringEngine
from expert_system.models import StationID, DiagnosisResult, Severity
from database.db_manager import DatabaseManager


def test_scoring_weights():
    kb = KnowledgeBase()
    rule = kb.get_rule_by_id("R-CNV-001")
    assert rule is not None

    # Full match
    facts_full = {
        "conveyor_motor_command": True,
        "motor_current_status": "HIGH",
        "belt_moving": False
    }
    earned, max_s, pct, conf, ev, missing = ScoringEngine.evaluate_rule(rule, facts_full)
    assert earned == max_s
    assert pct == 100.0
    assert conf == "HIGH"
    assert len(missing) == 0

    # Partial contradiction
    facts_contra = {
        "conveyor_motor_command": True,
        "motor_current_status": "LOW",  # Mismatch
        "belt_moving": True             # Mismatch
    }
    earned_c, max_sc, pct_c, conf_c, ev_c, missing_c = ScoringEngine.evaluate_rule(rule, facts_contra)
    assert earned_c < earned
    assert conf_c == "LOW"


def test_database_lifecycle():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        db = DatabaseManager(db_path=db_path)

        dummy_result = DiagnosisResult(
            status="DIAGNOSED",
            station=StationID.CONVEYOR,
            fault_code="FLT-CNV-JAM",
            fault_name_en="Conveyor Jam",
            fault_name_ar="انحشار السير",
            severity=Severity.HIGH,
            confidence_level="HIGH",
            confidence_score=8,
            max_score=8,
            confidence_percentage=100.0,
            triggered_rules=["R-CNV-001"],
            recommendations_en=["1. Clear obstruction", "2. Reset VFD"],
            recommendations_ar=["1. أزل العائق", "2. أعد ضبط القاطع"],
            technician="Tester"
        )

        history_id = db.save_diagnosis(dummy_result, {"conveyor_motor_command": True})
        assert history_id > 0

        history = db.get_history()
        assert len(history) == 1
        assert history[0]["fault_code"] == "FLT-CNV-JAM"

        tickets = db.get_tickets()
        assert len(tickets) == 1
        assert tickets[0]["status"] == "OPEN"

        # Update ticket status
        db.update_ticket_status(tickets[0]["id"], "RESOLVED", action_taken="Cleared broken glass", notes="Operational")
        updated_tickets = db.get_tickets()
        assert updated_tickets[0]["status"] == "RESOLVED"
        assert updated_tickets[0]["action_taken"] == "Cleared broken glass"

        stats = db.get_stats()
        assert stats["total_diagnoses"] == 1
        assert stats["resolved_tickets"] == 1
