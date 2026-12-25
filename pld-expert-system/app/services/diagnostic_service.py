"""
PLD-EXPERT: Diagnostic Service
Coordinates knowledge base queries, inference engine runs, smart wizard sessions,
and database persistence.
"""

from typing import Any, Dict, List, Optional
from expert_system.models import DiagnosisResult, StationID
from expert_system.knowledge_base import KnowledgeBase
from expert_system.inference_engine import InferenceEngine
from expert_system.smart_wizard import SmartWizard
from expert_system.explanation_engine import ExplanationEngine
from database.db_manager import DatabaseManager


class DiagnosticService:
    def __init__(self, kb: Optional[KnowledgeBase] = None, db: Optional[DatabaseManager] = None):
        self.kb = kb or KnowledgeBase()
        self.db = db or DatabaseManager()
        self.engine = InferenceEngine(self.kb)
        self.wizard = SmartWizard(self.kb)
        self.last_result: Optional[DiagnosisResult] = None
        self.last_facts: Dict[str, Any] = {}

    def start_wizard(self, station: StationID):
        self.wizard.start_session(station)

    def get_next_question(self) -> Optional[Dict[str, Any]]:
        return self.wizard.get_next_question()

    def submit_answer(self, fact_key: str, value: Any):
        self.wizard.record_answer(fact_key, value)

    def run_diagnosis(self, station: Optional[StationID] = None, facts: Optional[Dict[str, Any]] = None, technician: str = "Operator") -> DiagnosisResult:
        target_station = station or self.wizard.current_station or StationID.CONVEYOR
        target_facts = facts if facts is not None else self.wizard.get_facts()

        self.last_facts = target_facts
        self.last_result = self.engine.infer(target_station, target_facts, technician=technician)
        return self.last_result

    def save_last_diagnosis(self) -> int:
        if self.last_result:
            return self.db.save_diagnosis(self.last_result, self.last_facts)
        return -1

    def get_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        return self.db.get_history(limit)

    def get_tickets(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        return self.db.get_tickets(status)

    def update_ticket_status(self, ticket_id: int, new_status: str, action_taken: str = "", notes: str = ""):
        self.db.update_ticket_status(ticket_id, new_status, action_taken, notes)

    def get_kpis(self) -> Dict[str, Any]:
        return self.db.get_stats()
