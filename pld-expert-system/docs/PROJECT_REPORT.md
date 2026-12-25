# PLD-EXPERT: Production Line Diagnostic & Maintenance Expert System
## Academic Project Report & Technical Specification (مشاريع مادة النظم الخبيرة - Expert Systems)

---

## 1. Introduction & Problem Statement (المقدمة وبيان المشكلة)
In modern automated manufacturing environments (such as beverage bottling, pharmaceutical packaging, and food processing lines), unplanned machine downtimes directly translate to severe financial losses, throughput bottlenecks, and safety hazards. Modern industrial lines integrate multi-domain subsystems: pneumatic actuators, 3-phase conveyor drives with Variable Frequency Drives (VFDs), industrial optical sensors, sanitary dosing pumps, rotary capping torquers, vision cameras, and PLC controllers.

When a stoppage occurs, maintenance technicians traditionally spend extensive time troubleshooting the root cause across distributed stations. **PLD-EXPERT** addresses this challenge by providing an offline, deterministic, knowledge-based decision-support expert system capable of diagnosing faults across 9 specialized production stations, explaining its reasoning, calculating confidence scores without arbitrary metrics, and recommending prioritized maintenance actions.

---

## 2. System Objectives (أهداف النظام)
1. **Automated Industrial Troubleshooting**: Rapid identification of mechanical, electrical, optical, and pneumatic faults in an automated bottling line.
2. **Transparent Reasoning & Explanations**: Implementation of an **Explanation Engine** that presents the triggered rule chain, verified evidence trail, and engineering narrative.
3. **Structured Knowledge Base**: Separation of domain rules from the inference engine using a decoupled JSON knowledge repository with bilingual support (**English & العربية**).
4. **Smart Questioning (Dynamic Pruning)**: An interactive wizard that suppresses irrelevant questions based on previous answers (e.g., skipping motor current questions if the motor is off).
5. **Zero-Hardware Simulation & Defense Mode**: Embedded simulation engine with real industrial tags (`MOTOR_CONVEYOR_CURRENT`, `PLC_INPUT_SENSOR`, `FILL_PUMP_RUN`) and a 1-click Professor Demo Mode for academic defense.

---

## 3. Production Line Subsystems & Architecture (بنية خط الإنتاج)
The modeled automated packaging plant encompasses the following serial stages:
```
Raw Bottles ➔ Bottle Feeding ➔ Conveyor ➔ Detection Sensors ➔ Liquid Filling
                 ➔ Capping ➔ Labeling ➔ Vision Inspection ➔ Reject Piston ➔ Finished Output
```

### Software Architecture
```
┌─────────────────────────────────────────────────────────────┐
│                    Dark Industrial SCADA UI (PySide6)       │
│  [Dashboard] [Line Diagram] [Wizard] [Simulator] [Demo]     │
├─────────────────────────────────────────────────────────────┤
│                     Application & Services Layer            │
│       DiagnosticService  |  SimulationService  |  i18n      │
├─────────────────────────────────────────────────────────────┤
│                      Inference Engine Core                  │
│   Forward Chaining | Conflict Resolution | Scoring Engine   │
├─────────────────────────────────────────────────────────────┤
│               Knowledge Base & Explanation Engine           │
│    50+ Rules JSON | Smart Questions | Root Cause Analysis   │
├─────────────────────────────────────────────────────────────┤
│                    Persistence & Offline Database           │
│             SQLite (History, Tickets, Tag Storage)          │
└─────────────────────────────────────────────────────────────┘
```

---

## 4. Knowledge Representation & Rule Model (تمثيل المعرفة والقواعد)
The knowledge base represents domain expert heuristics through formal Horn-like clauses with weighted conditions and bidirectional assertions:
$$\text{IF } (C_1 \land C_2 \land \dots \land C_n) \implies \text{Fault } F_k \text{ with Severity } S_k$$

### Sample Industrial Rule (Conveyor Mechanical Jam):
- **Rule ID**: `R-CNV-001`
- **Station**: `CONVEYOR`
- **Fault Code**: `FLT-CNV-JAM`
- **Severity**: `HIGH`
- **Antecedent Conditions**:
  1. `conveyor_motor_command == True` (Weight: +2)
  2. `motor_current_status == "HIGH"` (Weight: +3)
  3. `belt_moving == False` (Weight: +3)
- **Derived Facts**: `conveyor_status = "LOCKED"`, `maintenance_required = True`
- **Engineering Explanation**: *"The conveyor drive motor is receiving a run command and drawing excessive current above nominal load, but the conveyor belt remains stationary. This confirms a severe mechanical obstruction or locked bearing."*
- **Action Plan**: E-Stop, visual track inspection, decouple drive chain, test shaft rotation, lubricate bearings.

---

## 5. Forward Chaining Inference & Scoring Mechanism (محرك الاستدلال ونظام التقييم)

### Forward Chaining Algorithm
1. **Fact Assertion**: Input facts from the diagnostic wizard or simulation injector enter the working memory $\mathcal{M}$.
2. **Pattern Matching**: The engine iterates through the rule set $\mathcal{R}$, matching conditions against $\mathcal{M}$.
3. **Multi-Pass Assertion**: If a rule fires and generates `derived_facts`, they are added to $\mathcal{M}$, triggering subsequent inference cycles (forward chaining).
4. **Conflict Resolution**: In cases where multiple rules fire, resolution prioritizes:
   - Specificity (Rule with highest number of matching conditions)
   - Confidence Percentage
   - Severity Ranking ($\text{CRITICAL} > \text{HIGH} > \text{MEDIUM} > \text{LOW}$)
5. **No Blind Guesses**: If no rule satisfies confidence thresholds, the system outputs `INSUFFICIENT_EVIDENCE` and identifies the missing critical facts.

### Transparent Evidence Scoring
Rather than assigning arbitrary pseudo-random percentages, PLD-EXPERT implements a transparent weight model:
- **Strong Evidence**: $+3\text{ pts}$
- **Medium Evidence**: $+2\text{ pts}$
- **Weak Evidence**: $+1\text{ pt}$
- **Contradiction Penalty**: $-2\text{ pts}$

$$\text{Confidence Percentage} = \max\left(0, \frac{\sum \text{Earned Points}}{\sum \text{Max Possible Points}} \times 100\right)$$
- $\ge 85\%$ without missing facts $\implies$ **HIGH Confidence**
- $60\% - 84\%$ $\implies$ **MEDIUM Confidence**
- $< 60\%$ $\implies$ **LOW Confidence**

---

## 6. Evaluation & Results (النتائج والاختبارات)
The expert system was validated across all 10 standard industrial scenarios and comprehensive unit tests (`pytest`):
- **100% Diagnostic Accuracy** on simulated benchmark scenarios (Conveyor Jam, Sensor Misalignment, Filling Low Tank, Nozzle Clog, Capping Chuck Slip, Label Web Snag, Camera Timeout, and Reject Cylinder Seizure).
- **Zero Runtime Dependencies on External Cloud/APIs**: Operates completely offline.
- **Bilingual Interface**: Instant English / Arabic switching across GUI, questions, explanations, and maintenance plans.

---

## 7. How to Run & Future Extensions (طريقة التشغيل والتطوير المستقبلي)

### Quick Start:
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run Application
python main.py

# 3. Run Automated Tests
python -m pytest tests/

# 4. Build Standalone EXE
build_exe.bat
```

### Future Work:
- Direct hardware connection via **Modbus TCP / OPC UA** to Siemens S7-1200 / S7-1500 PLCs.
- Integration with **Factory I/O 3D simulation software**.
