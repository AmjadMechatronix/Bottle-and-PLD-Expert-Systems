"""
PLD-EXPERT: KPI Metric Stat Card Widget
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout


class StatCard(QFrame):
    def __init__(self, title: str, value: str, icon: str = "📊", accent_color: str = "#38bdf8", parent=None):
        super().__init__(parent)
        self.setObjectName("mainCard")
        self.title_text = title
        self.value_text = value
        self.icon_str = icon
        self.accent_color = accent_color
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet(f"""
            QFrame#mainCard {{
                background-color: #161b22;
                border: 1px solid #30363d;
                border-left: 4px solid {self.accent_color};
                border-radius: 8px;
                padding: 12px;
            }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)

        self.title_lbl = QLabel(self.title_text)
        self.title_lbl.setStyleSheet("color: #8b949e; font-size: 12px; font-weight: 600;")

        self.value_lbl = QLabel(self.value_text)
        self.value_lbl.setStyleSheet("color: #f0f6fc; font-size: 24px; font-weight: bold;")

        info_layout.addWidget(self.title_lbl)
        info_layout.addWidget(self.value_lbl)
        layout.addLayout(info_layout)

        layout.addStretch()

        self.icon_lbl = QLabel(self.icon_str)
        self.icon_lbl.setStyleSheet(f"font-size: 26px; color: {self.accent_color};")
        layout.addWidget(self.icon_lbl, alignment=Qt.AlignVCenter)

    def set_value(self, value: str):
        self.value_lbl.setText(str(value))

    def set_title(self, title: str):
        self.title_lbl.setText(title)
