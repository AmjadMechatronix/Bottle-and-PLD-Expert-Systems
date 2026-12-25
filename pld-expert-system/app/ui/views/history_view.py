"""
PLD-EXPERT: Diagnostic History View
"""

import json
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QHeaderView, QLabel, QMessageBox, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
)
from app.i18n import I18N


class HistoryView(QWidget):
    def __init__(self, diagnostic_service, parent=None):
        super().__init__(parent)
        self.service = diagnostic_service
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        # Header Title & Refresh Button
        top_row = QHBoxLayout()
        self.title_lbl = QLabel(f"📜 {I18N.t('nav_history')}")
        self.title_lbl.setObjectName("sectionHeader")
        top_row.addWidget(self.title_lbl)

        top_row.addStretch()

        self.refresh_btn = QPushButton("🔄 Refresh History" if I18N.get_lang() == "en" else "🔄 تحديث السجل")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.load_history)
        top_row.addWidget(self.refresh_btn)

        layout.addLayout(top_row)

        # History Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Date / Time", "Station", "Diagnosed Fault", "Severity", "Confidence", "Technician"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.cellDoubleClicked.connect(self._on_row_double_clicked)
        layout.addWidget(self.table)

        self.load_history()

    def load_history(self):
        records = self.service.get_history(limit=100)
        self.table.setRowCount(len(records))
        self.current_records = records

        for row, r in enumerate(records):
            id_item = QTableWidgetItem(str(r["id"]))
            time_item = QTableWidgetItem(r["timestamp"])
            st_item = QTableWidgetItem(r["station"])

            fault_name = r["fault_name_ar"] if I18N.get_lang() == "ar" else r["fault_name_en"]
            fault_item = QTableWidgetItem(f"{fault_name} ({r['fault_code']})")

            sev_item = QTableWidgetItem(r["severity"])
            sev_item.setForeground(Qt.red if r["severity"] == "CRITICAL" else (Qt.yellow if r["severity"] == "HIGH" else Qt.green))

            conf_item = QTableWidgetItem(f"{r['confidence_level']} ({r['confidence_score']} pts)")
            tech_item = QTableWidgetItem(r["technician"] or "Operator")

            self.table.setItem(row, 0, id_item)
            self.table.setItem(row, 1, time_item)
            self.table.setItem(row, 2, st_item)
            self.table.setItem(row, 3, fault_item)
            self.table.setItem(row, 4, sev_item)
            self.table.setItem(row, 5, conf_item)
            self.table.setItem(row, 6, tech_item)

    def _on_row_double_clicked(self, row: int, col: int):
        if 0 <= row < len(self.current_records):
            r = self.current_records[row]
            dialog = QDialog(self)
            dialog.setWindowTitle(f"Diagnostic Report Details #{r['id']}")
            dialog.resize(600, 450)
            d_layout = QVBoxLayout(dialog)

            title = QLabel(f"### Diagnosis #{r['id']} - {r['fault_name_en']}")
            d_layout.addWidget(title)

            reason = r["reasoning_ar"] if I18N.get_lang() == "ar" else r["reasoning_en"]
            reason_lbl = QLabel(f"**Engineering Reasoning:**\n{reason}")
            reason_lbl.setWordWrap(True)
            d_layout.addWidget(reason_lbl)

            facts_lbl = QLabel(f"**Recorded Facts:**\n`{r['facts_json']}`")
            facts_lbl.setWordWrap(True)
            d_layout.addWidget(facts_lbl)

            close_btn = QPushButton("Close")
            close_btn.clicked.connect(dialog.accept)
            d_layout.addWidget(close_btn)

            dialog.exec()

    def refresh_language(self):
        self.title_lbl.setText(f"📜 {I18N.t('nav_history')}")
        self.refresh_btn.setText("🔄 Refresh History" if I18N.get_lang() == "en" else "🔄 تحديث السجل")
        self.load_history()
