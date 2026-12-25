"""
PLD-EXPERT: Modern Bento-Style Industrial SCADA Dashboard
Modular PySide6 implementation with Conveyor, Filling, and Capping station cards.
Designed for direct integration into QStackedWidget.
"""

import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QWidget, QFrame, QLabel, QProgressBar, 
    QLCDNumber, QGridLayout, QVBoxLayout, QHBoxLayout, QGraphicsDropShadowEffect
)
from PySide6.QtGui import QColor, QFont


# ==============================================================================
# QSS Styling: Modern Dark Industrial Theme (#1E1E2E Bento Style)
# ==============================================================================
SCADA_DASHBOARD_QSS = """
/* Dashboard Background */
QWidget#dashboardRoot {
    background-color: #12121A;
}

/* Base Bento Card */
QFrame.BentoCard {
    background-color: #1E1E2E;
    border: 1px solid #2D2D3F;
    border-radius: 12px;
    padding: 16px;
}
QFrame.BentoCard:hover {
    border: 1px solid #3B4261;
}

/* Card Titles & Labels */
QLabel#cardHeaderTitle {
    font-size: 15px;
    font-weight: 700;
    color: #CDD6F4;
    letter-spacing: 0.5px;
}

QLabel#metricTitle {
    font-size: 12px;
    font-weight: 600;
    color: #A6ADC8;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

QLabel#metricValueLarge {
    font-size: 26px;
    font-weight: 800;
    color: #FFFFFF;
}

QLabel#metricUnit {
    font-size: 13px;
    font-weight: 600;
    color: #7F849C;
}

/* Status Indicator Pill */
QLabel#statusPillRunning {
    background-color: rgba(46, 204, 113, 0.15);
    color: #2ECC71;
    border: 1px solid rgba(46, 204, 113, 0.35);
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#statusPillWarning {
    background-color: rgba(243, 156, 18, 0.15);
    color: #F39C12;
    border: 1px solid rgba(243, 156, 18, 0.35);
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}

/* Status Dot (Circular Indicator) */
QFrame#statusDotGreen {
    background-color: #2ECC71;
    border-radius: 5px;
    min-width: 10px;
    max-width: 10px;
    min-height: 10px;
    max-height: 10px;
    border: 1px solid #27AE60;
}

/* Modern Horizontal Progress Bar */
QProgressBar#horizontalBar {
    background-color: #14141E;
    border: 1px solid #2D2D3F;
    border-radius: 6px;
    height: 14px;
    text-align: center;
    font-size: 10px;
    font-weight: bold;
    color: #FFFFFF;
}
QProgressBar#horizontalBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #27AE60, stop:1 #2ECC71);
    border-radius: 5px;
}

/* Modern Vertical Progress Bar (Filling Tank) */
QProgressBar#verticalTankBar {
    background-color: #14141E;
    border: 1px solid #2D2D3F;
    border-radius: 8px;
    width: 28px;
    text-align: center;
    font-size: 10px;
    font-weight: bold;
    color: #FFFFFF;
}
QProgressBar#verticalTankBar::chunk {
    background: qlineargradient(x1:0, y1:1, x2:0, y2:0, stop:0 #2980B9, stop:1 #3498DB);
    border-radius: 7px;
}

/* Digital LCD Number */
QLCDNumber#scadaLCD {
    background-color: #14141E;
    border: 1px solid #2D2D3F;
    border-radius: 8px;
    color: #3498DB;
    padding: 4px;
}
"""


