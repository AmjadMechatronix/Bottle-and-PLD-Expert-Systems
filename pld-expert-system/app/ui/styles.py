"""
PLD-EXPERT: Light Premium Industrial UI Stylesheet (ISA-101 Compliant)
Clean, modern enterprise industrial styling engineered for control-room clarity and low eye-strain.
"""

LIGHT_INDUSTRIAL_QSS = """
/* ================= Global Application Style ================= */
QWidget {
    background-color: #F4F6F9;
    color: #1A2332;
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Roboto', sans-serif;
    font-size: 13px;
    selection-background-color: #1B5FA8;
    selection-color: #ffffff;
}

/* ================= Main Containers & Surfaces ================= */
QFrame#mainCard, QFrame#panelCard {
    background-color: #FFFFFF;
    border: 1px solid #DDE2E8;
    border-radius: 8px;
}

QFrame#stationCard {
    background-color: #FFFFFF;
    border: 1px solid #DDE2E8;
    border-radius: 8px;
    padding: 12px;
}
QFrame#stationCard:hover {
    border: 1px solid #1B5FA8;
    background-color: #F8FAFC;
}

/* ================= Sidebar Navigation ================= */
QFrame#sidebarFrame {
    background-color: #FFFFFF;
    border-right: 1px solid #DDE2E8;
}

QLabel#navGroupLabel {
    color: #64748B;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-top: 10px;
    margin-bottom: 4px;
    padding-left: 10px;
}

QPushButton#navButton {
    background-color: transparent;
    color: #4A5568;
    border: none;
    border-radius: 6px;
    padding: 8px 12px;
    text-align: left;
    font-size: 13px;
    font-weight: 500;
}
QPushButton#navButton:hover {
    background-color: #EDF2F7;
    color: #1A2332;
}
QPushButton#navButton[active="true"] {
    background-color: #EBF3FB;
    color: #1B5FA8;
    font-weight: 700;
    border-left: 3px solid #1B5FA8;
    border-radius: 0px 6px 6px 0px;
}

/* ================= Header Bar ================= */
QFrame#headerBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #DDE2E8;
    padding: 8px 16px;
}

/* ================= Typography ================= */
QLabel#appTitle {
    font-size: 17px;
    font-weight: 800;
    color: #1B5FA8;
    letter-spacing: 0.5px;
}
QLabel#appSubtitle {
    font-size: 11px;
    color: #64748B;
    font-weight: 500;
}
QLabel#sectionHeader {
    font-size: 15px;
    font-weight: 700;
    color: #1A2332;
    margin-bottom: 6px;
}
QLabel#cardTitle {
    font-size: 14px;
    font-weight: 700;
    color: #1B5FA8;
}
QLabel#badgeText {
    font-size: 11px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 4px;
}

/* ================= Buttons ================= */
QPushButton {
    background-color: #FFFFFF;
    color: #1A2332;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 600;
    min-height: 20px;
}
QPushButton:hover {
    background-color: #F8FAFC;
    border-color: #94A3B8;
}
QPushButton:pressed {
    background-color: #EDF2F7;
}
QPushButton:disabled {
    background-color: #F1F5F9;
    color: #94A3B8;
    border-color: #E2E8F0;
}

QPushButton#primaryButton {
    background-color: #1A7A4A;
    color: #FFFFFF;
    border: 1px solid #15663E;
}
QPushButton#primaryButton:hover {
    background-color: #15663E;
}

QPushButton#dangerButton {
    background-color: #C0392B;
    color: #FFFFFF;
    border: 1px solid #A93226;
}
QPushButton#dangerButton:hover {
    background-color: #A93226;
}

QPushButton#accentButton {
    background-color: #1B5FA8;
    color: #FFFFFF;
    border: 1px solid #154C86;
}
QPushButton#accentButton:hover {
    background-color: #154C86;
}

QPushButton#langButton {
    background-color: #F1F5F9;
    color: #1B5FA8;
    border: 1px solid #CBD5E1;
    font-weight: 700;
    padding: 4px 12px;
}
QPushButton#langButton:hover {
    background-color: #E2E8F0;
}

/* ================= Tables & Data Grids ================= */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #DDE2E8;
    border-radius: 6px;
    gridline-color: #EDF2F7;
    color: #1A2332;
    selection-background-color: #EBF3FB;
    selection-color: #1B5FA8;
}
QTableWidget::item {
    padding: 8px;
}
QHeaderView::section {
    background-color: #F8FAFC;
    color: #4A5568;
    font-weight: 700;
    padding: 8px;
    border: none;
    border-bottom: 1px solid #DDE2E8;
}

QListWidget {
    background-color: #FFFFFF;
    border: 1px solid #DDE2E8;
    border-radius: 6px;
    padding: 4px;
}
QListWidget::item {
    padding: 8px;
    border-radius: 4px;
}
QListWidget::item:hover {
    background-color: #F1F5F9;
}
QListWidget::item:selected {
    background-color: #EBF3FB;
    color: #1B5FA8;
}

/* ================= Inputs & Controls ================= */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
    background-color: #FFFFFF;
    color: #1A2332;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 10px;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #1B5FA8;
}
QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}

/* ================= Scrollbars ================= */
QScrollBar:vertical {
    border: none;
    background: #F4F6F9;
    width: 8px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: #CBD5E1;
    min-height: 20px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #94A3B8;
}
QScrollBar:horizontal {
    border: none;
    background: #F4F6F9;
    height: 8px;
}
QScrollBar::handle:horizontal {
    background: #CBD5E1;
    min-width: 20px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal:hover {
    background: #94A3B8;
}

/* ================= Progress Bars ================= */
QProgressBar {
    background-color: #E2E8F0;
    border: none;
    border-radius: 4px;
    text-align: center;
    color: #1A2332;
    font-weight: 700;
}
QProgressBar::chunk {
    background-color: #1A7A4A;
    border-radius: 4px;
}

/* ================= Alert & Safety Banners ================= */
QFrame#safetyBanner {
    background-color: #FDF2F2;
    border: 1px solid #F87171;
    border-radius: 6px;
    padding: 8px;
}
QFrame#infoBanner {
    background-color: #EFF6FF;
    border: 1px solid #93C5FD;
    border-radius: 6px;
    padding: 8px;
}

/* ================= SCADA Bento Telemetry Cards ================= */
QFrame.BentoCard, QFrame#bentoCard {
    background-color: #FFFFFF;
    border: 1px solid #DDE2E8;
    border-radius: 10px;
    padding: 14px;
}
QFrame.BentoCard:hover, QFrame#bentoCard:hover {
    border: 1px solid #1B5FA8;
}

QLabel#cardHeaderTitle {
    font-size: 14px;
    font-weight: 700;
    color: #1A2332;
}

QLabel#metricTitle {
    font-size: 11px;
    font-weight: 600;
    color: #64748B;
    text-transform: uppercase;
}

QLabel#metricValueLarge {
    font-size: 24px;
    font-weight: 800;
    color: #1A2332;
}

QLabel#metricUnit {
    font-size: 12px;
    font-weight: 600;
    color: #64748B;
}

QLabel#statusPillRunning {
    background-color: #E6F4EA;
    color: #1A7A4A;
    border: 1px solid #A3D9B5;
    border-radius: 10px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#statusPillWarning {
    background-color: #FEF3C7;
    color: #C47A15;
    border: 1px solid #FCD34D;
    border-radius: 10px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 700;
}

QFrame#statusDotGreen {
    background-color: #1A7A4A;
    border-radius: 5px;
    min-width: 10px;
    max-width: 10px;
    min-height: 10px;
    max-height: 10px;
    border: 1px solid #15663E;
}

QProgressBar#horizontalBar {
    background-color: #EDF2F7;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    height: 14px;
    text-align: center;
    font-size: 10px;
    font-weight: 700;
    color: #1A2332;
}
QProgressBar#horizontalBar::chunk {
    background-color: #1A7A4A;
    border-radius: 5px;
}

QProgressBar#verticalTankBar {
    background-color: #EDF2F7;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    width: 28px;
    text-align: center;
    font-size: 10px;
    font-weight: 700;
    color: #1A2332;
}
QProgressBar#verticalTankBar::chunk {
    background-color: #1B5FA8;
    border-radius: 7px;
}

QLCDNumber#scadaLCD {
    background-color: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    color: #1B5FA8;
    padding: 4px;
}
"""

# Maintain backwards compatibility for legacy references
DARK_INDUSTRIAL_QSS = LIGHT_INDUSTRIAL_QSS
