from knowledge_base import load_rules
from inference_engine import ForwardChainingEngine
from user_interface import ExpertSystemUI


def main(): #الدالة الرئيسية لتشغيل النظام

    rules = load_rules() #تحميل القواعد من ملف json 

    engine = ForwardChainingEngine(rules) #انشاء محرك الاستدلال

    app = ExpertSystemUI(engine) #انشاء الواجهة الرسومية

    app.run()


if __name__ == "__main__":
    main()