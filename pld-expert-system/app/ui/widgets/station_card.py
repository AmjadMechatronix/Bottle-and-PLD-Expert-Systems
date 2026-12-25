"""
PLD-EXPERT: Production Line Station Card Widget
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout
)
from expert_system.models import StationID
from app.i18n import I18N


class StationCard(QFrame):
    diagnose_requested = Signal(StationID)

    STATUS_COLORS = {
        "RUNNING": ("#10b981", "rgba(16, 185, 129, 0.15)"),
        "WARNING": ("#f59e0b", "rgba(245, 158, 11, 0.15)"),
        "FAULT": ("#ef4444", "rgba(239, 68, 68, 0.2)"),
        "OFFLINE": ("#8b949e", "rgba(139, 148, 158, 0.15)"),
    }

    STATION_ICONS = {
        StationID.FEEDING: "📥",
        StationID.CONVEYOR: "⚙️",
        StationID.DETECTION: "👁️",
        StationID.FILLING: "🧪",
        StationID.CAPPING: "🧴",
        StationID.LABELING: "🏷️",
        StationID.VISION: "📷",
        StationID.REJECT: "🚫",
        StationID.SAFETY_PLC: "🛡️",
    }

    def __init__(self, station: StationID, status: str = "RUNNING", parent=None):
        super().__init__(parent)
        self.station = station
        self.status = status
        self.setObjectName("stationCard")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Header: Icon + Name + Status Badge
        top_layout = QHBoxLayout()
        icon_str = self.STATION_ICONS.get(self.station, "🏭")
        self.icon_lbl = QLabel(icon_str)
        self.icon_lbl.setStyleSheet("font-size: 20px;")
        top_layout.addWidget(self.icon_lbl)

        name_text = self.station.name_ar if I18N.get_lang() == "ar" else self.station.name_en
        self.name_lbl = QLabel(name_text)
        self.name_lbl.setStyleSheet("font-weight: bold; font-size: 14px; color: #f0f6fc;")
        top_layout.addWidget(self.name_lbl)

        top_layout.addStretch()

        self.badge_lbl = QLabel(self.status)
        self.badge_lbl.setObjectName("badgeText")
        self._update_badge_style()
        top_layout.addWidget(self.badge_lbl)

        layout.addLayout(top_layout)

        # Description / Tags brief
        self.desc_lbl = QLabel(f"Station Tag: {self.station.value}")
        self.desc_lbl.setStyleSheet("color: #8b949e; font-size: 11px;")
        layout.addWidget(self.desc_lbl)

        # Action Button
        btn_text = "تشخيص المحطة ⚡" if I18N.get_lang() == "ar" else "Diagnose Station ⚡"
        self.diag_btn = QPushButton(btn_text)
        self.diag_btn.setCursor(Qt.PointingHandCursor)
        self.diag_btn.clicked.connect(lambda: self.diagnose_requested.emit(self.station))
        layout.addWidget(self.diag_btn)

    def _update_badge_style(self):
        fg, bg = self.STATUS_COLORS.get(self.status, ("#8b949e", "rgba(139, 148, 158, 0.15)"))
        self.badge_lbl.setText(self.status)
        self.badge_lbl.setStyleSheet(f"""
            color: {fg};
            background-color: {bg};
            border: 1px solid {fg};
            border-radius: 4px;
            padding: 2px 8px;
            font-size: 11px;
            font-weight: bold;
        """)

    def set_status(self, new_status: str):
        self.status = new_status
        self._update_badge_style()

    def refresh_text(self):
        name_text = self.station.name_ar if I18N.get_lang() == "ar" else self.station.name_en
        self.name_lbl.setText(name_text)
        btn_text = "تشخيص المحطة ⚡" if I18N.get_lang() == "ar" else "Diagnose Station ⚡"
        self.diag_btn.setText(btn_text)
