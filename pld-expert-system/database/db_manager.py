"""
PLD-EXPERT: SQLite Database Manager
Stores diagnostic history, maintenance tickets, and provides analytics querying.
"""

import json
import os
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional
from expert_system.models import DiagnosisResult, Severity, StationID


class DatabaseManager:
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "pld_expert.db")
        self.db_path = db_path
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        conn = self.get_connection()
        try:
            cursor = conn.cursor()

            # Diagnostic History Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS diagnostic_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    station TEXT NOT NULL,
                    fault_code TEXT,
                    fault_name_en TEXT,
                    fault_name_ar TEXT,
                    severity TEXT,
                    confidence_level TEXT,
                    confidence_score INTEGER,
                    confidence_pct REAL,
                    technician TEXT,
                    facts_json TEXT,
                    reasoning_en TEXT,
                    reasoning_ar TEXT,
                    recommendations_json TEXT
                )
            """)

            # Maintenance Tickets Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS maintenance_tickets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    history_id INTEGER,
                    created_at TEXT NOT NULL,
                    station TEXT NOT NULL,
                    fault_code TEXT,
                    fault_name TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    technician TEXT,
                    status TEXT NOT NULL DEFAULT 'OPEN', -- OPEN, IN_PROGRESS, RESOLVED
                    action_taken TEXT,
                    resolved_at TEXT,
                    notes TEXT,
                    FOREIGN KEY(history_id) REFERENCES diagnostic_history(id)
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def save_diagnosis(self, result: DiagnosisResult, facts: Dict[str, Any]) -> int:
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            timestamp = result.timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute("""
                INSERT INTO diagnostic_history (
                    timestamp, station, fault_code, fault_name_en, fault_name_ar,
                    severity, confidence_level, confidence_score, confidence_pct,
                    technician, facts_json, reasoning_en, reasoning_ar, recommendations_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                timestamp,
                result.station.value,
                result.fault_code or "NONE",
                result.fault_name_en or "Unknown",
                result.fault_name_ar or "غير معروف",
                result.severity.value if result.severity else "LOW",
                result.confidence_level,
                result.confidence_score,
                result.confidence_percentage,
                result.technician,
                json.dumps(facts, ensure_ascii=False),
                result.reasoning_en,
                result.reasoning_ar,
                json.dumps(result.recommendations_en, ensure_ascii=False)
            ))
            history_id = cursor.lastrowid

            # Automatically create a maintenance ticket if a fault was diagnosed
            if result.status == "DIAGNOSED" and result.fault_code != "FLT-NONE":
                cursor.execute("""
                    INSERT INTO maintenance_tickets (
                        history_id, created_at, station, fault_code, fault_name,
                        severity, technician, status, action_taken, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    history_id,
                    timestamp,
                    result.station.value,
                    result.fault_code,
                    result.fault_name_en,
                    result.severity.value if result.severity else "MEDIUM",
                    result.technician,
                    "OPEN",
                    result.recommendations_en[0] if result.recommendations_en else "Pending Inspection",
                    ""
                ))

            conn.commit()
            return history_id
        finally:
            conn.close()

    def get_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM diagnostic_history ORDER BY id DESC LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def get_tickets(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            if status:
                cursor.execute("""
                    SELECT * FROM maintenance_tickets WHERE status = ? ORDER BY id DESC
                """, (status,))
            else:
                cursor.execute("""
                    SELECT * FROM maintenance_tickets ORDER BY id DESC
                """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def update_ticket_status(self, ticket_id: int, new_status: str, action_taken: str = "", notes: str = ""):
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            resolved_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if new_status == "RESOLVED" else None
            cursor.execute("""
                UPDATE maintenance_tickets
                SET status = ?, action_taken = COALESCE(NULLIF(?, ''), action_taken),
                    notes = COALESCE(NULLIF(?, ''), notes), resolved_at = ?
                WHERE id = ?
            """, (new_status, action_taken, notes, resolved_at, ticket_id))
            conn.commit()
        finally:
            conn.close()

    def get_stats(self) -> Dict[str, Any]:
        conn = self.get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM diagnostic_history")
            total_diagnoses = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM maintenance_tickets WHERE status = 'OPEN'")
            open_tickets = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM maintenance_tickets WHERE status = 'IN_PROGRESS'")
            in_progress_tickets = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM maintenance_tickets WHERE status = 'RESOLVED'")
            resolved_tickets = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM diagnostic_history WHERE severity = 'CRITICAL'")
            critical_faults = cursor.fetchone()[0]

            return {
                "total_diagnoses": total_diagnoses,
                "open_tickets": open_tickets,
                "in_progress_tickets": in_progress_tickets,
                "resolved_tickets": resolved_tickets,
                "critical_faults": critical_faults
            }
        finally:
            conn.close()
