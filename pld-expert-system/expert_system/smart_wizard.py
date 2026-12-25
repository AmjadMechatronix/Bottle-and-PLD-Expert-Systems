"""
PLD-EXPERT: Smart Questioning Wizard
Manages questionnaire flow, branching logic, and question relevance filtering.
"""

from typing import Any, Dict, List, Optional, Tuple
from .models import Condition, StationID
from .knowledge_base import KnowledgeBase


class SmartWizard:
    def __init__(self, knowledge_base: KnowledgeBase):
        self.kb = knowledge_base
        self.current_station: Optional[StationID] = None
        self.answers: Dict[str, Any] = {}
        self.question_sequence: List[Dict[str, Any]] = []
        self.current_index: int = 0

    def start_session(self, station: StationID):
        self.current_station = station
        self.answers = {}
        self.current_index = 0
        self.question_sequence = self.kb.get_questions_for_station(station)

    def is_question_relevant(self, question: Dict[str, Any]) -> bool:
        """
        Determines whether a question is relevant given currently known answers.
        """
        relevance_conditions = question.get("relevance_conditions", [])
        if not relevance_conditions:
            return True

        for rc in relevance_conditions:
            cond = Condition(
                fact_key=rc["fact_key"],
                operator=rc.get("operator", "=="),
                expected_value=rc["expected_value"]
            )
            if not cond.evaluate(self.answers):
                return False
        return True

    def get_next_question(self) -> Optional[Dict[str, Any]]:
        """
        Returns the next relevant question or None if questionnaire is complete.
        """
        while self.current_index < len(self.question_sequence):
            q = self.question_sequence[self.current_index]
            fact_key = q["fact_key"]

            # If already answered, skip
            if fact_key in self.answers:
                self.current_index += 1
                continue

            # If not relevant based on previous answers, skip and record as not applicable
            if not self.is_question_relevant(q):
                self.current_index += 1
                continue

            return q

        return None

    def record_answer(self, fact_key: str, value: Any):
        self.answers[fact_key] = value
        self.current_index += 1

    def get_progress(self) -> Tuple[int, int]:
        """
        Returns (answered_count, estimated_relevant_total).
        """
        relevant_questions = [
            q for q in self.question_sequence if self.is_question_relevant(q) or q["fact_key"] in self.answers
        ]
        answered_count = len([q for q in relevant_questions if q["fact_key"] in self.answers])
        return answered_count, max(1, len(relevant_questions))

    def get_facts(self) -> Dict[str, Any]:
        return dict(self.answers)
