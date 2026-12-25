"""
PLD-EXPERT: Professor Evaluation & Live Demo View (1-Click Walkthrough)
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget
)
from expert_system.models import DiagnosisResult
from app.i18n import I18N


class DemoView(QWidget):
    demo_result_selected = Signal(DiagnosisResult)

    DEMO_CASES = [
        ("SCN-01", "Conveyor Mechanical Blockage", "انحشار ميكانيكي بسير الناقل", "⚡ High Motor Current (6.5A) + Belt Stationary ➔ Jammed Bearings"),
        ("SCN-02", "Optical Proximity Sensor Misalignment", "اختلال محاذاة الحساس الضوئي", "⚡ Bottle Physically Present + 24V OK + Sensor LED OFF ➔ Beam Offset"),
        ("SCN-03", "Liquid Filling Buffer Tank Low", "انخفاض مستوى سائل التعبئة", "⚡ Buffer Tank Level Low + Auto Enable Active ➔ Pump Dry Run Protection"),
        ("SCN-04", "Filling Dispensing Nozzle Clog", "انسداد فوهة التعبئة", "⚡ Pump Running + Manifold High Pressure + Flow Restricted ➔ Tip Obstructed"),
        ("SCN-05", "Capping Gravity Chute Depleted", "نفاد الأغطية في مجرى التلقيم", "⚡ Bottle at Indexer + Cap Chute Optical Sensor OFF ➔ Bowl Jam / Empty"),
        ("SCN-06", "Capping Chuck Magnetic Torque Slip", "انزلاق رأس الإغلاق (أغطية غير محكمة)", "⚡ Spindle Running + Applied Torque Low (<1.0 Nm) ➔ Rubber Insert Worn"),
        ("SCN-07", "Label Web Rupture / Reel Empty", "نفاد بكرة الملصقات / انقطاع الشريط", "⚡ Auto Mode Active + Dancer Arm Tension Zero + Fork Sensor OFF"),
        ("SCN-09", "GigE Camera Communication Lost", "انقطاع اتصال الكاميرا بالشبكة", "⚡ Camera 24V Powered + Network Ping Timeout ➔ Ethernet / NIC Fault"),
        ("SCN-10", "Pneumatic Reject Pusher Seizure", "عطل أسطوانة استبعاد المعيب", "⚡ Reject Trigger Active + Defect Passed Downstream ➔ Pusher Piston Seized"),
    ]

    def __init__(self, simulation_service, parent=None):
        super().__init__(parent)
        self.sim_service = simulation_service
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
        layout.setSpacing(14)

        # Header Title
        self.title_lbl = QLabel("🎯 1-Click Evaluation Demo Mode (Academic Defense)")
        self.title_lbl.setObjectName("sectionHeader")
        layout.addWidget(self.title_lbl)

        self.sub_lbl = QLabel(
            "Designed for immediate live demonstration during academic project evaluation. Click any scenario below to instantly generate symptoms, execute forward chaining inference, and view rule-tracing results."
        )
        self.sub_lbl.setWordWrap(True)
        self.sub_lbl.setStyleSheet("color: #8b949e; font-size: 13px; margin-bottom: 8px;")
        layout.addWidget(self.sub_lbl)

        # Demo Cards
        for scn_id, name_en, name_ar, symptom_brief in self.DEMO_CASES:
            card = QFrame()
            card.setObjectName("mainCard")
            c_layout = QHBoxLayout(card)
            c_layout.setContentsMargins(16, 12, 16, 12)
            c_layout.setSpacing(12)

            info = QVBoxLayout()
            name_text = name_ar if I18N.get_lang() == "ar" else name_en
            t_lbl = QLabel(f"[{scn_id}] {name_text}")
            t_lbl.setStyleSheet("font-weight: bold; font-size: 14px; color: #58a6ff;")
            info.addWidget(t_lbl)

            s_lbl = QLabel(symptom_brief)
            s_lbl.setStyleSheet("color: #8b949e; font-size: 11px;")
            info.addWidget(s_lbl)
            c_layout.addLayout(info)

            c_layout.addStretch()

            btn = QPushButton("Run Live Demo ⚡" if I18N.get_lang() == "en" else "تشغيل العرض المباشر ⚡")
            btn.setObjectName("primaryButton")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, s=scn_id: self.run_demo_case(s))
            c_layout.addWidget(btn)

            layout.addWidget(card)

        layout.addStretch()
        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def run_demo_case(self, scn_id: str):
        scn, result = self.sim_service.run_scenario(scn_id, technician="Prof-Evaluator")
        self.demo_result_selected.emit(result)

    def refresh_language(self):
        self.title_lbl.setText("🎯 1-Click Evaluation Demo Mode (Academic Defense)" if I18N.get_lang() == "en" else "🎯 وضع العرض التقديمي السريع (المناقشة الأكاديمية)")
