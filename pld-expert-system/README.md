# 🏭 PLD-EXPERT: Production Line Diagnostic & Maintenance Expert System
### نظام خبير صناعي متقدم لتشخيص أعطال وصيانة خطوط الإنتاج الآلية

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-PySide6%20%28Qt%29-green.svg)](https://pypi.org/project/PySide6/)
[![Engine](https://img.shields.io/badge/Expert%20System-Forward%20Chaining-orange.svg)]()
[![Tests](https://img.shields.io/badge/Tests-12%20Passed-brightgreen.svg)]()
[![Language](https://img.shields.io/badge/Language-Bilingual%20%28EN%20%2F%20AR%29-cyan.svg)]()

---

## 🌟 Overview | نبذة عن المشروع
**PLD-EXPERT** is a production-grade, offline industrial diagnostic expert system engineered for automated packaging and bottling production lines. Designed as an academic capstone and a realistic industrial decision-support prototype, it replicates the diagnostic decision-making of veteran plant maintenance engineers.

Instead of generic hardcoded `if/else` checks, the system is architected around a formal **Decoupled Knowledge Base**, **Forward Chaining Inference Engine**, **Conflict Resolution**, **Transparent Evidence Scoring**, and an **Explanation Engine** that produces reasoned engineering narratives and step-by-step corrective maintenance work orders in both **English and Arabic (العربية)**.

---

## 🚀 Key Features | المميزات الرئيسية

1. **Structured Knowledge Base (قاعدة معرفة منظمة)**:
   - 50+ rich industrial rules across 9 stations (Conveyor, Sensors, Feeding, Filling, Capping, Labeling, Vision Inspection, Reject Mechanism, Safety & PLC).
   - Separated into structured JSON files (`data/rules.json`, `data/questions.json`, `data/simulation_scenarios.json`).
   - Bilingual rule definitions, causes, and maintenance protocols.

2. **Forward Chaining Inference Engine (محرك استدلال أمامي)**:
   - Matches working memory facts against weighted rule conditions.
   - Derives intermediate facts for multi-pass rule chaining.
   - Conflict resolution based on specificity, severity, and confidence score.
   - Graceful fallback with missing evidence prompts (`INSUFFICIENT_EVIDENCE`).

3. **Transparent Evidence Scoring (نظام تقييم الأدلة المنطقي)**:
   - Strong evidence: `+3 pts`
   - Medium evidence: `+2 pts`
   - Weak evidence: `+1 pt`
   - Contradiction penalty: `-2 pts`
   - Outputs verifiable **HIGH / MEDIUM / LOW** confidence levels without arbitrary numbers.

4. **Smart Diagnostic Wizard (معالج تشخيص ذكي)**:
   - Dynamic question pruning: skips irrelevant questions based on previous answers (e.g., skips motor current checks if the motor is off).
   - Step-by-step guided questionnaire with live progress indicators.

5. **Modern SCADA Dark Industrial UI (واجهة صناعية حديثة)**:
   - Dark SCADA theme (`#0d1117`, `#161b22`) with responsive cards and status badges.
   - Interactive Production Line schematic flow diagram.
   - Live KPI metric cards (Total Diagnoses, Open Tickets, Critical Faults).
   - **Instant Language Switcher (EN / العربية)** in the top header.

6. **Industrial Simulation & 1-Click Demo Mode (محاكاة الأعطال ووضع العرض)**:
   - 10 real industrial fault scenarios with real PLC tag names (`MOTOR_CONVEYOR_CURRENT`, `PLC_INPUT_SENSOR`, `FILL_PUMP_RUN`).
   - Dedicated **1-Click Professor Demo Tab** for rapid academic presentations.

7. **SQLite Database & Maintenance Log (قاعدة بيانات وسجل صيانة)**:
   - 100% offline local SQLite storage (`pld_expert.db`).
   - Full diagnostic history and ticket management (`OPEN` ➔ `IN_PROGRESS` ➔ `RESOLVED`).
   - Export reports as Markdown (`.md`) or Text (`.txt`).

---

## 🏭 Production Line Stations | محطات خط الإنتاج
```
Raw Bottles ➔ [1. Feeding] ➔ [2. Conveyor] ➔ [3. Detection Sensors] ➔ [4. Liquid Filling]
                  ➔ [5. Capping] ➔ [6. Labeling] ➔ [7. Vision Quality] ➔ [8. Reject Piston] ➔ [Finished Goods]
```

---

## 📂 Project Structure | هيكل المشروع
```text
expert_system/
│
├── main.py                          # Application entry point
├── requirements.txt                 # Dependencies (PySide6-Essentials, pytest)
├── build_exe.bat                    # Script to build standalone Windows EXE
├── README.md                        # Documentation
├── docs/
│   ├── PROJECT_REPORT.md            # Comprehensive academic report
│   └── UI_DESIGN_SYSTEM.md          # Light Industrial UI/UX Design System (ISA-101)
│
├── data/
│   ├── rules.json                   # 50+ rich bilingual rules
│   ├── questions.json               # Smart branching questions
│   └── simulation_scenarios.json    # 10 industrial simulation scenarios
│
├── expert_system/
│   ├── __init__.py
│   ├── models.py                    # Fact, Condition, Rule, DiagnosisResult dataclasses
│   ├── knowledge_base.py            # Knowledge Base loader and indexer
│   ├── inference_engine.py          # Forward Chaining inference engine
│   ├── scoring.py                   # Transparent evidence scoring (+3, +2, +1, -2)
│   ├── explanation_engine.py        # Logic reasoning & maintenance report generator
│   └── smart_wizard.py              # Smart question flow & branching logic
│
├── database/
│   ├── __init__.py
│   └── db_manager.py                # SQLite database manager
│
├── app/
│   ├── __init__.py
│   ├── i18n.py                      # Central English/Arabic localization helper
│   ├── plc_interface.py             # Industrial Tag models & extensible Modbus/OPC-UA stubs
│   ├── services/
│   │   ├── diagnostic_service.py    # Bridge between UI, expert system & DB
│   │   └── simulation_service.py    # Tag simulation & scenario injector
│   └── ui/
│       ├── styles.py                # SCADA Dark QSS theme
│       ├── main_window.py           # Main window container with sidebar
│       ├── widgets/
│       │   ├── header_widget.py     # Top status bar with live indicators
│       │   ├── station_card.py      # Interactive station node card
│       │   └── stat_card.py         # KPI stat card
│       └── views/
│           ├── dashboard_view.py    # Overview dashboard
│           ├── line_view.py         # Production line visual schematic
│           ├── wizard_view.py       # Step-by-step diagnostic questionnaire
│           ├── result_view.py       # Diagnosis conclusion, causes & maintenance plan
│           ├── simulation_view.py   # Fault scenario injector & tag table
│           ├── demo_view.py         # 1-Click Professor Evaluation demo
│           ├── history_view.py      # Diagnostic history table
│           └── maintenance_view.py  # Maintenance ticket tracker
│
└── tests/
    ├── test_knowledge_base.py       # Rule schema & loading tests
    ├── test_inference_engine.py     # Forward chaining tests across stations
    └── test_scoring.py              # Scoring & SQLite database tests
```

---

## ⚙️ Installation & Running | التثبيت والتشغيل

### Prerequisites
- Python 3.10+ (tested on Python 3.10, 3.11, 3.12, 3.14)
- Windows, macOS, or Linux (Offline capable)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run Application
```bash
python main.py
```

### Step 3: Run Unit Test Suite
```bash
python -m pytest tests/ -v
```

---

## 📦 Building Standalone Executable (.exe) | تحويل المشروع إلى EXE
To generate a standalone Windows executable that runs without Python:
1. Double-click **`build_exe.bat`** (or run `python -m PyInstaller build_exe.bat` commands).
2. The executable will be created in **`dist/PLD-EXPERT/PLD-EXPERT.exe`**.

---

## 🎯 Example Diagnosis Walkthrough | مثال على التشخيص
1. **Open Wizard**: Select **Conveyor Subsystem**.
2. **Answer Questions**:
   - *Is conveyor motor running?* ➔ **YES**
   - *What is motor current status?* ➔ **Excessive / High (>6.0 A)**
   - *Is the belt moving?* ➔ **NO**
3. **Inference Result**:
   - **Fault**: `FLT-CNV-JAM` (Conveyor Mechanical Jam / Blockage)
   - **Severity**: `HIGH`
   - **Confidence**: `HIGH (8/8 pts - 100%)`
   - **Triggered Rule**: `R-CNV-001`
   - **Engineering Reasoning**: *The motor draws excessive current but belt is stationary, confirming a physical obstruction.*
   - **Action Plan**:
     1. Stop conveyor and execute Lockout/Tagout (LOTO).
     2. Visually inspect track for fallen container shards.
     3. Decouple chain and rotate shaft manually.
     4. Clear obstruction and reset VFD thermal trip.
