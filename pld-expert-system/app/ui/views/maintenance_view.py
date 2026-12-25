"""
PLD-EXPERT: Maintenance Tickets & Work Order Tracking View
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QDialog, QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget
)
from app.i18n import I18N


class MaintenanceView(QWidget):
    def __init__(self, diagnostic_service, parent=None):
        super().__init__(parent)
        self.service = diagnostic_service
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        # Header Title & Actions
        top_row = QHBoxLayout()
        self.title_lbl = QLabel(f"🔧 {I18N.t('nav_maintenance')}")
        self.title_lbl.setObjectName("sectionHeader")
        top_row.addWidget(self.title_lbl)

        top_row.addStretch()

        self.filter_combo = QComboBox()
        self.filter_combo.addItem("All Tickets", None)
        self.filter_combo.addItem("OPEN", "OPEN")
        self.filter_combo.addItem("IN_PROGRESS", "IN_PROGRESS")
        self.filter_combo.addItem("RESOLVED", "RESOLVED")
        self.filter_combo.currentIndexChanged.connect(self.load_tickets)
        top_row.addWidget(self.filter_combo)

        self.refresh_btn = QPushButton("🔄 Refresh" if I18N.get_lang() == "en" else "🔄 تحديث")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.load_tickets)
        top_row.addWidget(self.refresh_btn)

        layout.addLayout(top_row)

        # Maintenance Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Ticket #", "Created At", "Station", "Fault", "Severity", "Technician", "Status", "Action Taken"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.cellDoubleClicked.connect(self._on_row_double_clicked)
        layout.addWidget(self.table)

        self.load_tickets()

    def load_tickets(self):
        status_filter = self.filter_combo.currentData()
        tickets = self.service.get_tickets(status=status_filter)
        self.current_tickets = tickets
        self.table.setRowCount(len(tickets))

        for row, t in enumerate(tickets):
            id_item = QTableWidgetItem(f"#{t['id']}")
            date_item = QTableWidgetItem(t["created_at"])
            st_item = QTableWidgetItem(t["station"])
            fault_item = QTableWidgetItem(t["fault_name"])
            sev_item = QTableWidgetItem(t["severity"])

            tech_item = QTableWidgetItem(t["technician"] or "Operator")

            status = t["status"]
            status_item = QTableWidgetItem(status)
            if status == "OPEN":
                status_item.setForeground(Qt.red)
            elif status == "IN_PROGRESS":
                status_item.setForeground(Qt.yellow)
            else:
                status_item.setForeground(Qt.green)

            act_item = QTableWidgetItem(t["action_taken"] or "-")

            self.table.setItem(row, 0, id_item)
            self.table.setItem(row, 1, date_item)
            self.table.setItem(row, 2, st_item)
            self.table.setItem(row, 3, fault_item)
            self.table.setItem(row, 4, sev_item)
            self.table.setItem(row, 5, tech_item)
            self.table.setItem(row, 6, status_item)
            self.table.setItem(row, 7, act_item)

    def _on_row_double_clicked(self, row: int, col: int):
        if 0 <= row < len(self.current_tickets):
            t = self.current_tickets[row]
            self._open_status_dialog(t)

    def _open_status_dialog(self, ticket: dict):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Update Maintenance Ticket #{ticket['id']}")
        dialog.resize(500, 380)
        d_layout = QVBoxLayout(dialog)
        d_layout.setSpacing(12)

        info_lbl = QLabel(f"### Ticket #{ticket['id']} - {ticket['fault_name']} ({ticket['station']})")
        d_layout.addWidget(info_lbl)

        d_layout.addWidget(QLabel("Update Status:"))
        status_box = QComboBox()
        status_box.addItems(["OPEN", "IN_PROGRESS", "RESOLVED"])
        status_box.setCurrentText(ticket["status"])
        d_layout.addWidget(status_box)

        d_layout.addWidget(QLabel("Action Taken / Corrective Maintenance Protocol:"))
        action_edit = QLineEdit(ticket["action_taken"] or "")
        d_layout.addWidget(action_edit)

        d_layout.addWidget(QLabel("Resolution Notes:"))
        notes_edit = QTextEdit(ticket["notes"] or "")
        d_layout.addWidget(notes_edit)

        btn_row = QHBoxLayout()
        save_btn = QPushButton("Save Status")
        save_btn.setObjectName("primaryButton")
        save_btn.clicked.connect(lambda: self._save_ticket_changes(dialog, ticket["id"], status_box.currentText(), action_edit.text(), notes_edit.toPlainText()))
        btn_row.addWidget(save_btn)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        btn_row.addWidget(cancel_btn)

        d_layout.addLayout(btn_row)
        dialog.exec()

    def _save_ticket_changes(self, dialog: QDialog, ticket_id: int, status: str, action: str, notes: str):
        self.service.update_ticket_status(ticket_id, status, action, notes)
        dialog.accept()
        self.load_tickets()
        QMessageBox.information(self, "Updated", f"Ticket #{ticket_id} updated to {status}!")

    def refresh_language(self):
        self.title_lbl.setText(f"🔧 {I18N.t('nav_maintenance')}")
        self.refresh_btn.setText("🔄 Refresh" if I18N.get_lang() == "en" else "🔄 تحديث")
        self.load_tickets()
