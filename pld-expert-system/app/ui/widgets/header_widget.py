"""
PLD-EXPERT: Top Header Bar Widget (Light Premium Industrial)
Displays plant line status, PLC connection, active alarm counter, and language toggle.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
)
from app.i18n import I18N


class HeaderWidget(QFrame):
    language_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("headerBar")
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 8, 16, 8)
        layout.setSpacing(14)

        # Title & Subtitle block
        title_box = QVBoxLayout()
        title_box.setSpacing(2)

        self.title_label = QLabel(I18N.t("app_title"))
        self.title_label.setObjectName("appTitle")

        self.subtitle_label = QLabel(I18N.t("app_subtitle"))
        self.subtitle_label.setObjectName("appSubtitle")

        title_box.addWidget(self.title_label)
        title_box.addWidget(self.subtitle_label)
        layout.addLayout(title_box)

        layout.addStretch()

        # Plant Line Identifier Badge
        self.line_badge = QLabel("LINE A · PACKAGING")
        self.line_badge.setStyleSheet("""
            background-color: #EBF3FB;
            color: #1B5FA8;
            border: 1px solid #BFDBFE;
            border-radius: 4px;
            padding: 4px 10px;
            font-size: 11px;
            font-weight: 700;
        """)
        layout.addWidget(self.line_badge)

        # PLC Heartbeat / Status
        self.plc_badge = QLabel("PLC: CONNECTED (12ms)")
        self.plc_badge.setStyleSheet("""
            background-color: #E6F4EA;
            color: #1A7A4A;
            border: 1px solid #A3D9B5;
            border-radius: 4px;
            padding: 4px 10px;
            font-size: 11px;
            font-weight: 700;
        """)
        layout.addWidget(self.plc_badge)

        # Offline badge
        self.offline_badge = QLabel(f"🔒 {I18N.t('status_mode_offline')}")
        self.offline_badge.setStyleSheet("""
            background-color: #F1F5F9;
            color: #475569;
            border: 1px solid #CBD5E1;
            border-radius: 4px;
            padding: 4px 10px;
            font-size: 11px;
            font-weight: 600;
        """)
        layout.addWidget(self.offline_badge)

        # Active Alarms badge
        self.alarms_badge = QLabel("✓ 0 Alarms")
        self.alarms_badge.setStyleSheet("""
            background-color: #F8FAFC;
            color: #1A7A4A;
            border: 1px solid #CBD5E1;
            border-radius: 4px;
            padding: 4px 10px;
            font-size: 11px;
            font-weight: 700;
        """)
        layout.addWidget(self.alarms_badge)

        # Language Toggle Button
        self.lang_btn = QPushButton(I18N.t("lang_switch_btn"))
        self.lang_btn.setObjectName("langButton")
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.clicked.connect(self._toggle_language)
        layout.addWidget(self.lang_btn)

    def _toggle_language(self):
        I18N.toggle_lang()
        self.refresh_text()
        self.language_changed.emit(I18N.get_lang())

    def update_alarms_count(self, count: int):
        if count > 0:
            self.alarms_badge.setText(f"⚠ {count} {I18N.t('active_alarms')}")
            self.alarms_badge.setStyleSheet("""
                background-color: #FDF2F2;
                color: #C0392B;
                border: 1px solid #F87171;
                border-radius: 4px;
                padding: 4px 10px;
                font-size: 11px;
                font-weight: 700;
            """)
        else:
            self.alarms_badge.setText(f"✓ 0 {I18N.t('active_alarms')}")
            self.alarms_badge.setStyleSheet("""
                background-color: #F8FAFC;
                color: #1A7A4A;
                border: 1px solid #CBD5E1;
                border-radius: 4px;
                padding: 4px 10px;
                font-size: 11px;
                font-weight: 700;
            """)

    def refresh_text(self):
        self.title_label.setText(I18N.t("app_title"))
        self.subtitle_label.setText(I18N.t("app_subtitle"))
        self.offline_badge.setText(f"🔒 {I18N.t('status_mode_offline')}")
        self.lang_btn.setText(I18N.t("lang_switch_btn"))
