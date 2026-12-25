"""
PLD-EXPERT: Knowledge Base Manager
Loads, validates, indexes, and queries production line fault diagnostic rules and questions.
"""

import json
import os
from typing import Any, Dict, List, Optional
from .models import Rule, StationID, Severity


class KnowledgeBase:
    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            # Default to the data directory relative to project root
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            data_dir = os.path.join(base_dir, "data")
        self.data_dir = data_dir
        self.rules: List[Rule] = []
        self.rules_by_id: Dict[str, Rule] = {}
        self.rules_by_station: Dict[StationID, List[Rule]] = {s: [] for s in StationID}
        self.questions: List[Dict[str, Any]] = []
        self.questions_by_station: Dict[StationID, List[Dict[str, Any]]] = {s: [] for s in StationID}
        self.scenarios: List[Dict[str, Any]] = []
        self.load_all()

    def load_all(self):
        self.load_rules()
        self.load_questions()
        self.load_scenarios()

    def load_rules(self):
        rules_path = os.path.join(self.data_dir, "rules.json")
        if not os.path.exists(rules_path):
            raise FileNotFoundError(f"Knowledge base rules file not found: {rules_path}")

        with open(rules_path, "r", encoding="utf-8") as f:
            raw_rules = json.load(f)

        self.rules = []
        self.rules_by_id = {}
        self.rules_by_station = {s: [] for s in StationID}

        for r_dict in raw_rules:
            rule = Rule.from_dict(r_dict)
            self.rules.append(rule)
            self.rules_by_id[rule.rule_id] = rule
            if rule.station in self.rules_by_station:
                self.rules_by_station[rule.station].append(rule)

    def load_questions(self):
        q_path = os.path.join(self.data_dir, "questions.json")
        if os.path.exists(q_path):
            with open(q_path, "r", encoding="utf-8") as f:
                self.questions = json.load(f)
            self.questions_by_station = {s: [] for s in StationID}
            for q in self.questions:
                try:
                    station = StationID(q["station"])
                    self.questions_by_station[station].append(q)
                except ValueError:
                    pass

    def load_scenarios(self):
        s_path = os.path.join(self.data_dir, "simulation_scenarios.json")
        if os.path.exists(s_path):
            with open(s_path, "r", encoding="utf-8") as f:
                self.scenarios = json.load(f)

    def get_rules_for_station(self, station: StationID) -> List[Rule]:
        return self.rules_by_station.get(station, [])

    def get_all_rules(self) -> List[Rule]:
        return self.rules

    def get_rule_by_id(self, rule_id: str) -> Optional[Rule]:
        return self.rules_by_id.get(rule_id)

    def get_questions_for_station(self, station: StationID) -> List[Dict[str, Any]]:
        return self.questions_by_station.get(station, [])

    def get_scenarios(self) -> List[Dict[str, Any]]:
        return self.scenarios

    @property
    def total_rules_count(self) -> int:
        return len(self.rules)

    @property
    def total_questions_count(self) -> int:
        return len(self.questions)
