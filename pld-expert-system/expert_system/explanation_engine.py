"""
PLD-EXPERT: Explanation Engine
Generates detailed human-readable and technician-focused reasoning traces,
evidence tables, root cause analyses, and printable maintenance reports in EN & AR.
"""

from typing import Dict, Any
from .models import DiagnosisResult, Severity


class ExplanationEngine:
    @staticmethod
    def generate_narrative(result: DiagnosisResult, lang: str = "en") -> str:
        """
        Generates a structured engineering explanation of how the diagnosis was reached.
        """
        if lang == "ar":
            lines = [
                f"### تقرير تشخيص النظام الخبير - {result.station.name_ar}",
                f"**حالة التشخيص:** {result.status}",
                f"**العطل المكتشف:** {result.fault_name_ar} (`{result.fault_code}`)",
                f"**مستوى الخطورة:** {result.severity.label_ar if result.severity else 'غير محدد'}",
                f"**مستوى الثقة في التشخيص:** {result.confidence_level} ({result.confidence_score}/{result.max_score} نقطة - {result.confidence_percentage:.1f}%)",
                "",
                "#### القواعد المفعلة (Triggered Rules):",
            ]
            if result.triggered_rules:
                lines.append(", ".join(f"`{r}`" for r in result.triggered_rules))
            else:
                lines.append("لا توجد قواعد مطابقة بالكامل.")

            lines.append("\n#### الأدلة والأعراض المؤكدة (Evidence Trail):")
            for item in result.evidence:
                mark = "✓" if item.is_matched else "✗"
                lines.append(f"- {mark} {item.description_ar} (القيمة الحالية: `{item.actual_value}` | وزن الدليل: +{item.weight})")

            lines.append("\n#### التفسير المنطقي الهندسي (Engineering Reasoning):")
            lines.append(result.reasoning_ar)

            lines.append("\n#### الأسباب المحتملة (Probable Root Causes):")
            for cause in result.possible_causes_ar:
                lines.append(f"- {cause}")

            lines.append("\n#### خطة وإجراءات الصيانة المقترحة (Maintenance Action Plan):")
            for step in result.recommendations_ar:
                lines.append(f"{step}")

            if result.severity == Severity.CRITICAL:
                lines.append("\n> **تنبيه أمان حرج:** يجب إيقاف الماكينة وتطبيق إجراءات العزل والسلامة (LOTO) قبل التدخل الميكانيكي.")

            return "\n".join(lines)
        else:
            lines = [
                f"### Expert System Diagnostic Report - {result.station.name_en}",
                f"**Diagnosis Status:** {result.status}",
                f"**Identified Fault:** {result.fault_name_en} (`{result.fault_code}`)",
                f"**Severity Level:** {result.severity.label_en if result.severity else 'N/A'}",
                f"**Confidence Level:** {result.confidence_level} ({result.confidence_score}/{result.max_score} pts - {result.confidence_percentage:.1f}%)",
                "",
                "#### Triggered Rules:",
            ]
            if result.triggered_rules:
                lines.append(", ".join(f"`{r}`" for r in result.triggered_rules))
            else:
                lines.append("No full rule activation.")

            lines.append("\n#### Verified Evidence Trail:")
            for item in result.evidence:
                mark = "✓" if item.is_matched else "✗"
                lines.append(f"- {mark} {item.description_en} (Actual value: `{item.actual_value}` | Weight: +{item.weight})")

            lines.append("\n#### Engineering Reasoning:")
            lines.append(result.reasoning_en)

            lines.append("\n#### Probable Root Causes:")
            for cause in result.possible_causes_en:
                lines.append(f"- {cause}")

            lines.append("\n#### Recommended Maintenance Action Plan:")
            for step in result.recommendations_en:
                lines.append(f"{step}")

            if result.severity == Severity.CRITICAL:
                lines.append("\n> **CRITICAL SAFETY ALERT:** Stop line immediately and execute Lockout/Tagout (LOTO) before manual intervention.")

            return "\n".join(lines)