# ==============================================================================
# 1. Conveyor Station Card
# ==============================================================================
class ConveyorCard(QFrame):
    """
    Industrial Bento Card for the Conveyor Subsystem:
    - Motor Load % with live modern progress bar
    - Running Status Indicator (Glowing Green Circle)
    - Real-time Belt Speed readout
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("class", "BentoCard")
        self.setMinimumSize(280, 220)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Header Row: Station Title + Status Indicator Dot & Label
        header_layout = QHBoxLayout()
        title_icon = QLabel("⚡")
        title_icon.setStyleSheet("font-size: 16px;")
        header_layout.addWidget(title_icon)

        title = QLabel("Conveyor System")
        title.setObjectName("cardHeaderTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()

        # Status Circle Indicator
        self.status_dot = QFrame()
        self.status_dot.setObjectName("statusDotGreen")
        header_layout.addWidget(self.status_dot)

        self.status_label = QLabel("RUNNING")
        self.status_label.setObjectName("statusPillRunning")
        header_layout.addWidget(self.status_label)

        layout.addLayout(header_layout)

        # Metric 1: Belt Speed / Status
        speed_box = QHBoxLayout()
        speed_lbl = QLabel("Line Speed:")
        speed_lbl.setObjectName("metricTitle")
        self.speed_val = QLabel("1.25 m/s")
        self.speed_val.setStyleSheet("color: #CDD6F4; font-weight: 700; font-size: 13px;")
        speed_box.addWidget(speed_lbl)
        speed_box.addWidget(self.speed_val)
        speed_box.addStretch()
        layout.addLayout(speed_box)

        # Metric 2: Motor Load
        load_header = QHBoxLayout()
        load_title = QLabel("Motor Load")
        load_title.setObjectName("metricTitle")
        load_header.addWidget(load_title)
        load_header.addStretch()

        self.load_num_label = QLabel("68%")
        self.load_num_label.setStyleSheet("color: #2ECC71; font-weight: 800; font-size: 14px;")
        load_header.addWidget(self.load_num_label)
        layout.addLayout(load_header)

        # Horizontal Progress Bar (0-100%)
        self.progress_load = QProgressBar()
        self.progress_load.setObjectName("horizontalBar")
        self.progress_load.setRange(0, 100)
        self.progress_load.setValue(68)
        self.progress_load.setTextVisible(False)
        layout.addWidget(self.progress_load)

        # Metric 3: Nominal Drive Current
        curr_box = QHBoxLayout()
        curr_lbl = QLabel("Motor Current:")
        curr_lbl.setObjectName("metricTitle")
        self.curr_val = QLabel("4.8 A")
        self.curr_val.setStyleSheet("color: #A6ADC8; font-weight: 600; font-size: 12px;")
        curr_box.addWidget(curr_lbl)
        curr_box.addWidget(self.curr_val)
        curr_box.addStretch()
        layout.addLayout(curr_box)

        layout.addStretch()

    def set_motor_load(self, percentage: int, current_amps: float = 4.8):
        """Update live motor load reading and adjust warning color dynamically."""
        self.progress_load.setValue(percentage)
        self.load_num_label.setText(f"{percentage}%")
        self.curr_val.setText(f"{current_amps:.1f} A")
        
        if percentage > 85:
            self.load_num_label.setStyleSheet("color: #E74C3C; font-weight: 800; font-size: 14px;")
            self.status_label.setText("OVERLOAD")
            self.status_label.setObjectName("statusPillWarning")
            self.status_dot.setStyleSheet("background-color: #E74C3C; border-radius: 5px; min-width: 10px; max-width: 10px; min-height: 10px; max-height: 10px;")
        else:
            self.load_num_label.setStyleSheet("color: #2ECC71; font-weight: 800; font-size: 14px;")
            self.status_label.setText("RUNNING")
            self.status_label.setObjectName("statusPillRunning")
            self.status_dot.setStyleSheet("background-color: #2ECC71; border-radius: 5px; min-width: 10px; max-width: 10px; min-height: 10px; max-height: 10px;")
        
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)


# ==============================================================================
# 2. Filling Station Card
# ==============================================================================
class FillingCard(QFrame):
    """
    Industrial Bento Card for the Filling Subsystem:
    - Tank Level in Liters with Vertical QProgressBar (0-1000 L)
    - Active Pneumatic / Solenoid Valve Status badge
    - Dosing Flow Rate telemetry
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("class", "BentoCard")
        self.setMinimumSize(280, 220)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Header Row: Station Title + Valve Status
        header_layout = QHBoxLayout()
        title_icon = QLabel("💧")
        title_icon.setStyleSheet("font-size: 16px;")
        header_layout.addWidget(title_icon)

        title = QLabel("Filling Station")
        title.setObjectName("cardHeaderTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()

        self.valve_label = QLabel("VALVE OPEN")
        self.valve_label.setObjectName("statusPillRunning")
        header_layout.addWidget(self.valve_label)
        layout.addLayout(header_layout)

        # Center Section: Vertical Progress Bar + Telemetry Readings side-by-side
        body_layout = QHBoxLayout()
        body_layout.setSpacing(16)

        # Vertical Tank Level Bar
        self.tank_bar = QProgressBar()
        self.tank_bar.setObjectName("verticalTankBar")
        self.tank_bar.setOrientation(Qt.Orientation.Vertical)
        self.tank_bar.setRange(0, 1000)  # 0 to 1000 Liters capacity
        self.tank_bar.setValue(780)
        self.tank_bar.setTextVisible(False)
        self.tank_bar.setFixedHeight(110)
        body_layout.addWidget(self.tank_bar)

        # Tank Readout Values
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)

        tank_title = QLabel("Tank Level (Vinegar)")
        tank_title.setObjectName("metricTitle")
        info_layout.addWidget(tank_title)

        level_box = QHBoxLayout()
        self.level_val = QLabel("780")
        self.level_val.setObjectName("metricValueLarge")
        unit_lbl = QLabel("L / 1000 L")
        unit_lbl.setObjectName("metricUnit")
        level_box.addWidget(self.level_val)
        level_box.addWidget(unit_lbl)
        level_box.addStretch()
        info_layout.addLayout(level_box)

        # Secondary Telemetry: Dosing Flow Rate
        flow_title = QLabel("Dosing Flow Rate:")
        flow_title.setObjectName("metricTitle")
        info_layout.addWidget(flow_title)

        self.flow_val = QLabel("42.5 L/min")
        self.flow_val.setStyleSheet("color: #3498DB; font-weight: 700; font-size: 13px;")
        info_layout.addWidget(self.flow_val)

        info_layout.addStretch()
        body_layout.addLayout(info_layout)
        layout.addLayout(body_layout)

    def set_tank_level(self, liters: int, valve_open: bool = True):
        """Update live tank volume and valve state."""
        self.tank_bar.setValue(liters)
        self.level_val.setText(str(liters))
        
        if valve_open:
            self.valve_label.setText("VALVE OPEN")
            self.valve_label.setObjectName("statusPillRunning")
        else:
            self.valve_label.setText("VALVE CLOSED")
            self.valve_label.setObjectName("statusPillWarning")
            
        self.valve_label.style().unpolish(self.valve_label)
        self.valve_label.style().polish(self.valve_label)


