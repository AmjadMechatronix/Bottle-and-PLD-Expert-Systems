"""
PLD-EXPERT: Interactive Production Line Visualization View
Displays a SCADA flow diagram of the automated bottling line with interactive node inspection.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget
)
from expert_system.models import StationID
from app.i18n import I18N


class ProductionLineView(QWidget):
    station_selected = Signal(StationID)

    def __init__(self, diagnostic_service, parent=None):
        super().__init__(parent)
        self.service = diagnostic_service
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header Info
        self.header_lbl = QLabel(f"🔄 {I18N.t('nav_line')}")
        self.header_lbl.setObjectName("sectionHeader")
        layout.addWidget(self.header_lbl)

        self.sub_lbl = QLabel(
            "Raw Material (Preforms) ➔ Feeding ➔ Conveyor ➔ Sensor Detection ➔ Liquid Filling ➔ Capping ➔ Labeling ➔ Vision Inspection ➔ Reject System ➔ Good Finished Output"
        )
        self.sub_lbl.setStyleSheet("color: #8b949e; font-size: 12px; margin-bottom: 8px;")
        layout.addWidget(self.sub_lbl)

        # Production Line Flow Flowchart Cards
        flow_container = QFrame()
        flow_container.setObjectName("mainCard")
        flow_layout = QVBoxLayout(flow_container)
        flow_layout.setContentsMargins(20, 20, 20, 20)
        flow_layout.setSpacing(14)

        stages = [
            (StationID.FEEDING, "1. Bottle Feeding & Unscrambling", "1. تغذية وتصنيف القوارير", "📥 Raw bulk bottles feeder chute & rotary table", "RUNNING"),
            (StationID.CONVEYOR, "2. Slat Chain Conveyor Subsystem", "2. سير الناقل الرئيسي", "⚙️ Variable speed motorized drive conveyor tracking", "RUNNING"),
            (StationID.DETECTION, "3. Bottle Detection & Infeed Gates", "3. حساسات كشف ودخول القوارير", "👁️ Photoelectric retro-reflective & proximity indexing", "RUNNING"),
            (StationID.FILLING, "4. Precision Liquid Filling Station", "4. محطة التعبئة السائلة الدقيقة", "🧪 Multi-nozzle bottom-up liquid dosing & tank buffer", "RUNNING"),
            (StationID.CAPPING, "5. Rotary Capping & Sealing Turret", "5. محطة تركيب وبرم الأغطية", "🧴 Vibratory bowl, magnetic hysteresis torque chuck", "RUNNING"),
            (StationID.LABELING, "6. Automatic Wrap-around Labeling", "6. محطة وضع وفرد الملصقات", "🏷️ High-speed peel blade dispenser & optical gap sensor", "RUNNING"),
            (StationID.VISION, "7. Vision Quality Inspection Suite", "7. نظام الفحص البصري الذكي", "📷 High-res GigE camera, strobe ring LED & OCR", "RUNNING"),
            (StationID.REJECT, "8. Pneumatic Reject & Diverter Gate", "8. وحدة استبعاد وفصل المعيب", "🚫 High-speed pneumatic pusher & reject bin barrier", "RUNNING"),
            (StationID.SAFETY_PLC, "9. Safety Relay & PLC Main Panel", "9. كابينة التحكم والأمان PLC", "🛡️ Dual-channel safety circuit & PROFINET bus", "RUNNING"),
        ]

        for i, (station_id, name_en, name_ar, desc, status) in enumerate(stages):
            node_frame = QFrame()
            node_frame.setStyleSheet("""
                QFrame {
                    background-color: #0d1117;
                    border: 1px solid #30363d;
                    border-radius: 8px;
                    padding: 12px;
                }
                QFrame:hover {
                    border: 1px solid #38bdf8;
                    background-color: #161b22;
                }
            """)
            n_layout = QHBoxLayout(node_frame)
            n_layout.setContentsMargins(12, 8, 12, 8)

            title_text = name_ar if I18N.get_lang() == "ar" else name_en
            title_lbl = QLabel(title_text)
            title_lbl.setStyleSheet("font-weight: bold; font-size: 14px; color: #58a6ff;")
            n_layout.addWidget(title_lbl)

            desc_lbl = QLabel(desc)
            desc_lbl.setStyleSheet("color: #8b949e; font-size: 11px;")
            n_layout.addWidget(desc_lbl)

            n_layout.addStretch()

            status_lbl = QLabel(f"● {status}")
            status_lbl.setStyleSheet("""
                color: #10b981;
                background-color: rgba(16, 185, 129, 0.12);
                border: 1px solid #10b981;
                border-radius: 4px;
                padding: 4px 10px;
                font-size: 11px;
                font-weight: bold;
            """)
            n_layout.addWidget(status_lbl)

            btn = QPushButton("Diagnose ⚡" if I18N.get_lang() == "en" else "تشخيص ⚡")
            btn.setObjectName("accentButton")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, s=station_id: self.station_selected.emit(s))
            n_layout.addWidget(btn)

            flow_layout.addWidget(node_frame)

            if i < len(stages) - 1:
                arrow = QLabel("▼  |  Transfer Conveyor Stream")
                arrow.setAlignment(Qt.AlignCenter)
                arrow.setStyleSheet("color: #38bdf8; font-weight: bold; font-size: 12px;")
                flow_layout.addWidget(arrow)

        layout.addWidget(flow_container)
        layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def refresh_language(self):
        self.header_lbl.setText(f"🔄 {I18N.t('nav_line')}")
