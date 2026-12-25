"""
PLD-EXPERT: Knowledge Base Inspector View
Allows maintenance and process engineers to inspect, search, and verify expert system rules.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QHeaderView, QLabel,
    QLineEdit, QPushButton, QSplitter, QTableWidget,
    QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget
)
from expert_system.models import StationID
from app.i18n import I18N


class KnowledgeBaseView(QWidget):
    def __init__(self, diagnostic_service, parent=None):
        super().__init__(parent)
        self.service = diagnostic_service
        self.kb = diagnostic_service.kb
        self.displayed_rules = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Header Title
        title_box = QHBoxLayout()
        self.title_lbl = QLabel(f"📚 {I18N.t('nav_kb')}")
        self.title_lbl.setObjectName("sectionHeader")
        title_box.addWidget(self.title_lbl)
        title_box.addStretch()

        self.stats_lbl = QLabel(f"Total Rules: {self.kb.total_rules_count} | Questions: {self.kb.total_questions_count}")
        self.stats_lbl.setStyleSheet("color: #64748B; font-weight: 600; font-size: 12px;")
        title_box.addWidget(self.stats_lbl)
        layout.addLayout(title_box)

        # Filter Bar
        filter_card = QFrame()
        filter_card.setObjectName("mainCard")
        f_layout = QHBoxLayout(filter_card)
        f_layout.setContentsMargins(12, 10, 12, 10)
        f_layout.setSpacing(12)

        f_layout.addWidget(QLabel("Station:"))
        self.station_combo = QComboBox()
        self.station_combo.addItem("ALL STATIONS", None)
        for st in StationID:
            self.station_combo.addItem(st.value, st)
        self.station_combo.currentIndexChanged.connect(self.filter_rules)
        f_layout.addWidget(self.station_combo)

        f_layout.addWidget(QLabel("Search:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filter by Rule ID, Fault, or Fact...")
        self.search_input.textChanged.connect(self.filter_rules)
        f_layout.addWidget(self.search_input)

        layout.addWidget(filter_card)

        # Splitter: Left Table of Rules, Right Rule Inspector Detail
        splitter = QSplitter(Qt.Horizontal)

        # Left: Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Rule ID", "Station", "Fault Code", "Fault Name", "Severity"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.itemSelectionChanged.connect(self.on_rule_selected)
        splitter.addWidget(self.table)

        # Right: Detail Panel
        detail_card = QFrame()
        detail_card.setObjectName("mainCard")
        d_layout = QVBoxLayout(detail_card)
        d_layout.setContentsMargins(14, 14, 14, 14)
        d_layout.setSpacing(10)

        self.detail_title = QLabel("Rule Details & Inference Logic")
        self.detail_title.setObjectName("cardTitle")
        d_layout.addWidget(self.detail_title)

        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setStyleSheet("background-color: #F8FAFC; border: 1px solid #DDE2E8; font-family: monospace; font-size: 12px;")
        d_layout.addWidget(self.detail_text)

        splitter.addWidget(detail_card)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)

        layout.addWidget(splitter)
        self.load_rules_table()

    def load_rules_table(self):
        rules = self.kb.get_all_rules()
        self.display_rules(rules)

    def filter_rules(self):
        selected_station = self.station_combo.currentData()
        search_term = self.search_input.text().strip().lower()

        rules = self.kb.get_all_rules()
        filtered = []
        for r in rules:
            if selected_station and r.station != selected_station:
                continue
            if search_term:
                match = (
                    search_term in r.rule_id.lower() or
                    search_term in r.fault_code.lower() or
                    search_term in r.fault_name_en.lower() or
                    search_term in r.fault_name_ar.lower()
                )
                if not match:
                    continue
            filtered.append(r)
        self.display_rules(filtered)








    def display_rules(self, rules):
        self.table.setRowCount(len(rules))
        self.displayed_rules = rules
        is_ar = I18N.current_lang() == "ar"

        for row, r in enumerate(rules):
            self.table.setItem(row, 0, QTableWidgetItem(r.rule_id))
            self.table.setItem(row, 1, QTableWidgetItem(r.station.value))
            self.table.setItem(row, 2, QTableWidgetItem(r.fault_code))
            fault_name = r.fault_name_ar if is_ar else r.fault_name_en
            self.table.setItem(row, 3, QTableWidgetItem(fault_name))

            sev_item = QTableWidgetItem(r.severity.value)
            sev_item.setForeground(Qt.white)
            sev_item.setBackground(Qt.darkRed if r.severity.value == "CRITICAL" else Qt.darkYellow if r.severity.value == "HIGH" else Qt.darkGreen)
            self.table.setItem(row, 4, sev_item)

        if rules:
            self.table.selectRow(0)




    def on_rule_selected(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows or not self.displayed_rules:
            return
        row = selected_rows[0].row()
        if row >= len(self.displayed_rules):
            return
        r = self.displayed_rules[row]
        is_ar = I18N.current_lang() == "ar"

        # Format engineering rule structure
        cond_lines = "\n".join([f"    • {c.fact_key} {c.operator} {c.expected_value} (Weight: +{c.weight})" for c in r.conditions])
        causes = "\n".join([f"    - {c}" for c in (r.possible_causes_ar if is_ar else r.possible_causes_en)])
        recs = "\n".join([f"    ✓ {rec}" for rec in (r.recommendations_ar if is_ar else r.recommendations_en)])

        text = f"""RULE IDENTIFIER: {r.rule_id}
Station: {r.station.value}
Fault Code: {r.fault_code}
Severity: {r.severity.value}

IF (Antecedent Conditions):
{cond_lines}

THEN (Inference Conclusion):
    ASSERT Fault: {r.fault_name_ar if is_ar else r.fault_name_en}
    DERIVED FACTS: {r.derived_facts}

EXPLANATION:
{r.explanation_ar if is_ar else r.explanation_en}

ROOT CAUSES:
{causes}

ACTION CHECKLIST:
{recs}
"""
        self.detail_text.setPlainText(text)




    def refresh_language(self):
        self.filter_rules()
