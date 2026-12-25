"""
PLD-EXPERT: Forward Chaining Inference Engine
Performs forward-chaining inference on industrial fault rules, resolves conflicts,
chains intermediate derived facts, and produces structured diagnostic results.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from .models import Condition, DiagnosisResult, EvidenceItem, Rule, Severity, StationID
from .knowledge_base import KnowledgeBase
from .scoring import ScoringEngine


class InferenceEngine:
    def __init__(self, knowledge_base: KnowledgeBase):
        self.kb = knowledge_base
        self.working_memory: Dict[str, Any] = {}
        self.fired_rules: List[Rule] = []

    def infer(
        self,
        station: StationID,
        facts: Dict[str, Any],
        technician: str = "Operator"
    ) -> DiagnosisResult:
        """
        Executes Forward Chaining inference for a given station and facts.
        """
        self.working_memory = dict(facts)
        self.fired_rules = []
        rules = self.kb.get_rules_for_station(station)

        # Multi-pass forward chaining to allow derived facts to trigger subsequent rules
        max_passes = 10
        pass_count = 0
        new_facts_inferred = True

        candidate_evaluations: List[Tuple[Rule, int, int, float, str, List[EvidenceItem], List[str]]] = []

        while new_facts_inferred and pass_count < max_passes:
            new_facts_inferred = False
            pass_count += 1

            for rule in rules:
                if rule in self.fired_rules:
                    continue

                earned_score, max_score, pct, conf_level, evidence, missing = (
                    ScoringEngine.evaluate_rule(rule, self.working_memory)
                )

                # A rule is considered fully matched if all its conditions are met (earned == max and no missing facts)
                if len(missing) == 0 and earned_score == max_score and max_score > 0:
                    self.fired_rules.append(rule)
                    candidate_evaluations.append((rule, earned_score, max_score, pct, conf_level, evidence, missing))

                    # Forward chaining: assert derived facts into working memory
                    if rule.derived_facts:
                        for k, v in rule.derived_facts.items():
                            if k not in self.working_memory:
                                self.working_memory[k] = v
                                new_facts_inferred = True

        # If no 100% matched rules, check for strong partial matches (>= 60%)
        if not candidate_evaluations:
            for rule in rules:
                earned_score, max_score, pct, conf_level, evidence, missing = (
                    ScoringEngine.evaluate_rule(rule, self.working_memory)
                )
                if pct >= 60.0 and earned_score > 0:
                    candidate_evaluations.append((rule, earned_score, max_score, pct, conf_level, evidence, missing))

        # Conflict Resolution
        if candidate_evaluations:
            # Sort candidates by:
            # 1. Match percentage (descending)
            # 2. Number of matched conditions (specificity descending)
            # 3. Severity priority (CRITICAL > HIGH > MEDIUM > LOW)
            # 4. Earned score (descending)
            severity_order = {
                Severity.CRITICAL: 4,
                Severity.HIGH: 3,
                Severity.MEDIUM: 2,
                Severity.LOW: 1
            }

            candidate_evaluations.sort(
                key=lambda item: (
                    item[3],  # pct
                    len([e for e in item[5] if e.is_matched]),  # specificity
                    severity_order.get(item[0].severity, 0),    # severity
                    item[1]   # earned score
                ),
                reverse=True
            )

            winner_rule, earned_score, max_score, pct, conf_level, evidence, missing = candidate_evaluations[0]

            # Aggregate all triggered rule IDs in this inference run
            triggered_ids = [r.rule_id for r in self.fired_rules]
            if winner_rule.rule_id not in triggered_ids:
                triggered_ids.append(winner_rule.rule_id)

            return DiagnosisResult(
                status="DIAGNOSED",
                station=station,
                fault_code=winner_rule.fault_code,
                fault_name_en=winner_rule.fault_name_en,
                fault_name_ar=winner_rule.fault_name_ar,
                severity=winner_rule.severity,
                confidence_level=conf_level,
                confidence_score=earned_score,
                max_score=max_score,
                confidence_percentage=pct,
                triggered_rules=triggered_ids,
                evidence=evidence,
                reasoning_en=winner_rule.explanation_en,
                reasoning_ar=winner_rule.explanation_ar,
                possible_causes_en=winner_rule.possible_causes_en,
                possible_causes_ar=winner_rule.possible_causes_ar,
                recommendations_en=winner_rule.recommendations_en,
                recommendations_ar=winner_rule.recommendations_ar,
                missing_critical_facts=missing,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                technician=technician
            )

        # Fallback when no rule matched
        all_station_questions = self.kb.get_questions_for_station(station)
        unanswered_keys = [
            q["fact_key"] for q in all_station_questions if q["fact_key"] not in self.working_memory
        ]

        return DiagnosisResult(
            status="INSUFFICIENT_EVIDENCE",
            station=station,
            fault_code="FLT-NONE",
            fault_name_en="Insufficient Evidence for Conclusive Diagnosis",
            fault_name_ar="الأدلة المدخلة غير كافية للوصول إلى تشخيص قاطع",
            severity=Severity.LOW,
            confidence_level="LOW",
            confidence_score=0,
            max_score=10,
            confidence_percentage=0.0,
            triggered_rules=[],
            evidence=[],
            reasoning_en="The provided facts do not match any known fault symptom patterns for this station. More sensory observations are required.",
            reasoning_ar="الأعراض والمعلومات المدخلة لا تطابق أياً من أنماط الأعطال المسجلة لهذه المحطة. يلزم تزويد النظام بمعلومات فحص إضافية.",
            possible_causes_en=[
                "Normal operating parameters (No actual breakdown detected)",
                "Intermittent transient sensor glitch",
                "Unreported mechanical symptom or missing diagnostic inputs"
            ],
            possible_causes_ar=[
                "المحطة تعمل ضمن المعايير الطبيعية (لا يوجد عطل مسجل)",
                "خلل عابر ومؤقت في أحد الحساسات",
                "وجود عرض ميكانيكي لم يتم إدخاله أو نقص في أسئلة الفحص"
            ],
            recommendations_en=[
                "1. Verify station power and PLC digital input/output status.",
                "2. Complete all diagnostic questions for this station.",
                "3. Perform manual physical inspection of mechanical moving components."
            ],
            recommendations_ar=[
                "1. تأكد من سلامة التغذية الكهربائية وحالة كروت الـ PLC للمحطة.",
                "2. استكمل الإجابة على جميع أسئلة الفحص الخاصة بهذه المحطة.",
                "3. قم بفحص ميكانيكي يدوي للأجزاء والمحاور المتحركة."
            ],
            missing_critical_facts=unanswered_keys,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            technician=technician
        )
