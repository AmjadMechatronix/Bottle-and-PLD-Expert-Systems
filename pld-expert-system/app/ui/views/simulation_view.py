"""
PLD-EXPERT: Industrial Fault Scenario Simulation View
"""

from typing import Dict, Any
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QHeaderView, QLabel, QPushButton,
    QScrollArea, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
)
from expert_system.models import DiagnosisResult
from app.i18n import I18N


class SimulationView(QWidget):
    simulation_executed = Signal(DiagnosisResult)

    def __init__(self, simulation_service, parent=None):
        super().__init__(parent)
        self.sim_service = simulation_service
        self.scenarios = self.sim_service.get_all_scenarios()
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)

        # Header Title
        self.title_lbl = QLabel(f"🧪 {I18N.t('sim_title')}")
        self.title_lbl.setObjectName("sectionHeader")
        main_layout.addWidget(self.title_lbl)

        self.sub_lbl = QLabel(I18N.t("sim_subtitle"))
        self.sub_lbl.setStyleSheet("color: #8b949e; font-size: 12px;")
        main_layout.addWidget(self.sub_lbl)

        # Scenario Selector Card
        select_card = QFrame()
        select_card.setObjectName("mainCard")
        sc_layout = QVBoxLayout(select_card)
        sc_layout.setContentsMargins(18, 16, 18, 16)
        sc_layout.setSpacing(12)

        prompt_lbl = QLabel("Select Industrial Fault Scenario:")
        prompt_lbl.setStyleSheet("font-weight: bold; color: #f0f6fc; font-size: 13px;")
        sc_layout.addWidget(prompt_lbl)

        self.scenario_combo = QComboBox()
        self.scenario_combo.setStyleSheet("font-size: 14px; padding: 8px;")
        for scn in self.scenarios:
            name = scn["name_ar"] if I18N.get_lang() == "ar" else scn["name_en"]
            self.scenario_combo.addItem(f"[{scn['scenario_id']}] {name} ({scn['station']})", scn["scenario_id"])
        self.scenario_combo.currentIndexChanged.connect(self._on_scenario_changed)
        sc_layout.addWidget(self.scenario_combo)

        self.desc_box = QLabel()
        self.desc_box.setWordWrap(True)
        self.desc_box.setStyleSheet("color: #e6edf3; background-color: #0d1117; padding: 10px; border-radius: 6px; border: 1px solid #30363d;")
        sc_layout.addWidget(self.desc_box)

        # Run Button
        self.run_btn = QPushButton(f"⚡ {I18N.t('btn_inject_run')}")
        self.run_btn.setObjectName("primaryButton")
        self.run_btn.setCursor(Qt.PointingHandCursor)
        self.run_btn.clicked.connect(self.run_simulation)
        sc_layout.addWidget(self.run_btn)

        main_layout.addWidget(select_card)

        # Live Industrial PLC Tag Viewer
        tags_header = QLabel(f"📡 {I18N.t('tags_view_title')}")
        tags_header.setObjectName("cardTitle")
        main_layout.addWidget(tags_header)

        self.tag_table = QTableWidget()
        self.tag_table.setColumnCount(5)
        self.tag_table.setHorizontalHeaderLabels(["Tag Name", "PLC Address", "Data Type", "Current Value", "Unit / Engineering Description"])
        self.tag_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tag_table.setAlternatingRowColors(True)
        main_layout.addWidget(self.tag_table)

        self._on_scenario_changed(0)
        self._refresh_tag_table()

    def _on_scenario_changed(self, index: int):
        if 0 <= index < len(self.scenarios):
            scn = self.scenarios[index]
            desc = scn["description_ar"] if I18N.get_lang() == "ar" else scn["description_en"]
            self.desc_box.setText(f"📝 {desc}")

    def _refresh_tag_table(self):
        tags = self.sim_service.plc.get_all_tags()
        self.tag_table.setRowCount(len(tags))
        for row, (name, tag) in enumerate(tags.items()):
            item_name = QTableWidgetItem(name)
            item_addr = QTableWidgetItem(tag.address or "-")
            item_type = QTableWidgetItem(tag.data_type.value)
            item_val = QTableWidgetItem(str(tag.value))
            item_val.setForeground(Qt.green if str(tag.value) in ["True", "NORMAL", "PASS"] else (Qt.red if str(tag.value) in ["False", "HIGH", "FAIL", "LOW_TORQUE"] else Qt.white))

            desc = tag.description_ar if I18N.get_lang() == "ar" else tag.description_en
            unit_str = f" [{tag.unit}]" if tag.unit else ""
            item_desc = QTableWidgetItem(f"{desc}{unit_str}")

            self.tag_table.setItem(row, 0, item_name)
            self.tag_table.setItem(row, 1, item_addr)
            self.tag_table.setItem(row, 2, item_type)
            self.tag_table.setItem(row, 3, item_val)
            self.tag_table.setItem(row, 4, item_desc)

    def run_simulation(self):
        scn_id = self.scenario_combo.currentData()
        if scn_id:
            scn, result = self.sim_service.run_scenario(scn_id)
            self._refresh_tag_table()
            self.simulation_executed.emit(result)

    def refresh_language(self):
        self.title_lbl.setText(f"🧪 {I18N.t('sim_title')}")
        self.sub_lbl.setText(I18N.t("sim_subtitle"))
        self.run_btn.setText(f"⚡ {I18N.t('btn_inject_run')}")
        curr_idx = self.scenario_combo.currentIndex()
        self.scenario_combo.clear()
        for scn in self.scenarios:
            name = scn["name_ar"] if I18N.get_lang() == "ar" else scn["name_en"]
            self.scenario_combo.addItem(f"[{scn['scenario_id']}] {name} ({scn['station']})", scn["scenario_id"])
        self.scenario_combo.setCurrentIndex(curr_idx)
        self._refresh_tag_table()
