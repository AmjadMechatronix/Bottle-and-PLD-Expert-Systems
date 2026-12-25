"""
PLD-EXPERT: Dashboard Overview View
Integrates industrial KPI metrics, Bento-style SCADA live telemetry, and interactive station cards.
"""

from typing import Optional
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget
)
from expert_system.models import StationID
from app.ui.widgets.stat_card import StatCard
from app.ui.widgets.station_card import StationCard
from app.ui.widgets.bento_cards import ConveyorCard, FillingCard, CappingCard
from app.i18n import I18N


class DashboardView(QWidget):
    station_diagnose_requested = Signal(StationID)
    navigate_requested = Signal(str)

    def __init__(self, diagnostic_service, simulation_service=None, parent=None):
        super().__init__(parent)
        self.service = diagnostic_service
        self.sim_service = simulation_service
        self.station_cards = {}
        self.init_ui()

        # Telemetry update timer (reads live simulated PLC registers every 1.5s)
        self.telemetry_timer = QTimer(self)
        self.telemetry_timer.timeout.connect(self.poll_plc_telemetry)
        self.telemetry_timer.start(1500)

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)

        # 1. Safety Disclaimer Banner
        self.safety_banner = QFrame()
        self.safety_banner.setObjectName("safetyBanner")
        banner_layout = QHBoxLayout(self.safety_banner)
        self.safety_text = QLabel(f"⚠️ {I18N.t('safety_disclaimer')}")
        self.safety_text.setWordWrap(True)
        self.safety_text.setStyleSheet("color: #fca5a5; font-size: 12px; font-weight: 500;")
        banner_layout.addWidget(self.safety_text)
        layout.addWidget(self.safety_banner)

        # 2. KPI Metrics Cards Row
        kpis_layout = QHBoxLayout()
        kpis_layout.setSpacing(12)

        stats = self.service.get_kpis()
        self.card_total = StatCard(I18N.t("kpi_total_diagnoses"), str(stats.get("total_diagnoses", 0)), "📋", "#38bdf8")
        self.card_open = StatCard(I18N.t("kpi_open_tickets"), str(stats.get("open_tickets", 0)), "🔧", "#f59e0b")
        self.card_progress = StatCard(I18N.t("kpi_in_progress"), str(stats.get("in_progress_tickets", 0)), "⚙️", "#a855f7")
        self.card_critical = StatCard(I18N.t("kpi_critical_alarms"), str(stats.get("critical_faults", 0)), "🚨", "#ef4444")

        kpis_layout.addWidget(self.card_total)
        kpis_layout.addWidget(self.card_open)
        kpis_layout.addWidget(self.card_progress)
        kpis_layout.addWidget(self.card_critical)
        layout.addLayout(kpis_layout)

        # 3. Bento SCADA Live Station Telemetry Section
        self.telemetry_header = QLabel("⚡ Live Station Telemetry (Bento Grid)")
        self.telemetry_header.setObjectName("sectionHeader")
        layout.addWidget(self.telemetry_header)

        bento_grid = QGridLayout()
        bento_grid.setSpacing(14)

        self.conveyor_card = ConveyorCard()
        self.filling_card = FillingCard()
        self.capping_card = CappingCard()

        bento_grid.addWidget(self.conveyor_card, 0, 0)
        bento_grid.addWidget(self.filling_card, 0, 1)
        bento_grid.addWidget(self.capping_card, 0, 2)

        bento_grid.setColumnStretch(0, 1)
        bento_grid.setColumnStretch(1, 1)
        bento_grid.setColumnStretch(2, 1)
        layout.addLayout(bento_grid)

        # 4. Quick Actions Bar
        actions_card = QFrame()
        actions_card.setObjectName("mainCard")
        act_layout = QHBoxLayout(actions_card)
        act_layout.setContentsMargins(16, 12, 16, 12)

        self.act_title = QLabel(f"⚡ {I18N.t('quick_actions')}:")
        self.act_title.setStyleSheet("font-weight: bold; color: #f0f6fc;")
        act_layout.addWidget(self.act_title)

        self.btn_wizard = QPushButton(f"🔍 {I18N.t('btn_start_wizard')}")
        self.btn_wizard.setObjectName("primaryButton")
        self.btn_wizard.setCursor(Qt.PointingHandCursor)
        self.btn_wizard.clicked.connect(lambda: self.navigate_requested.emit("wizard"))
        act_layout.addWidget(self.btn_wizard)

        self.btn_sim = QPushButton(f"🧪 {I18N.t('btn_run_sim')}")
        self.btn_sim.setObjectName("accentButton")
        self.btn_sim.setCursor(Qt.PointingHandCursor)
        self.btn_sim.clicked.connect(lambda: self.navigate_requested.emit("simulation"))
        act_layout.addWidget(self.btn_sim)

        self.btn_demo = QPushButton(f"🎯 {I18N.t('btn_run_demo')}")
        self.btn_demo.setCursor(Qt.PointingHandCursor)
        self.btn_demo.clicked.connect(lambda: self.navigate_requested.emit("demo"))
        act_layout.addWidget(self.btn_demo)

        act_layout.addStretch()
        layout.addWidget(actions_card)

        # 5. Production Stations Grid
        self.grid_header = QLabel(f"🏭 {I18N.t('nav_line')}")
        self.grid_header.setObjectName("sectionHeader")
        layout.addWidget(self.grid_header)

        grid = QGridLayout()
        grid.setSpacing(12)

        stations = [
            StationID.FEEDING, StationID.CONVEYOR, StationID.DETECTION,
            StationID.FILLING, StationID.CAPPING, StationID.LABELING,
            StationID.VISION, StationID.REJECT, StationID.SAFETY_PLC
        ]

        row, col = 0, 0
        for st in stations:
            card = StationCard(st, "RUNNING")
            card.diagnose_requested.connect(self.station_diagnose_requested.emit)
            self.station_cards[st] = card
            grid.addWidget(card, row, col)
            col += 1
            if col > 2:
                col = 0
                row += 1

        layout.addLayout(grid)
        layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def poll_plc_telemetry(self):
        """Polls live PLC simulated tags and updates the SCADA telemetry cards."""
        if not self.sim_service or not self.sim_service.plc:
            return

        plc = self.sim_service.plc

        # Conveyor Station Tags
        curr_tag = plc.read_tag("MOTOR_CONVEYOR_CURRENT")
        belt_tag = plc.read_tag("CONVEYOR_BELT_MOVING")
        curr_val = float(curr_tag.value) if curr_tag else 3.2
        # Normalize 3.2A nominal load to percentage (e.g. 5A = 100%)
        load_pct = min(100, int((curr_val / 5.0) * 100))
        self.conveyor_card.set_motor_load(load_pct, current_amps=curr_val)

        # Filling Station Tags
        tank_tag = plc.read_tag("TANK_LEVEL_ANALOG_PCT")
        valve_tag = plc.read_tag("FILL_VALVE_SOLENOID_24V")
        tank_pct = float(tank_tag.value) if tank_tag else 78.0
        # Map 0-100% to 0-1000 Liters
        tank_liters = int(tank_pct * 10)
        valve_open = bool(valve_tag.value) if valve_tag else True
        self.filling_card.set_tank_level(tank_liters, valve_open=valve_open)

        # Capping Station Tags
        torque_tag = plc.read_tag("TORQUE_TRANSDUCER_NM")
        speed_tag = plc.read_tag("CONVEYOR_SPEED_ACTUAL")
        torque_val = float(torque_tag.value) if torque_tag else 2.2
        bpm_val = int(speed_tag.value) if speed_tag else 120
        self.capping_card.set_capping_data(torque_val, bpm_val)

    def refresh_stats(self):
        stats = self.service.get_kpis()
        self.card_total.set_value(str(stats.get("total_diagnoses", 0)))
        self.card_open.set_value(str(stats.get("open_tickets", 0)))
        self.card_progress.set_value(str(stats.get("in_progress_tickets", 0)))
        self.card_critical.set_value(str(stats.get("critical_faults", 0)))
        self.poll_plc_telemetry()

    def refresh_language(self):
        self.safety_text.setText(f"⚠️ {I18N.t('safety_disclaimer')}")
        self.card_total.set_title(I18N.t("kpi_total_diagnoses"))
        self.card_open.set_title(I18N.t("kpi_open_tickets"))
        self.card_progress.set_title(I18N.t("kpi_in_progress"))
        self.card_critical.set_title(I18N.t("kpi_critical_alarms"))
        self.act_title.setText(f"⚡ {I18N.t('quick_actions')}:")
        self.btn_wizard.setText(f"🔍 {I18N.t('btn_start_wizard')}")
        self.btn_sim.setText(f"🧪 {I18N.t('btn_run_sim')}")
        self.btn_demo.setText(f"🎯 {I18N.t('btn_run_demo')}")
        self.grid_header.setText(f"🏭 {I18N.t('nav_line')}")
        
        is_ar = I18N.current_lang() == "ar"
        self.telemetry_header.setText(
            "⚡ المراقبة اللحظية للمحطات (Bento Telemetry)" if is_ar else "⚡ Live Station Telemetry (Bento Grid)"
        )

        for card in self.station_cards.values():
            card.refresh_text()

