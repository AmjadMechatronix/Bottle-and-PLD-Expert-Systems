"""
PLD-EXPERT: Industrial Tag & PLC Communication Abstraction
Defines industrial tag data models, simulated PLC layer, and extensible Modbus / OPC UA stubs.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class TagDataType(str, Enum):
    BOOL = "BOOL"
    INT = "INT"
    REAL = "REAL"
    STRING = "STRING"


@dataclass
class IndustrialTag:
    name: str
    data_type: TagDataType
    value: Any
    unit: str = ""
    description_en: str = ""
    description_ar: str = ""
    address: str = ""
    last_updated: str = field(default_factory=lambda: datetime.now().strftime("%H:%M:%S.%f")[:-3])

    def update(self, new_value: Any):
        self.value = new_value
        self.last_updated = datetime.now().strftime("%H:%M:%S.%f")[:-3]


class BasePLCInterface:
    """Abstract interface for plant floor PLC / Fieldbus communication."""
    def connect(self) -> bool:
        raise NotImplementedError

    def disconnect(self):
        raise NotImplementedError

    def read_tag(self, tag_name: str) -> Optional[IndustrialTag]:
        raise NotImplementedError

    def write_tag(self, tag_name: str, value: Any) -> bool:
        raise NotImplementedError

    def get_all_tags(self) -> Dict[str, IndustrialTag]:
        raise NotImplementedError


class SimulatedPLCInterface(BasePLCInterface):
    """
    Simulation Driver providing realistic PLC Tag values for the bottling production line.
    Allows zero-hardware academic demonstrations and live fault scenario injection.
    """
    def __init__(self):
        self.connected = True
        self.tags: Dict[str, IndustrialTag] = {}
        self._init_default_tags()

    def _init_default_tags(self):
        default_defs = [
            # Conveyor Subsystem
            ("MOTOR_CONVEYOR_RUN", TagDataType.BOOL, True, "", "Conveyor Motor Run Command", "أمر تشغيل محرك السير", "DB10.DBX0.0"),
            ("MOTOR_CONVEYOR_CURRENT", TagDataType.REAL, 3.2, "A", "Conveyor Motor Current", "تيار محرك السير", "DB10.DBD2"),
            ("CONVEYOR_BELT_MOVING", TagDataType.BOOL, True, "", "Belt Motion Optical Feedback", "تأكيد حركة السير", "DB10.DBX6.0"),
            ("CONVEYOR_SPEED_ACTUAL", TagDataType.REAL, 120.0, "BPM", "Line Linear Speed BPM", "سرعة الخط بالزجاجات/دقيقة", "DB10.DBD8"),
            ("CONVEYOR_VFD_FAULT", TagDataType.BOOL, False, "", "VFD Fault Trip Contact", "تماس عطل مغير السرعة", "DB10.DBX12.0"),

            # Sensors & Detection
            ("SENSOR_BOTTLE_PRESENT", TagDataType.BOOL, True, "", "Infeed Bottle Photoelectric Sensor", "حساس كشف الزجاجة بالدخول", "I0.0"),
            ("SENSOR_24V_SUPPLY", TagDataType.REAL, 24.1, "VDC", "Sensor Auxiliary Supply Voltage", "جهد تغذية الحساس 24V", "IW64"),
            ("PLC_INPUT_SENSOR_BIT", TagDataType.BOOL, True, "", "PLC Infeed Digital Input Register", "بت دخل الـ PLC للحساس", "I0.1"),

            # Filling Station
            ("FILL_STATION_AUTO_ENABLE", TagDataType.BOOL, True, "", "Filling Auto Cycle Active", "تفعيل دورة التعبئة التلقائية", "DB20.DBX0.0"),
            ("TANK_LEVEL_ANALOG_PCT", TagDataType.REAL, 68.5, "%", "Buffer Tank Level Transmitter", "مستوى خزان التعبئة", "DB20.DBD2"),
            ("FILL_PUMP_RUN_CMD", TagDataType.BOOL, True, "", "Filling Pump Running Status", "حالة دوران مضخة التعبئة", "DB20.DBX6.0"),
            ("FILL_VALVE_SOLENOID_24V", TagDataType.BOOL, True, "", "Dispensing Nozzle Solenoid Output", "خرج بلف التعبئة الهوائي", "Q0.2"),
            ("NOZZLE_PRESSURE_BAR", TagDataType.REAL, 2.1, "bar", "Dispensing Manifold Pressure", "ضغط خط فوهات التعبئة", "DB20.DBD8"),
            ("FLOWMETER_RATE_LPM", TagDataType.REAL, 4.5, "L/min", "Liquid Flowmeter Flow Rate", "معدل تدفق السائل", "DB20.DBD12"),

            # Capping Station
            ("CAP_STATION_ENABLED", TagDataType.BOOL, True, "", "Capping Turret Enabled", "جاهزية محطة تركيب الأغطية", "DB30.DBX0.0"),
            ("BOTTLE_IN_CAP_STARWHEEL", TagDataType.BOOL, True, "", "Bottle Indexed in Capping Pocket", "استقرار الزجاجة في جيب الإغلاق", "I1.2"),
            ("CAP_CHUTE_OPTICAL_SENSOR", TagDataType.BOOL, True, "", "Cap Ready in Feed Chute Sensor", "حساس وجود غطاء في مجرى التلقيم", "I1.3"),
            ("CAP_SPINDLE_MOTOR_RUN", TagDataType.BOOL, True, "", "Capping Chuck Rotation Motor", "محرك دوران رأس الإغلاق", "Q1.0"),
            ("TORQUE_TRANSDUCER_NM", TagDataType.REAL, 2.2, "Nm", "Applied Capping Torque", "عزم ربط الغطاء المطبق", "DB30.DBD4"),

            # Labeling Station
            ("LABELER_AUTO_RUN", TagDataType.BOOL, True, "", "Labeling Head Auto Mode", "وضع التشغيل لماكينة الملصقات", "DB40.DBX0.0"),
            ("LABEL_DANCER_ARM_TENSION", TagDataType.BOOL, True, "", "Label Web Dancer Arm Tension OK", "شد شريط الملصقات سليم", "I2.0"),
            ("LABEL_FORK_SENSOR_ACTIVE", TagDataType.BOOL, True, "", "Label Optical Gap Fork Sensor", "حساس فواصل الملصقات الضوئي", "I2.1"),
            ("LABEL_APPLIED_STATUS", TagDataType.BOOL, True, "", "Label Dispensed on Container", "تأكيد وضع الملصق على العبوة", "I2.2"),
            ("LABEL_ALIGNMENT_STATUS", TagDataType.STRING, "STRAIGHT", "", "Label Application Quality Metric", "مؤشر استقامة وضع الملصق", "DB40.DBB6"),

            # Vision Inspection
            ("VISION_PC_ONLINE", TagDataType.BOOL, True, "", "Vision System Controller Communication", "اتصال كمبيوتر الرؤية الصناعية", "DB50.DBX0.0"),
            ("CAMERA_24V_POWER_OK", TagDataType.BOOL, True, "", "Camera 24VDC Power OK", "تغذية الكاميرا 24V سليمة", "I3.0"),
            ("CAMERA_ETH_LINK_ACTIVE", TagDataType.BOOL, True, "", "GigE Vision Network Link Active", "اتصال كابل شبكة الكاميرا", "I3.1"),
            ("VISION_STROBE_LIGHT_OK", TagDataType.BOOL, True, "", "LED Strobe Lighting Pulse OK", "نبضة وميض إضاءة الفلاش", "I3.2"),
            ("VISION_INSPECTION_RESULT", TagDataType.STRING, "PASS", "", "Inspection Pass/Fail Verdict", "نتيجة الفحص البصري", "DB50.DBB4"),

            # Reject System
            ("REJECT_PLC_OUTPUT_CMD", TagDataType.BOOL, False, "", "Reject Solenoid Cylinder Trigger", "أمر استبعاد العبوة المعيبة", "Q3.0"),
            ("REJECT_CYLINDER_EXT_SENSOR", TagDataType.BOOL, False, "", "Reject Pusher Full Extension Sensor", "حساس خروج بستم الاستبعاد", "I3.4"),
            ("REJECT_BIN_FULL_SENSOR", TagDataType.BOOL, False, "", "Reject Collection Tote Full Alarm", "إنذار امتلاء صندوق الاستبعاد", "I3.5"),

            # Safety & Master Control
            ("PLC_SAFETY_CHAIN_OK", TagDataType.BOOL, True, "", "Dual-Channel Safety Relay Status", "ريليه الأمان الرئيسي", "I4.0"),
            ("MAIN_AIR_HEADER_BAR", TagDataType.REAL, 6.5, "bar", "Factory Main Compressed Air Supply", "ضغط خط الهواء الرئيسي", "IW70"),
            ("CABINET_TEMPERATURE_C", TagDataType.REAL, 32.5, "°C", "Control Cabinet Internal Temperature", "درجة حرارة لوحة الكهرباء", "IW72")
        ]

        for name, dtype, val, unit, desc_en, desc_ar, addr in default_defs:
            self.tags[name] = IndustrialTag(
                name=name,
                data_type=dtype,
                value=val,
                unit=unit,
                description_en=desc_en,
                description_ar=desc_ar,
                address=addr
            )

    def connect(self) -> bool:
        self.connected = True
        return True

    def disconnect(self):
        self.connected = False

    def read_tag(self, tag_name: str) -> Optional[IndustrialTag]:
        return self.tags.get(tag_name)

    def write_tag(self, tag_name: str, value: Any) -> bool:
        if tag_name in self.tags:
            self.tags[tag_name].update(value)
            return True
        return False

    def get_all_tags(self) -> Dict[str, IndustrialTag]:
        return self.tags

    def inject_scenario_tags(self, tags_dict: Dict[str, Any]):
        for k, v in tags_dict.items():
            if k in self.tags:
                self.tags[k].update(v)
            else:
                self.tags[k] = IndustrialTag(
                    name=k,
                    data_type=TagDataType.BOOL if isinstance(v, bool) else (TagDataType.REAL if isinstance(v, (int, float)) else TagDataType.STRING),
                    value=v
                )


# Extensible stubs for future Modbus TCP / OPC UA hardware drivers
class ModbusTCPDriverStub(BasePLCInterface):
    """Stub driver for future Siemens S7-1200 / Schneider Modbus TCP direct link."""
    def __init__(self, host: str = "192.168.1.100", port: int = 502):
        self.host = host
        self.port = port
        self.connected = False

    def connect(self) -> bool:
        # Future pyModbus implementation
        return False

    def disconnect(self):
        self.connected = False


class OPCUAClientDriverStub(BasePLCInterface):
    """Stub driver for future Industry 4.0 OPC UA Server connectivity."""
    def __init__(self, endpoint_url: str = "opc.tcp://192.168.1.50:4840"):
        self.endpoint_url = endpoint_url
        self.connected = False

    def connect(self) -> bool:
        # Future asyncua / opcua implementation
        return False

    def disconnect(self):
        self.connected = False