# ==============================================================================
# 3. Capping Station Card
# ==============================================================================
class CappingCard(QFrame):
    """
    Industrial Bento Card for the Capping Subsystem:
    - Torque Load (Nm) with digital reading & limit threshold
    - QLCDNumber Digital Display for Throughput (Bottles Per Minute - BPM)
    - Servo Motor Clamping status
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("class", "BentoCard")
        self.setMinimumSize(280, 220)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Header Row: Station Title + Health Status
        header_layout = QHBoxLayout()
        title_icon = QLabel("⚙️")
        title_icon.setStyleSheet("font-size: 16px;")
        header_layout.addWidget(title_icon)

        title = QLabel("Capping Station")
        title.setObjectName("cardHeaderTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()

        self.status_pill = QLabel("OPTIMAL")
        self.status_pill.setObjectName("statusPillRunning")
        header_layout.addWidget(self.status_pill)
        layout.addLayout(header_layout)

        # Metric 1: Torque Load
        torque_header = QHBoxLayout()
        torque_title = QLabel("Torque Load")
        torque_title.setObjectName("metricTitle")
        torque_header.addWidget(torque_title)
        torque_header.addStretch()

        torque_limit = QLabel("Target: 2.2 - 2.8 Nm")
        torque_limit.setObjectName("metricUnit")
        torque_header.addWidget(torque_limit)
        layout.addLayout(torque_header)

        # Torque Large Value
        torque_val_box = QHBoxLayout()
        self.torque_val = QLabel("2.45")
        self.torque_val.setObjectName("metricValueLarge")
        nm_unit = QLabel("Nm")
        nm_unit.setObjectName("metricUnit")
        torque_val_box.addWidget(self.torque_val)
        torque_val_box.addWidget(nm_unit)
        torque_val_box.addStretch()
        layout.addLayout(torque_val_box)

        # Metric 2: Digital LCD Throughput (Bottles Per Minute)
        bpm_title = QLabel("Packaging Speed (BPM)")
        bpm_title.setObjectName("metricTitle")
        layout.addWidget(bpm_title)

        # Digital 7-Segment Style LCD Number
        self.lcd_bpm = QLCDNumber()
        self.lcd_bpm.setObjectName("scadaLCD")
        self.lcd_bpm.setDigitCount(4)
        self.lcd_bpm.setSegmentStyle(QLCDNumber.SegmentStyle.Flat)
        self.lcd_bpm.display(120)
        self.lcd_bpm.setFixedHeight(46)
        layout.addWidget(self.lcd_bpm)

        layout.addStretch()

    def set_capping_data(self, torque_nm: float, bpm: int):
        """Update live capping torque and bottles-per-minute rate."""
        self.torque_val.setText(f"{torque_nm:.2f}")
        self.lcd_bpm.display(bpm)
        
        # Torque tolerance validation (2.0 to 3.0 Nm)
        if 2.0 <= torque_nm <= 3.0:
            self.torque_val.setStyleSheet("color: #FFFFFF; font-size: 26px; font-weight: 800;")
            self.status_pill.setText("OPTIMAL")
            self.status_pill.setObjectName("statusPillRunning")
        else:
            self.torque_val.setStyleSheet("color: #F39C12; font-size: 26px; font-weight: 800;")
            self.status_pill.setText("TORQUE SLIP")
            self.status_pill.setObjectName("statusPillWarning")
            
        self.status_pill.style().unpolish(self.status_pill)
        self.status_pill.style().polish(self.status_pill)


# ==============================================================================
# Main Dashboard Content Widget (For direct QStackedWidget integration)
# ==============================================================================
class DashboardContentWidget(QWidget):
    """
    Main SCADA Dashboard Content Screen.
    Uses QGridLayout to organize industrial status cards in a responsive Bento Grid.
    Ready for direct inclusion into your QStackedWidget.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dashboardRoot")
        self.setStyleSheet(SCADA_DASHBOARD_QSS)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        # Dashboard Section Header
        header_box = QHBoxLayout()
        page_title = QLabel("Production Station Telemetry")
        page_title.setStyleSheet("font-size: 20px; font-weight: 800; color: #FFFFFF; letter-spacing: 0.5px;")
        header_box.addWidget(page_title)
        header_box.addStretch()

        system_mode = QLabel("LIVE SCADA MONITOR")
        system_mode.setStyleSheet("background-color: #2D2D3F; color: #38BDF8; padding: 5px 12px; border-radius: 6px; font-size: 11px; font-weight: bold;")
        header_box.addWidget(system_mode)
        main_layout.addLayout(header_box)

        # Bento Grid Layout for Status Cards
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(18)

        # Instantiate Modular Cards
        self.conveyor_card = ConveyorCard()
        self.filling_card = FillingCard()
        self.capping_card = CappingCard()

        # Place Cards into Grid (Row 0, Col 0, 1, 2)
        self.grid_layout.addWidget(self.conveyor_card, 0, 0)
        self.grid_layout.addWidget(self.filling_card, 0, 1)
        self.grid_layout.addWidget(self.capping_card, 0, 2)

        # Allow responsive expansion
        self.grid_layout.setColumnStretch(0, 1)
        self.grid_layout.setColumnStretch(1, 1)
        self.grid_layout.setColumnStretch(2, 1)

        main_layout.addLayout(self.grid_layout)
        main_layout.addStretch()


# ==============================================================================
# Standalone Test Execution
# ==============================================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Standalone preview window
    window = DashboardContentWidget()
    window.resize(1000, 360)
    window.setWindowTitle("PLD-EXPERT | SCADA Bento Dashboard Preview")
    window.show()

    # Optional: Demo simulation ticker
    timer = QTimer()
    sim_step = [0]
    def simulate_telemetry():
        sim_step[0] += 1
        load = 55 + (sim_step[0] % 35)
        window.conveyor_card.set_motor_load(load, current_amps=3.5 + (load * 0.03))
        
        tank = 820 - ((sim_step[0] * 5) % 300)
        window.filling_card.set_tank_level(tank, valve_open=(sim_step[0] % 2 == 0))
        
        bpm = 115 + (sim_step[0] % 12)
        torque = 2.45 + ((sim_step[0] % 5) * 0.05)
        window.capping_card.set_capping_data(torque, bpm)

    timer.timeout.connect(simulate_telemetry)
    timer.start(1500)

    sys.exit(app.exec())
