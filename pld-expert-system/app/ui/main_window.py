"""
PLD-EXPERT: Main Application Window
Coordinates structured sidebar navigation, stacked view pages, header updates, and language toggling.
"""

from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget,
    QVBoxLayout, QWidget
)
from expert_system.models import DiagnosisResult, StationID
from app.services.diagnostic_service import DiagnosticService
from app.services.simulation_service import SimulationService
from app.ui.widgets.header_widget import HeaderWidget
from app.ui.views.dashboard_view import DashboardView
from app.ui.views.line_view import ProductionLineView
from app.ui.views.wizard_view import WizardView
from app.ui.views.result_view import ResultView
from app.ui.views.simulation_view import SimulationView
from app.ui.views.demo_view import DemoView
from app.ui.views.history_view import HistoryView
from app.ui.views.maintenance_view import MaintenanceView
from app.ui.views.knowledge_base_view import KnowledgeBaseView
from app.ui.styles import LIGHT_INDUSTRIAL_QSS
from app.i18n import I18N


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PLD-EXPERT | Production Line Diagnostic & Maintenance Expert System")
        self.resize(1280, 800)
        self.setMinimumSize(1024, 700)

        # Apply Light Industrial QSS
        self.setStyleSheet(LIGHT_INDUSTRIAL_QSS)

        # Instantiate Services
        self.diag_service = DiagnosticService()
        self.sim_service = SimulationService(kb=self.diag_service.kb)

        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Top Header Bar
        self.header = HeaderWidget()
        self.header.language_changed.connect(self.on_language_changed)
        root_layout.addWidget(self.header)

        # Body Layout: Sidebar + Stacked Views
        body_layout = QHBoxLayout()
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        # Sidebar Navigation
        self.sidebar = self._create_sidebar()
        body_layout.addWidget(self.sidebar)

        # Main Stacked Pages
        self.stack = QStackedWidget()

        self.view_dashboard = DashboardView(self.diag_service, self.sim_service)
        self.view_dashboard.station_diagnose_requested.connect(self.open_wizard_for_station)
        self.view_dashboard.navigate_requested.connect(self.navigate_to)

        self.view_line = ProductionLineView(self.diag_service)
        self.view_line.station_selected.connect(self.open_wizard_for_station)

        self.view_wizard = WizardView(self.diag_service)
        self.view_wizard.diagnosis_completed.connect(self.on_diagnosis_completed)

        self.view_result = ResultView(self.diag_service)
        self.view_result.new_diagnosis_requested.connect(lambda: self.navigate_to("wizard"))

        self.view_sim = SimulationView(self.sim_service)
        self.view_sim.simulation_executed.connect(self.on_diagnosis_completed)

        self.view_kb = KnowledgeBaseView(self.diag_service)
        self.view_demo = DemoView(self.sim_service)
        self.view_demo.demo_result_selected.connect(self.on_diagnosis_completed)

        self.view_history = HistoryView(self.diag_service)
        self.view_maintenance = MaintenanceView(self.diag_service)

        self.stack.addWidget(self.view_dashboard)    # 0
        self.stack.addWidget(self.view_line)         # 1
        self.stack.addWidget(self.view_wizard)       # 2
        self.stack.addWidget(self.view_result)       # 3
        self.stack.addWidget(self.view_maintenance)  # 4
        self.stack.addWidget(self.view_history)      # 5
        self.stack.addWidget(self.view_sim)          # 6
        self.stack.addWidget(self.view_kb)           # 7
        self.stack.addWidget(self.view_demo)         # 8

        body_layout.addWidget(self.stack, stretch=1)
        root_layout.addLayout(body_layout)

        # Set default view
        self.navigate_to("dashboard")

    def _create_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebarFrame")
        sidebar.setFixedWidth(232)
        s_layout = QVBoxLayout(sidebar)
        s_layout.setContentsMargins(12, 14, 12, 14)
        s_layout.setSpacing(4)

        # Brand header
        brand_box = QHBoxLayout()
        icon = QLabel("⚙️")
        icon.setStyleSheet("font-size: 20px;")
        brand_box.addWidget(icon)

        brand_lbl = QLabel("PLD-EXPERT")
        brand_lbl.setStyleSheet("font-weight: 800; font-size: 15px; color: #1B5FA8; letter-spacing: 0.5px;")
        brand_box.addWidget(brand_lbl)
        brand_box.addStretch()
        s_layout.addLayout(brand_box)

        div = QFrame()
        div.setStyleSheet("border-bottom: 1px solid #DDE2E8; margin-top: 6px; margin-bottom: 6px;")
        s_layout.addWidget(div)

        self.nav_buttons = {}
        self.group_labels = []

        # Structured Navigation Groups (ISA-101 / Enterprise layout)
        nav_groups = [
            ("CORE", [
                ("dashboard", "📊", "nav_dashboard"),
                ("line", "🔄", "nav_line"),
                ("wizard", "🔍", "nav_wizard"),
                ("result", "📋", "diag_result_title"),
            ]),
            ("MANAGEMENT", [
                ("maintenance", "🔧", "nav_maintenance"),
                ("history", "📜", "nav_history"),
            ]),
            ("TOOLS", [
                ("simulation", "🧪", "nav_simulation"),
                ("kb", "📚", "nav_kb"),
            ]),
            ("SYSTEM", [
                ("demo", "🎯", "nav_demo"),
            ]),
        ]

        for group_title, items in nav_groups:
            lbl = QLabel(group_title)
            lbl.setObjectName("navGroupLabel")
            self.group_labels.append(lbl)
            s_layout.addWidget(lbl)

            for key, icon_str, text_key in items:
                display_text = I18N.t(text_key)
                btn = QPushButton(f"{icon_str}  {display_text}")
                btn.setObjectName("navButton")
                btn.setCursor(Qt.PointingHandCursor)
                btn.clicked.connect(lambda checked, k=key: self.navigate_to(k))
                self.nav_buttons[key] = (btn, icon_str, text_key)
                s_layout.addWidget(btn)

        s_layout.addStretch()

        # Offline status footer
        ver_lbl = QLabel("v2.5 Industrial Edition\nOffline Forward Chaining")
        ver_lbl.setStyleSheet("color: #64748B; font-size: 11px; text-align: center;")
        s_layout.addWidget(ver_lbl)

        return sidebar

    def navigate_to(self, page_key: str):
        page_indices = {
            "dashboard": 0,
            "line": 1,
            "wizard": 2,
            "result": 3,
            "maintenance": 4,
            "history": 5,
            "simulation": 6,
            "kb": 7,
            "demo": 8,
        }
        idx = page_indices.get(page_key, 0)
        self.stack.setCurrentIndex(idx)

        for k, (btn, icon, tk) in self.nav_buttons.items():
            btn.setProperty("active", "true" if k == page_key else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        if page_key == "dashboard":
            self.view_dashboard.refresh_stats()
        elif page_key == "history":
            self.view_history.load_history()
        elif page_key == "maintenance":
            self.view_maintenance.load_tickets()
        elif page_key == "kb":
            self.view_kb.load_rules_table()

    def open_wizard_for_station(self, station: StationID):
        self.view_wizard.show_station_selection(preselected_station=station)
        self.navigate_to("wizard")

    def on_diagnosis_completed(self, result: DiagnosisResult, facts: Optional[dict] = None):
        self.view_result.set_result(result)
        self.navigate_to("result")
        self.view_dashboard.refresh_stats()

    def on_language_changed(self, lang: str):
        for k, (btn, icon, tk) in self.nav_buttons.items():
            btn.setText(f"{icon}  {I18N.t(tk)}")
        self.view_dashboard.refresh_language()
        self.view_line.refresh_language()
        self.view_wizard.refresh_language()
        self.view_result.refresh_language()
        self.view_sim.refresh_language()
        self.view_demo.refresh_language()
        self.view_history.refresh_language()
        self.view_maintenance.refresh_language()
        self.view_kb.refresh_language()
