"""
PLD-EXPERT: Internationalization (i18n) Engine
Central localization dictionary and state manager for seamless English <-> Arabic toggle.
"""

from typing import Callable, Dict, List


class I18N:
    _current_lang = "en"  # "en" or "ar"
    _listeners: List[Callable[[str], None]] = []

    TRANSLATIONS = {
        # App Title & Navigation
        "app_title": {"en": "PLD-EXPERT | Industrial Diagnostic System", "ar": "PLD-EXPERT | النظام الخبير لتشخيص خطوط الإنتاج"},
        "app_subtitle": {"en": "Production Line Diagnostic & Maintenance Expert System", "ar": "نظام خبير لتشخيص أعطال وصيانة خطوط الإنتاج الآلية"},
        "nav_dashboard": {"en": "Dashboard Overview", "ar": "لوحة المؤشرات العامة"},
        "nav_line": {"en": "Production Line Schematic", "ar": "مخطط خط الإنتاج"},
        "nav_wizard": {"en": "Diagnostic Wizard", "ar": "معالج التشخيص الذكي"},
        "nav_simulation": {"en": "Fault Simulation", "ar": "محاكاة الأعطال الصناعية"},
        "nav_demo": {"en": "Demo Mode (1-Click)", "ar": "العرض التقديمي (Demo Mode)"},
        "nav_history": {"en": "Diagnostic History", "ar": "سجل التشخيصات السابقة"},
        "nav_maintenance": {"en": "Maintenance Tickets", "ar": "سجل وتذاكر الصيانة"},
        "nav_kb": {"en": "Knowledge Base", "ar": "قاعدة المعرفة"},
        "lang_switch_btn": {"en": "العربية", "ar": "English"},

        # Header Status
        "status_line_running": {"en": "LINE RUNNING", "ar": "الخط في وضع التشغيل"},
        "status_line_degraded": {"en": "MAINTENANCE REQUIRED", "ar": "يلزم إجراء صيانة"},
        "status_line_fault": {"en": "LINE FAULT INTERLOCK", "ar": "توقف طارئ لعطل بالخط"},
        "status_mode_offline": {"en": "OFFLINE SECURE", "ar": "تشغيل محلي غير متصل"},
        "active_alarms": {"en": "Active Alarms", "ar": "الإنذارات النشطة"},
        "system_health": {"en": "System Health", "ar": "كفاءة النظام"},

        # Dashboard KPIs
        "kpi_total_diagnoses": {"en": "Total Diagnoses", "ar": "إجمالي التشخيصات"},
        "kpi_open_tickets": {"en": "Open Maintenance", "ar": "تذاكر صيانة مفتوحة"},
        "kpi_in_progress": {"en": "In Progress", "ar": "قيد المعالجة"},
        "kpi_critical_alarms": {"en": "Critical Faults", "ar": "أعطال حرجة"},
        "quick_actions": {"en": "Quick Actions", "ar": "إجراءات سريعة"},
        "btn_start_wizard": {"en": "Start Diagnostic Wizard", "ar": "بدء معالج التشخيص"},
        "btn_run_sim": {"en": "Open Simulation Mode", "ar": "فتح وضع المحاكاة"},
        "btn_run_demo": {"en": "Launch Evaluation Demo", "ar": "بدء العرض السريع"},

        # Production Stations
        "station_feeding": {"en": "Bottle Feeding", "ar": "تغذية القوارير"},
        "station_conveyor": {"en": "Conveyor Subsystem", "ar": "سير الناقل"},
        "station_detection": {"en": "Bottle Detection", "ar": "حساسات الكشف"},
        "station_filling": {"en": "Filling Station", "ar": "محطة التعبئة"},
        "station_capping": {"en": "Capping Station", "ar": "محطة تركيب الأغطية"},
        "station_labeling": {"en": "Labeling Station", "ar": "محطة الملصقات"},
        "station_vision": {"en": "Vision Inspection", "ar": "الفحص البصري الذكي"},
        "station_reject": {"en": "Reject Mechanism", "ar": "نظام الاستبعاد"},
        "station_safety_plc": {"en": "Safety & PLC Control", "ar": "نظام الأمان والـ PLC"},

        # Station Statuses
        "st_running": {"en": "RUNNING", "ar": "يعمل"},
        "st_warning": {"en": "WARNING", "ar": "تحذير"},
        "st_fault": {"en": "FAULT", "ar": "عطل"},
        "st_offline": {"en": "OFFLINE", "ar": "متوقف"},

        # Wizard
        "wizard_title": {"en": "Smart Diagnostic Wizard", "ar": "معالج التشخيص الذكي"},
        "wizard_step1_prompt": {"en": "Select the station experiencing abnormal behavior or stoppage:", "ar": "اختر المحطة التي تواجه توقفاً أو سلوكاً غير طبيعي:"},
        "btn_next": {"en": "Next Question →", "ar": "السؤال التالي ←"},
        "btn_prev": {"en": "← Previous", "ar": "السابق →"},
        "btn_finish_diag": {"en": "Run Expert Inference ⚡", "ar": "تنفيذ الاستدلال الخبير ⚡"},
        "btn_reset": {"en": "Reset", "ar": "إعادة ضبط"},
        "question_progress": {"en": "Diagnostic Step", "ar": "خطوة التشخيص"},
        "btn_yes": {"en": "YES (True)", "ar": "نعم (صحيح)"},
        "btn_no": {"en": "NO (False)", "ar": "لا (غير صحيح)"},

        # Diagnosis Results
        "diag_result_title": {"en": "Diagnostic & Maintenance Outcome", "ar": "نتيجة التشخيص وخطة الصيانة"},
        "label_station": {"en": "Station / Subsystem", "ar": "المحطة / النظام الفرعي"},
        "label_fault": {"en": "Identified Fault", "ar": "العطل المحدد"},
        "label_severity": {"en": "Severity Level", "ar": "مستوى الخطورة"},
        "label_confidence": {"en": "Diagnostic Confidence", "ar": "مستوى الثقة"},
        "label_score": {"en": "Evidence Score", "ar": "نقاط الأدلة"},
        "label_triggered_rules": {"en": "Triggered Inference Rules", "ar": "قواعد الاستدلال المفعلة"},
        "label_evidence": {"en": "Verified Evidence Trail", "ar": "سلسلة الأدلة المؤكدة"},
        "label_reasoning": {"en": "Engineering Reasoning Narrative", "ar": "التفسير المنطقي الهندسي"},
        "label_causes": {"en": "Probable Root Causes", "ar": "الأسباب الجذرية المحتملة"},
        "label_maintenance": {"en": "Actionable Maintenance Recommendations", "ar": "توصيات وإجراءات الصيانة المقترحة"},
        "btn_save_report": {"en": "Save to Database & Log Ticket", "ar": "حفظ في السجل وفتح تذكرة"},
        "btn_export_txt": {"en": "Export Diagnostic Report (.md / .txt)", "ar": "تصدير التقرير (.md / .txt)"},
        "btn_new_diag": {"en": "Start New Diagnosis", "ar": "تشخيص جديد"},

        # Simulation & Demo
        "sim_title": {"en": "Industrial Fault Scenario Simulator", "ar": "محاكي سيناريوهات الأعطال الصناعية"},
        "sim_subtitle": {"en": "Inject simulated real-world faults with industrial PLC tag values to validate the Expert System.", "ar": "حقن أعطال واقعية مع قيم متغيرات الـ PLC لاختبار محرك الاستدلال."},
        "btn_inject_run": {"en": "Inject Fault & Execute Inference", "ar": "حقن العطل وتشغيل الاستدلال"},
        "tags_view_title": {"en": "Simulated Industrial PLC / Sensor Tags", "ar": "متغيرات الـ PLC والحساسات المحاكاة"},

        # Safety Disclaimer
        "safety_disclaimer": {
            "en": "SAFETY NOTICE: PLD-EXPERT is a diagnostic decision-support system. It does not replace certified plant safety protocols, Lockout/Tagout (LOTO), or qualified technical personnel.",
            "ar": "تنبيه أمان: نظام PLD-EXPERT هو أداة دعم قرار تشخيصية، ولا يغني عن تطبيق إجراءات السلامة الصناعية والعزل (LOTO) أو الفنيين المؤهلين."
        }
    }

    @classmethod
    def get_lang(cls) -> str:
        return cls._current_lang

    @classmethod
    def current_lang(cls) -> str:
        return cls._current_lang

    @classmethod
    def set_lang(cls, lang: str):
        if lang in ["en", "ar"] and lang != cls._current_lang:
            cls._current_lang = lang
            for cb in cls._listeners:
                try:
                    cb(lang)
                except Exception:
                    pass

    @classmethod
    def toggle_lang(cls):
        new_lang = "ar" if cls._current_lang == "en" else "en"
        cls.set_lang(new_lang)

    @classmethod
    def register_listener(cls, callback: Callable[[str], None]):
        if callback not in cls._listeners:
            cls._listeners.append(callback)

    @classmethod
    def t(cls, key: str) -> str:
        entry = cls.TRANSLATIONS.get(key)
        if entry:
            return entry.get(cls._current_lang, entry.get("en", key))
        return key
