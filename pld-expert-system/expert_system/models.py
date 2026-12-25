"""
PLD-EXPERT: Domain Models
Defines data structures for Facts, Conditions, Rules, and Diagnosis Outcomes.
Supports bilingual text representation (English and Arabic).
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

    @property
    def label_en(self) -> str:
        return self.value

    @property
    def label_ar(self) -> str:
        mapping = {
            "LOW": "منخفض",
            "MEDIUM": "متوسط",
            "HIGH": "عالي",
            "CRITICAL": "حرج جداً"
        }
        return mapping.get(self.value, self.value)

    @property
    def color(self) -> str:
        mapping = {
            "LOW": "#10b981",       # Emerald
            "MEDIUM": "#f59e0b",    # Amber
            "HIGH": "#f97316",      # Orange
            "CRITICAL": "#ef4444"   # Red
        }
        return mapping.get(self.value, "#94a3b8")


class StationID(str, Enum):
    FEEDING = "FEEDING"
    CONVEYOR = "CONVEYOR"
    DETECTION = "DETECTION"
    FILLING = "FILLING"
    CAPPING = "CAPPING"
    LABELING = "LABELING"
    VISION = "VISION"
    REJECT = "REJECT"
    SAFETY_PLC = "SAFETY_PLC"

    @property
    def name_en(self) -> str:
        mapping = {
            "FEEDING": "Bottle Feeding",
            "CONVEYOR": "Conveyor Subsystem",
            "DETECTION": "Bottle Detection Sensors",
            "FILLING": "Liquid Filling Station",
            "CAPPING": "Capping Station",
            "LABELING": "Labeling Station",
            "VISION": "Vision Inspection",
            "REJECT": "Reject Mechanism",
            "SAFETY_PLC": "Safety & PLC Control"
        }
        return mapping.get(self.value, self.value)

    @property
    def name_ar(self) -> str:
        mapping = {
            "FEEDING": "تغذية القوارير",
            "CONVEYOR": "خط السير الناقل",
            "DETECTION": "حساسات الكشف والتمييز",
            "FILLING": "محطة التعبئة السائلة",
            "CAPPING": "محطة تركيب الأغطية",
            "LABELING": "محطة وضع الملصقات",
            "VISION": "الفحص البصري الذكي",
            "REJECT": "نظام استبعاد المعيب",
            "SAFETY_PLC": "نظام الأمان والتحكم PLC"
        }
        return mapping.get(self.value, self.value)


@dataclass
class Condition:
    fact_key: str
    operator: str  # "==", "!=", ">", "<", ">=", "<=", "in"
    expected_value: Any
    weight: int = 2  # Strong: 3, Medium: 2, Weak: 1

    def evaluate(self, facts: Dict[str, Any]) -> bool:
        if self.fact_key not in facts:
            return False
        val = facts[self.fact_key]
        op = self.operator
        try:
            if op == "==":
                return val == self.expected_value
            elif op == "!=":
                return val != self.expected_value
            elif op == ">":
                return float(val) > float(self.expected_value)
            elif op == "<":
                return float(val) < float(self.expected_value)
            elif op == ">=":
                return float(val) >= float(self.expected_value)
            elif op == "<=":
                return float(val) <= float(self.expected_value)
            elif op == "in":
                return val in self.expected_value
        except (ValueError, TypeError):
            return False
        return False


@dataclass
class Rule:
    rule_id: str
    station: StationID
    fault_code: str
    fault_name_en: str
    fault_name_ar: str
    severity: Severity
    conditions: List[Condition]
    explanation_en: str
    explanation_ar: str
    possible_causes_en: List[str]
    possible_causes_ar: List[str]
    recommendations_en: List[str]
    recommendations_ar: List[str]
    derived_facts: Dict[str, Any] = field(default_factory=dict)
    contradictions: List[Condition] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Rule":
        conditions = [
            Condition(
                fact_key=c["fact_key"],
                operator=c.get("operator", "=="),
                expected_value=c["expected_value"],
                weight=c.get("weight", 2)
            )
            for c in data.get("conditions", [])
        ]
        contradictions = [
            Condition(
                fact_key=c["fact_key"],
                operator=c.get("operator", "=="),
                expected_value=c["expected_value"],
                weight=c.get("weight", 2)
            )
            for c in data.get("contradictions", [])
        ]
        return cls(
            rule_id=data["rule_id"],
            station=StationID(data["station"]),
            fault_code=data["fault_code"],
            fault_name_en=data["fault_name_en"],
            fault_name_ar=data["fault_name_ar"],
            severity=Severity(data.get("severity", "MEDIUM")),
            conditions=conditions,
            explanation_en=data["explanation_en"],
            explanation_ar=data["explanation_ar"],
            possible_causes_en=data.get("possible_causes_en", []),
            possible_causes_ar=data.get("possible_causes_ar", []),
            recommendations_en=data.get("recommendations_en", []),
            recommendations_ar=data.get("recommendations_ar", []),
            derived_facts=data.get("derived_facts", {}),
            contradictions=contradictions
        )


@dataclass
class EvidenceItem:
    fact_key: str
    description_en: str
    description_ar: str
    actual_value: Any
    is_matched: bool
    weight: int = 2


@dataclass
class DiagnosisResult:
    status: str  # "DIAGNOSED", "INSUFFICIENT_EVIDENCE", "NORMAL"
    station: StationID
    fault_code: Optional[str] = None
    fault_name_en: Optional[str] = None
    fault_name_ar: Optional[str] = None
    severity: Optional[Severity] = None
    confidence_level: str = "HIGH"  # "HIGH", "MEDIUM", "LOW"
    confidence_score: int = 0
    max_score: int = 0
    confidence_percentage: float = 0.0
    triggered_rules: List[str] = field(default_factory=list)
    evidence: List[EvidenceItem] = field(default_factory=list)
    reasoning_en: str = ""
    reasoning_ar: str = ""
    possible_causes_en: List[str] = field(default_factory=list)
    possible_causes_ar: List[str] = field(default_factory=list)
    recommendations_en: List[str] = field(default_factory=list)
    recommendations_ar: List[str] = field(default_factory=list)
    missing_critical_facts: List[str] = field(default_factory=list)
    timestamp: str = ""
    technician: str = "Operator"
