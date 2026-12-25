"""
PLD-EXPERT: Smart Step-by-Step Diagnostic Wizard View
"""

from typing import Any, Dict, Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup, QComboBox, QDoubleSpinBox, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QProgressBar, QPushButton, QRadioButton, QScrollArea, QVBoxLayout, QWidget
)
from expert_system.models import DiagnosisResult, StationID
from app.i18n import I18N


class WizardView(QWidget):
    diagnosis_completed = Signal(DiagnosisResult, dict)

    def __init__(self, diagnostic_service, parent=None):
        super().__init__(parent)
        self.service = diagnostic_service
        self.current_station: Optional[StationID] = None
        self.current_question: Optional[Dict[str, Any]] = None
        self.question_history = []
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)

        # Header Title
        self.title_lbl = QLabel(f"🔍 {I18N.t('wizard_title')}")
        self.title_lbl.setObjectName("sectionHeader")
        main_layout.addWidget(self.title_lbl)

        # Wizard Container Card
        self.card = QFrame()
        self.card.setObjectName("mainCard")
        self.card_layout = QVBoxLayout(self.card)
        self.card_layout.setContentsMargins(24, 24, 24, 24)
        self.card_layout.setSpacing(18)

        main_layout.addWidget(self.card)

        # Show Station Selection Page initially
        self.show_station_selection()

    def show_station_selection(self, preselected_station: Optional[StationID] = None):
        self._clear_layout(self.card_layout)

        prompt = QLabel(I18N.t("wizard_step1_prompt"))
        prompt.setStyleSheet("font-size: 15px; font-weight: bold; color: #f0f6fc; margin-bottom: 8px;")
        self.card_layout.addWidget(prompt)

        grid = QGridLayout()
        grid.setSpacing(10)

        stations = [
            StationID.FEEDING, StationID.CONVEYOR, StationID.DETECTION,
            StationID.FILLING, StationID.CAPPING, StationID.LABELING,
            StationID.VISION, StationID.REJECT, StationID.SAFETY_PLC
        ]

        row, col = 0, 0
        for st in stations:
            btn = QPushButton(st.name_ar if I18N.get_lang() == "ar" else st.name_en)
            btn.setStyleSheet("""
                QPushButton {
                    padding: 14px;
                    font-size: 13px;
                    text-align: center;
                    border: 1px solid #30363d;
                    background-color: #0d1117;
                    border-radius: 6px;
                }
                QPushButton:hover {
                    border: 1px solid #38bdf8;
                    background-color: #1f6feb;
                    color: #ffffff;
                }
            """)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, s=st: self.start_questionnaire(s))
            grid.addWidget(btn, row, col)
            col += 1
            if col > 2:
                col = 0
                row += 1

        self.card_layout.addLayout(grid)
        self.card_layout.addStretch()

        if preselected_station:
            self.start_questionnaire(preselected_station)

    def start_questionnaire(self, station: StationID):
        self.current_station = station
        self.service.start_wizard(station)
        self.question_history = []
        self.display_next_question()

    def display_next_question(self):
        self._clear_layout(self.card_layout)
        self.current_question = self.service.get_next_question()

        if not self.current_question:
            # All relevant questions answered -> Execute inference
            self.execute_diagnosis()
            return

        # Station info & Progress Bar
        answered_cnt, total_cnt = self.service.wizard.get_progress()
        st_name = self.current_station.name_ar if I18N.get_lang() == "ar" else self.current_station.name_en

        top_bar = QHBoxLayout()
        st_lbl = QLabel(f"📍 {st_name}")
        st_lbl.setStyleSheet("color: #38bdf8; font-weight: bold; font-size: 14px;")
        top_bar.addWidget(st_lbl)

        top_bar.addStretch()

        prog_text = f"{I18N.t('question_progress')} {answered_cnt + 1} / {total_cnt}"
        prog_lbl = QLabel(prog_text)
        prog_lbl.setStyleSheet("color: #8b949e; font-weight: 600;")
        top_bar.addWidget(prog_lbl)
        self.card_layout.addLayout(top_bar)

        pbar = QProgressBar()
        pbar.setRange(0, max(1, total_cnt))
        pbar.setValue(answered_cnt)
        pbar.setFixedHeight(8)
        self.card_layout.addWidget(pbar)

        # Question Text Box
        q_box = QFrame()
        q_box.setStyleSheet("background-color: #0d1117; border: 1px solid #30363d; border-radius: 8px; padding: 18px;")
        q_layout = QVBoxLayout(q_box)
        q_layout.setSpacing(10)

        q_text = self.current_question["text_ar"] if I18N.get_lang() == "ar" else self.current_question["text_en"]
        q_lbl = QLabel(q_text)
        q_lbl.setWordWrap(True)
        q_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #f0f6fc; line-height: 1.4;")
        q_layout.addWidget(q_lbl)

        help_key = "help_ar" if I18N.get_lang() == "ar" else "help_en"
        help_text = self.current_question.get(help_key, "")
        if help_text:
            help_lbl = QLabel(f"💡 {help_text}")
            help_lbl.setWordWrap(True)
            help_lbl.setStyleSheet("color: #8b949e; font-size: 12px; font-style: italic;")
            q_layout.addWidget(help_lbl)

        self.card_layout.addWidget(q_box)

        # Answer Input Widget based on type
        q_type = self.current_question.get("type", "boolean")
        self.current_input_widget = None

        ans_box = QFrame()
        ans_layout = QVBoxLayout(ans_box)
        ans_layout.setContentsMargins(0, 8, 0, 8)

        if q_type == "boolean":
            btn_row = QHBoxLayout()
            btn_row.setSpacing(16)

            self.btn_yes = QPushButton(f"✓ {I18N.t('btn_yes')}")
            self.btn_yes.setStyleSheet("""
                QPushButton {
                    background-color: #238636;
                    color: #ffffff;
                    border: 1px solid #2ea043;
                    font-size: 14px;
                    padding: 12px;
                    border-radius: 6px;
                }
                QPushButton:hover { background-color: #2ea043; }
            """)
            self.btn_yes.setCursor(Qt.PointingHandCursor)
            self.btn_yes.clicked.connect(lambda: self.submit_and_advance(True))

            self.btn_no = QPushButton(f"✗ {I18N.t('btn_no')}")
            self.btn_no.setStyleSheet("""
                QPushButton {
                    background-color: #da3633;
                    color: #ffffff;
                    border: 1px solid #f85149;
                    font-size: 14px;
                    padding: 12px;
                    border-radius: 6px;
                }
                QPushButton:hover { background-color: #b62324; }
            """)
            self.btn_no.setCursor(Qt.PointingHandCursor)
            self.btn_no.clicked.connect(lambda: self.submit_and_advance(False))

            btn_row.addWidget(self.btn_yes)
            btn_row.addWidget(self.btn_no)
            ans_layout.addLayout(btn_row)

        elif q_type == "choice":
            choices = self.current_question.get("choices", [])
            for c in choices:
                c_lbl = c["label_ar"] if I18N.get_lang() == "ar" else c["label_en"]
                c_val = c["value"]
                c_btn = QPushButton(f"• {c_lbl}")
                c_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #21262d;
                        color: #f0f6fc;
                        border: 1px solid #30363d;
                        font-size: 13px;
                        padding: 10px;
                        text-align: left;
                        border-radius: 6px;
                    }
                    QPushButton:hover {
                        background-color: #1f6feb;
                        border-color: #388bfd;
                    }
                """)
                c_btn.setCursor(Qt.PointingHandCursor)
                c_btn.clicked.connect(lambda checked, val=c_val: self.submit_and_advance(val))
                ans_layout.addWidget(c_btn)

        elif q_type == "numeric":
            num_row = QHBoxLayout()
            self.num_spin = QDoubleSpinBox()
            self.num_spin.setRange(0.0, 1000.0)
            self.num_spin.setValue(6.0)
            self.num_spin.setStyleSheet("font-size: 16px; padding: 8px;")
            num_row.addWidget(self.num_spin)

            confirm_btn = QPushButton(I18N.t("btn_next"))
            confirm_btn.setObjectName("primaryButton")
            confirm_btn.setCursor(Qt.PointingHandCursor)
            confirm_btn.clicked.connect(lambda: self.submit_and_advance(self.num_spin.value()))
            num_row.addWidget(confirm_btn)
            ans_layout.addLayout(num_row)

        self.card_layout.addWidget(ans_box)

        # Navigation Footer (Cancel / Reset)
        footer = QHBoxLayout()
        reset_btn = QPushButton(f"↺ {I18N.t('btn_reset')}")
        reset_btn.setCursor(Qt.PointingHandCursor)
        reset_btn.clicked.connect(lambda: self.show_station_selection())
        footer.addWidget(reset_btn)

        footer.addStretch()

        finish_now_btn = QPushButton(I18N.t("btn_finish_diag"))
        finish_now_btn.setObjectName("accentButton")
        finish_now_btn.setCursor(Qt.PointingHandCursor)
        finish_now_btn.clicked.connect(self.execute_diagnosis)
        footer.addWidget(finish_now_btn)

        self.card_layout.addLayout(footer)

    def submit_and_advance(self, value: Any):
        if self.current_question:
            fact_key = self.current_question["fact_key"]
            self.service.submit_answer(fact_key, value)
            self.display_next_question()

    def execute_diagnosis(self):
        result = self.service.run_diagnosis()
        facts = self.service.last_facts
        self.diagnosis_completed.emit(result, facts)

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
            elif item.layout() is not None:
                self._clear_layout(item.layout())

    def refresh_language(self):
        self.title_lbl.setText(f"🔍 {I18N.t('wizard_title')}")
