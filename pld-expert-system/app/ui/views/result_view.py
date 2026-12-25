"""
PLD-EXPERT: Diagnosis Result & Maintenance Plan View
Displays diagnosis conclusion, severity, confidence score, evidence checklist,
triggered rules, reasoning narrative, possible causes, and maintenance steps.
Includes Save to DB and Export Report (.md/.txt) buttons.
"""

import os
from typing import Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFileDialog, QFrame, QHBoxLayout, QLabel, QMessageBox, QPushButton,
    QScrollArea, QTextEdit, QVBoxLayout, QWidget
)
from expert_system.models import DiagnosisResult, Severity
from expert_system.explanation_engine import ExplanationEngine
from app.i18n import I18N


class ResultView(QWidget):
    new_diagnosis_requested = Signal()

    def __init__(self, diagnostic_service, parent=None):
        super().__init__(parent)
        self.service = diagnostic_service
        self.result: Optional[DiagnosisResult] = None
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        self.container = QWidget()
        self.layout = QVBoxLayout(self.container)
        self.layout.setContentsMargins(24, 24, 24, 24)
        self.layout.setSpacing(16)

        # Header Title
        self.header_lbl = QLabel(f"📋 {I18N.t('diag_result_title')}")
        self.header_lbl.setObjectName("sectionHeader")
        self.layout.addWidget(self.header_lbl)

        # Placeholder message when no result yet
        self.placeholder_lbl = QLabel("No diagnosis performed yet. Start a diagnosis from the Wizard or Simulation tab.")
        self.placeholder_lbl.setStyleSheet("color: #8b949e; font-size: 14px; padding: 40px;")
        self.layout.addWidget(self.placeholder_lbl)

        scroll.setWidget(self.container)
        main_layout.addWidget(scroll)

    def set_result(self, result: DiagnosisResult):
        self.result = result
        self.render_result()

    def render_result(self):
        # Clear container
        while self.layout.count() > 1:
            item = self.layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()

        if not self.result:
            self.placeholder_lbl.setVisible(True)
            return

        self.placeholder_lbl.setVisible(False)
        r = self.result

        # Critical Safety Alert Banner if Critical Severity
        if r.severity == Severity.CRITICAL:
            crit_banner = QFrame()
            crit_banner.setObjectName("safetyBanner")
            cb_layout = QHBoxLayout(crit_banner)
            alert_text = (
                "🚨 إشعار أمان حرج: أوقف الماكينة فوراً وطبق إجراءات العزل LOTO قبل أي تدخل بشري!"
                if I18N.get_lang() == "ar"
                else "🚨 CRITICAL SAFETY ALERT: Stop equipment immediately and apply Lockout/Tagout (LOTO) protocols!"
            )
            c_lbl = QLabel(alert_text)
            c_lbl.setStyleSheet("color: #ef4444; font-weight: bold; font-size: 14px;")
            cb_layout.addWidget(c_lbl)
            self.layout.addWidget(crit_banner)

        # Primary Summary Card
        summary_card = QFrame()
        summary_card.setObjectName("mainCard")
        sc_layout = QVBoxLayout(summary_card)
        sc_layout.setContentsMargins(18, 16, 18, 16)
        sc_layout.setSpacing(12)

        # Station & Fault Name
        st_name = r.station.name_ar if I18N.get_lang() == "ar" else r.station.name_en
        fault_name = r.fault_name_ar if I18N.get_lang() == "ar" else r.fault_name_en

        top_row = QHBoxLayout()
        st_badge = QLabel(f"📍 {st_name}")
        st_badge.setStyleSheet("color: #38bdf8; font-weight: bold; font-size: 14px;")
        top_row.addWidget(st_badge)

        top_row.addStretch()

        # Severity Badge
        sev_color = r.severity.color if r.severity else "#94a3b8"
        sev_label = r.severity.label_ar if I18N.get_lang() == "ar" and r.severity else (r.severity.label_en if r.severity else "N/A")
        sev_badge = QLabel(f"● {I18N.t('label_severity')}: {sev_label}")
        sev_badge.setStyleSheet(f"""
            color: {sev_color};
            background-color: {sev_color}22;
            border: 1px solid {sev_color};
            border-radius: 4px;
            padding: 4px 10px;
            font-weight: bold;
            font-size: 12px;
        """)
        top_row.addWidget(sev_badge)

        # Confidence Badge
        conf_color = "#10b981" if r.confidence_level == "HIGH" else ("#f59e0b" if r.confidence_level == "MEDIUM" else "#ef4444")
        conf_badge = QLabel(f"🎯 {I18N.t('label_confidence')}: {r.confidence_level} ({r.confidence_score}/{r.max_score} pts - {r.confidence_percentage:.1f}%)")
        conf_badge.setStyleSheet(f"""
            color: {conf_color};
            background-color: {conf_color}22;
            border: 1px solid {conf_color};
            border-radius: 4px;
            padding: 4px 10px;
            font-weight: bold;
            font-size: 12px;
        """)
        top_row.addWidget(conf_badge)

        sc_layout.addLayout(top_row)

        fault_lbl = QLabel(f"⚠️ {fault_name} ({r.fault_code})")
        fault_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #f0f6fc; margin-top: 4px;")
        sc_layout.addWidget(fault_lbl)

        self.layout.addWidget(summary_card)

        # Evidence Checklist Card
        evidence_card = QFrame()
        evidence_card.setObjectName("mainCard")
        ec_layout = QVBoxLayout(evidence_card)
        ec_layout.setContentsMargins(18, 16, 18, 16)
        ec_layout.setSpacing(8)

        ec_title = QLabel(f"🔍 {I18N.t('label_evidence')}")
        ec_title.setObjectName("cardTitle")
        ec_layout.addWidget(ec_title)

        if r.evidence:
            for item in r.evidence:
                desc = item.description_ar if I18N.get_lang() == "ar" else item.description_en
                icon = "✅" if item.is_matched else "❌"
                color = "#10b981" if item.is_matched else "#ef4444"
                row_lbl = QLabel(f"{icon} {desc}  |  Actual: {item.actual_value}  (+{item.weight} pts)")
                row_lbl.setStyleSheet(f"color: {color}; font-size: 13px; font-weight: 500;")
                ec_layout.addWidget(row_lbl)
        else:
            no_ev = QLabel("No specific condition evidence recorded.")
            no_ev.setStyleSheet("color: #8b949e;")
            ec_layout.addWidget(no_ev)

        self.layout.addWidget(evidence_card)

        # Triggered Rules & Engineering Reasoning Narrative Card
        reasoning_card = QFrame()
        reasoning_card.setObjectName("mainCard")
        rc_layout = QVBoxLayout(reasoning_card)
        rc_layout.setContentsMargins(18, 16, 18, 16)
        rc_layout.setSpacing(10)

        rc_title = QLabel(f"🧠 {I18N.t('label_reasoning')}")
        rc_title.setObjectName("cardTitle")
        rc_layout.addWidget(rc_title)

        if r.triggered_rules:
            rules_str = ", ".join(f"`{x}`" for x in r.triggered_rules)
            rules_lbl = QLabel(f"⚡ {I18N.t('label_triggered_rules')}: {rules_str}")
            rules_lbl.setStyleSheet("color: #38bdf8; font-weight: bold;")
            rc_layout.addWidget(rules_lbl)

        reason_text = r.reasoning_ar if I18N.get_lang() == "ar" else r.reasoning_en
        reason_lbl = QLabel(reason_text)
        reason_lbl.setWordWrap(True)
        reason_lbl.setStyleSheet("color: #e6edf3; font-size: 13px; line-height: 1.5; background-color: #0d1117; padding: 12px; border-radius: 6px; border: 1px solid #30363d;")
        rc_layout.addWidget(reason_lbl)

        self.layout.addWidget(reasoning_card)

        # Probable Causes & Recommended Actions
        rec_card = QFrame()
        rec_card.setObjectName("mainCard")
        rec_layout = QVBoxLayout(rec_card)
        rec_layout.setContentsMargins(18, 16, 18, 16)
        rec_layout.setSpacing(10)

        causes_title = QLabel(f"🔬 {I18N.t('label_causes')}")
        causes_title.setObjectName("cardTitle")
        rec_layout.addWidget(causes_title)

        causes_list = r.possible_causes_ar if I18N.get_lang() == "ar" else r.possible_causes_en
        for cause in causes_list:
            c_item = QLabel(f"• {cause}")
            c_item.setWordWrap(True)
            c_item.setStyleSheet("color: #c9d1d9; font-size: 13px;")
            rec_layout.addWidget(c_item)

        maint_title = QLabel(f"🔧 {I18N.t('label_maintenance')}")
        maint_title.setObjectName("cardTitle")
        maint_title.setStyleSheet("margin-top: 8px;")
        rec_layout.addWidget(maint_title)

        steps = r.recommendations_ar if I18N.get_lang() == "ar" else r.recommendations_en
        for step in steps:
            s_item = QLabel(step)
            s_item.setWordWrap(True)
            s_item.setStyleSheet("color: #10b981; font-weight: 500; font-size: 13px;")
            rec_layout.addWidget(s_item)

        self.layout.addWidget(rec_card)

        # Action Buttons Row
        action_row = QHBoxLayout()
        action_row.setSpacing(12)

        save_btn = QPushButton(f"💾 {I18N.t('btn_save_report')}")
        save_btn.setObjectName("primaryButton")
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._save_to_database)
        action_row.addWidget(save_btn)

        export_btn = QPushButton(f"📄 {I18N.t('btn_export_txt')}")
        export_btn.setObjectName("accentButton")
        export_btn.setCursor(Qt.PointingHandCursor)
        export_btn.clicked.connect(self._export_report)
        action_row.addWidget(export_btn)

        new_diag_btn = QPushButton(f"🔍 {I18N.t('btn_new_diag')}")
        new_diag_btn.setCursor(Qt.PointingHandCursor)
        new_diag_btn.clicked.connect(self.new_diagnosis_requested.emit)
        action_row.addWidget(new_diag_btn)

        action_row.addStretch()
        self.layout.addLayout(action_row)

    def _save_to_database(self):
        if self.result:
            ticket_id = self.service.save_last_diagnosis()
            msg = f"Diagnosis successfully saved to SQLite database! Maintenance Ticket #{ticket_id} created."
            if I18N.get_lang() == "ar":
                msg = f"تم حفظ التشخيص بنجاح في قاعدة البيانات SQLite وفتح تذكرة صيانة رقم #{ticket_id}."
            QMessageBox.information(self, "Success", msg)

    def _export_report(self):
        if not self.result:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Diagnostic Report",
            f"PLD_Report_{self.result.fault_code}.md",
            "Markdown Files (*.md);;Text Files (*.txt);;All Files (*)"
        )
        if file_path:
            content = ExplanationEngine.generate_narrative(self.result, lang=I18N.get_lang())
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            QMessageBox.information(self, "Exported", f"Report saved successfully:\n{file_path}")

    def refresh_language(self):
        self.header_lbl.setText(f"📋 {I18N.t('diag_result_title')}")
        if self.result:
            self.render_result()
