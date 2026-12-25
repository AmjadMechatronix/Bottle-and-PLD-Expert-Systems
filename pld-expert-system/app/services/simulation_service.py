"""
PLD-EXPERT: Simulation & Demo Service
Manages real-time fault injection, PLC tag updates, and 1-Click evaluation demo runs.
"""

from typing import Any, Dict, List, Optional
from expert_system.models import DiagnosisResult, StationID
from expert_system.knowledge_base import KnowledgeBase
from expert_system.inference_engine import InferenceEngine
from app.plc_interface import SimulatedPLCInterface


class SimulationService:
    def __init__(self, kb: Optional[KnowledgeBase] = None, plc: Optional[SimulatedPLCInterface] = None):
        self.kb = kb or KnowledgeBase()
        self.plc = plc or SimulatedPLCInterface()
        self.engine = InferenceEngine(self.kb)
        self.active_scenario: Optional[Dict[str, Any]] = None

    def get_all_scenarios(self) -> List[Dict[str, Any]]:
        return self.kb.get_scenarios()

    def load_scenario_by_id(self, scenario_id: str) -> Optional[Dict[str, Any]]:
        for scn in self.kb.get_scenarios():
            if scn["scenario_id"] == scenario_id:
                return scn
        return None

    def run_scenario(self, scenario_id: str, technician: str = "SimTech") -> Tuple_Result:
        scn = self.load_scenario_by_id(scenario_id)
        if not scn:
            raise ValueError(f"Scenario {scenario_id} not found.")

        self.active_scenario = scn

        # Update PLC simulated tags
        tags = scn.get("tags", {})
        self.plc.inject_scenario_tags(tags)

        # Run inference
        station = StationID(scn["station"])
        facts = scn.get("facts", {})
        result = self.engine.infer(station, facts, technician=technician)

        return scn, result


# Type alias helper
from typing import Tuple
Tuple_Result = Tuple[Dict[str, Any], DiagnosisResult]
