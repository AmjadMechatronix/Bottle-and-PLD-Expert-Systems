"""
Unit tests for PLD-EXPERT Forward Chaining Inference Engine
"""

import pytest
from expert_system.knowledge_base import KnowledgeBase
from expert_system.inference_engine import InferenceEngine
from expert_system.models import StationID, Severity


@pytest.fixture
def engine():
    kb = KnowledgeBase()
    return InferenceEngine(kb)


def test_conveyor_blockage_diagnosis(engine):
    facts = {
        "conveyor_motor_command": True,
        "motor_current_status": "HIGH",
        "belt_moving": False
    }
    result = engine.infer(StationID.CONVEYOR, facts)
    assert result.status == "DIAGNOSED"
    assert result.fault_code == "FLT-CNV-JAM"
    assert "R-CNV-001" in result.triggered_rules
    assert result.severity == Severity.HIGH
    assert result.confidence_level == "HIGH"
    assert len(result.evidence) >= 3


def test_sensor_misalignment_diagnosis(engine):
    facts = {
        "sensor_power_voltage": "NORMAL",
        "sensor_led_indicator": False,
        "bottle_physically_present": True,
        "plc_input_active": False
    }
    result = engine.infer(StationID.DETECTION, facts)
    assert result.status == "DIAGNOSED"
    assert result.fault_code == "FLT-SEN-OPT-ALIGN"
    assert "R-SEN-001" in result.triggered_rules


def test_filling_low_tank_diagnosis(engine):
    facts = {
        "filling_station_active": True,
        "tank_liquid_level": "LOW",
        "filling_pump_running": False
    }
    result = engine.infer(StationID.FILLING, facts)
    assert result.status == "DIAGNOSED"
    assert result.fault_code == "FLT-FIL-LOW-TANK"
    assert "R-FIL-001" in result.triggered_rules


def test_capping_chute_empty_diagnosis(engine):
    facts = {
        "capping_station_active": True,
        "cap_present_in_chute": False,
        "bottle_under_capper": True
    }
    result = engine.infer(StationID.CAPPING, facts)
    assert result.status == "DIAGNOSED"
    assert result.fault_code == "FLT-CAP-EMPTY-CHUTE"


def test_vision_camera_comm_lost(engine):
    facts = {
        "vision_system_enabled": True,
        "camera_power_ok": True,
        "camera_communication_active": False
    }
    result = engine.infer(StationID.VISION, facts)
    assert result.status == "DIAGNOSED"
    assert result.fault_code == "FLT-VIS-CAM-COMM-LOST"


def test_reject_cylinder_seized(engine):
    facts = {
        "reject_trigger_command": True,
        "reject_piston_extended_sensor": False,
        "defective_bottle_left_line": False
    }
    result = engine.infer(StationID.REJECT, facts)
    assert result.status == "DIAGNOSED"
    assert result.fault_code == "FLT-REJ-CYLINDER-SEIZED"
    assert result.severity == Severity.CRITICAL


def test_insufficient_evidence_fallback(engine):
    facts = {
        "conveyor_motor_command": False
    }
    result = engine.infer(StationID.CONVEYOR, facts)
    assert result.status == "INSUFFICIENT_EVIDENCE"
    assert result.fault_code == "FLT-NONE"
    assert result.confidence_level == "LOW"
    assert len(result.missing_critical_facts) > 0
